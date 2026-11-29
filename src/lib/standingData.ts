import * as https from 'node:https';
import * as zlib from 'node:zlib';
import type { AdapterLike } from './types';

// Route, airline and airport lookups from the Virtual Radar Server
// "standing data" (CC0, https://github.com/vradarserver/standing-data).
// The files are downloaded rarely (at most once a day), stored compressed in
// the adapter's file storage and queried locally. No request per flight.

const FILE_STORAGE = 'jetframe.admin';
const STORAGE_DIR = 'standing';
const MAX_AGE_MS = 24 * 60 * 60 * 1000;
const MAX_DOWNLOAD_BYTES = 80 * 1024 * 1024;

const SOURCES = {
	routes: 'https://vrs-standing-data.adsb.lol/routes.csv',
	airports: 'https://vrs-standing-data.adsb.lol/airports.csv',
	airlines: 'https://raw.githubusercontent.com/vradarserver/standing-data/main/airlines/schema-01/airlines.csv',
} as const;

type Kind = keyof typeof SOURCES;
const KINDS: Kind[] = ['airlines', 'airports', 'routes'];

/** An airport from the standing data. */
export interface StandingAirport {
	code: string;
	icao: string;
	iata: string;
	name: string;
	city: string;
	country: string;
	lat: number;
	lon: number;
}

/** An airline from the standing data. */
export interface StandingAirline {
	icao: string;
	iata: string;
	name: string;
}

/** Result of a route lookup. */
export interface StandingRouteResult {
	route?: {
		originIata: string;
		destIata: string;
		originIcao: string;
		destIcao: string;
		/** All stops of the filed route (ICAO/airport codes). */
		codes: string[];
	};
	/** Why no route is returned. */
	reason?: 'no-callsign' | 'no-route' | 'unknown-airport' | 'mode-conflict';
}

/** Home airport used to choose the right leg and to check plausibility. */
export interface HomeAirport {
	iata?: string;
	icao?: string;
}

/**
 * Splits one CSV line (optionally double-quoted fields).
 *
 * @param line CSV line
 */
export function parseCsvLine(line: string): string[] {
	// Fast path: no quotes. split() yields compact strings (char-by-char
	// concatenation would leave memory-hungry rope strings behind).
	if (!line.includes('"')) {
		return line.split(',');
	}

	const out: string[] = [];
	let cur: string[] = [];
	let quoted = false;

	for (let i = 0; i < line.length; i++) {
		const c = line[i];
		if (c === '"') {
			if (quoted && line[i + 1] === '"') {
				cur.push('"');
				i++;
			} else {
				quoted = !quoted;
			}
		} else if (c === ',' && !quoted) {
			out.push(cur.join(''));
			cur = [];
		} else {
			cur.push(c);
		}
	}
	out.push(cur.join(''));
	return out;
}

function csvLines(csv: string): string[] {
	return csv
		.replace(/^\uFEFF/, '')
		.split('\n')
		.map(l => l.replace(/\r$/, ''))
		.filter(l => l.length > 0);
}

/** In-memory lookup tables built from the three standing-data files. */
export class StandingData {
	private routeBlocks = new Map<string, Buffer>();
	private airports = new Map<string, StandingAirport>();
	private codeByIata = new Map<string, string>();
	private airlines = new Map<string, StandingAirline>();
	private icaoByIata = new Map<string, string>();
	private routeCount = 0;

	/** Number of loaded routes. */
	public get routes(): number {
		return this.routeCount;
	}

	/** Number of loaded airports. */
	public get airportCount(): number {
		return this.airports.size;
	}

	/** Number of loaded airlines. */
	public get airlineCount(): number {
		return this.airlines.size;
	}

	/**
	 * Loads the airline table (columns Code,Name,ICAO,IATA,...).
	 *
	 * @param csv airlines.csv
	 */
	public loadAirlines(csv: string): void {
		const airlines = new Map<string, StandingAirline>();
		const icaoByIata = new Map<string, string>();

		for (const line of csvLines(csv).slice(1)) {
			const f = parseCsvLine(line);
			const icao = (f[2] || '').trim().toUpperCase();
			const iata = (f[3] || '').trim().toUpperCase();
			const name = (f[1] || '').trim();

			if (!icao || !name) {
				continue;
			}
			airlines.set(icao, { icao, iata, name });
			if (iata && !icaoByIata.has(iata)) {
				icaoByIata.set(iata, icao);
			}
		}

		this.airlines = airlines;
		this.icaoByIata = icaoByIata;
	}

	/**
	 * Loads the airport table (columns Code,Name,ICAO,IATA,Location,CountryISO2,Latitude,Longitude,...).
	 *
	 * @param csv airports.csv
	 */
	public loadAirports(csv: string): void {
		const airports = new Map<string, StandingAirport>();
		const codeByIata = new Map<string, string>();

		for (const line of csvLines(csv).slice(1)) {
			const f = parseCsvLine(line);
			const code = (f[0] || '').trim().toUpperCase();
			if (!code) {
				continue;
			}
			const iata = (f[3] || '').trim().toUpperCase();
			// Only airports with an IATA code can be shown, skip the many heliports/airstrips.
			if (!iata) {
				continue;
			}
			const entry: StandingAirport = {
				code,
				icao: (f[2] || '').trim().toUpperCase() || code,
				iata,
				name: (f[1] || '').trim(),
				city: (f[4] || '').trim(),
				country: (f[5] || '').trim().toUpperCase(),
				lat: Number(f[6]),
				lon: Number(f[7]),
			};
			airports.set(code, entry);
			if (iata && !codeByIata.has(iata)) {
				codeByIata.set(iata, code);
			}
		}

		this.airports = airports;
		this.codeByIata = codeByIata;
	}

	/**
	 * Loads the route table (columns Callsign,Code,Number,AirlineCode,AirportCodes).
	 * Rows are kept compact in one block per airline code to save memory.
	 *
	 * @param csv routes.csv
	 */
	public loadRoutes(csv: string): void {
		const parts = new Map<string, string[]>();
		let count = 0;
		let pos = 0;
		let first = true;

		while (pos < csv.length) {
			let end = csv.indexOf('\n', pos);
			if (end < 0) {
				end = csv.length;
			}
			let line = csv.slice(pos, end);
			pos = end + 1;

			if (first) {
				first = false;
				continue;
			}
			if (line.endsWith('\r')) {
				line = line.slice(0, -1);
			}
			const c1 = line.indexOf(',');
			const c2 = line.indexOf(',', c1 + 1);
			const last = line.lastIndexOf(',');
			if (c1 < 1 || c2 < 0 || last <= c2) {
				continue;
			}
			const callsign = line.slice(0, c1);
			const code = line.slice(c1 + 1, c2);
			const airports = line.slice(last + 1).replace(/"/g, '');
			if (!code || !airports) {
				continue;
			}

			let arr = parts.get(code);
			if (!arr) {
				arr = [];
				parts.set(code, arr);
			}
			arr.push(`\n${callsign}=${airports}`);
			count++;
		}

		// Buffers hold exactly one byte per character (plain JS strings can use
		// two bytes per character and kept this table at several times the size).
		const blocks = new Map<string, Buffer>();
		for (const [code, arr] of parts) {
			blocks.set(code, Buffer.from(`${arr.join('')}\n`, 'latin1'));
		}

		this.routeBlocks = blocks;
		this.routeCount = count;
	}

	/**
	 * Airline by ICAO code.
	 *
	 * @param icao airline ICAO code
	 */
	public airlineByIcao(icao: string): StandingAirline | null {
		return this.airlines.get(String(icao || '').toUpperCase()) || null;
	}

	/**
	 * Airline of a callsign (via its airline code prefix).
	 *
	 * @param callsign flight callsign
	 */
	public airlineForCallsign(callsign: string): StandingAirline | null {
		const n = this.normalizeCallsign(callsign);
		return n ? this.airlineByIcao(n.code) : null;
	}

	/**
	 * Airport by its standing-data code (usually ICAO).
	 *
	 * @param code airport code
	 */
	public airportByCode(code: string): StandingAirport | null {
		return this.airports.get(String(code || '').toUpperCase()) || null;
	}

	/**
	 * Airport by IATA code.
	 *
	 * @param iata IATA code
	 */
	public airportByIata(iata: string): StandingAirport | null {
		const code = this.codeByIata.get(String(iata || '').toUpperCase());
		return code ? this.airports.get(code) || null : null;
	}

	/**
	 * Normalizes a callsign like the standing-data tools do: IATA code
	 * to ICAO, leading zeros of the number removed, number format checked.
	 *
	 * @param raw callsign as sent by the aircraft
	 */
	public normalizeCallsign(raw: string): { code: string; number: string; key: string } | null {
		const cs = String(raw || '')
			.toUpperCase()
			.replace(/\s+/g, '');
		const m = /^([A-Z]{2,3}|[A-Z][0-9]|[0-9][A-Z])(\d[A-Z0-9]*)/.exec(cs);
		if (!m) {
			return null;
		}

		let code = m[1];
		if (code.length === 2) {
			code = this.icaoByIata.get(code) || code;
		}

		let number = m[2].replace(/^0+/, '');
		if (number === '' || /^[A-Z]+$/.test(number)) {
			number = `0${number}`;
		}
		if (!/^(\d{1,4}|\d{1,3}[A-Z]|\d{1,2}[A-Z]{2})$/.test(number)) {
			return null;
		}

		return { code, number, key: `${code}${number}` };
	}

	/**
	 * Raw filed route (list of airport codes) for a callsign.
	 *
	 * @param callsign flight callsign
	 */
	public routeCodes(callsign: string): string[] | null {
		const n = this.normalizeCallsign(callsign);
		if (!n) {
			return null;
		}
		const block = this.routeBlocks.get(n.code);
		if (!block) {
			return null;
		}
		const needle = `\n${n.key}=`;
		const i = block.indexOf(needle, 0, 'latin1');
		if (i < 0) {
			return null;
		}
		const start = i + needle.length;
		const end = block.indexOf(10, start);
		const codes = block
			.toString('latin1', start, end < 0 ? block.length : end)
			.split('-')
			.filter(Boolean);
		return codes.length >= 2 ? codes : null;
	}

	/**
	 * Route for a callsign, reduced to the relevant leg and checked against the
	 * flight mode: a landing flight must end at the home airport, a departing
	 * flight must start there. A route that contradicts this is rejected.
	 *
	 * @param callsign flight callsign
	 * @param mode flight mode
	 * @param home home airport
	 */
	public routeFor(callsign: string, mode: string, home: HomeAirport): StandingRouteResult {
		if (!this.normalizeCallsign(callsign)) {
			return { reason: 'no-callsign' };
		}
		const codes = this.routeCodes(callsign);
		if (!codes) {
			return { reason: 'no-route' };
		}

		const homeCode =
			(home.icao && this.airports.has(home.icao.toUpperCase()) ? home.icao.toUpperCase() : '') ||
			(home.iata ? this.codeByIata.get(home.iata.toUpperCase()) || '' : '');

		let originCode = codes[0];
		let destCode = codes[codes.length - 1];

		if (homeCode && mode === 'LANDING') {
			const idx = codes.lastIndexOf(homeCode);
			if (idx < 1) {
				return { reason: 'mode-conflict' };
			}
			originCode = codes[idx - 1];
			destCode = homeCode;
		} else if (homeCode && mode === 'TAKEOFF') {
			const idx = codes.indexOf(homeCode);
			if (idx < 0 || idx >= codes.length - 1) {
				return { reason: 'mode-conflict' };
			}
			originCode = homeCode;
			destCode = codes[idx + 1];
		}

		const origin = this.airports.get(originCode);
		const dest = this.airports.get(destCode);
		if (!origin?.iata || !dest?.iata) {
			return { reason: 'unknown-airport' };
		}

		return {
			route: {
				originIata: origin.iata,
				destIata: dest.iata,
				originIcao: origin.icao,
				destIcao: dest.icao,
				codes,
			},
		};
	}
}

let current: StandingData | null = null;

/** Currently loaded standing data (null until the first load has finished). */
export function getStandingData(): StandingData | null {
	return current;
}

/**
 * Replaces the current standing data (used by tests).
 *
 * @param sd standing data or null
 */
export function setStandingData(sd: StandingData | null): void {
	current = sd;
}

function downloadBuffer(url: string, redirects = 0): Promise<Buffer> {
	return new Promise((resolve, reject) => {
		const req = https.get(
			url,
			{
				timeout: 60000,
				headers: { 'User-Agent': 'Mozilla/5.0 JetFrame', 'Accept-Encoding': 'gzip' },
			},
			res => {
				const status = res.statusCode || 0;
				if (status >= 300 && status < 400 && res.headers.location) {
					res.resume();
					if (redirects >= 5) {
						reject(new Error('Too many redirects'));
						return;
					}
					resolve(downloadBuffer(new URL(res.headers.location, url).toString(), redirects + 1));
					return;
				}
				if (status >= 400 || status === 0) {
					res.resume();
					reject(new Error(`HTTP ${status} at ${url}`));
					return;
				}

				const chunks: Buffer[] = [];
				let size = 0;
				res.on('data', (chunk: Buffer) => {
					size += chunk.length;
					if (size > MAX_DOWNLOAD_BYTES) {
						req.destroy(new Error('Download too large'));
						return;
					}
					chunks.push(chunk);
				});
				res.on('end', () => {
					try {
						let buf = Buffer.concat(chunks);
						if (res.headers['content-encoding'] === 'gzip') {
							buf = zlib.gunzipSync(buf);
						}
						resolve(buf);
					} catch (e) {
						reject(e instanceof Error ? e : new Error(String(e)));
					}
				});
				res.on('error', reject);
			},
		);
		req.on('timeout', () => req.destroy(new Error(`Timeout at ${url}`)));
		req.on('error', reject);
	});
}

function toBuffer(file: unknown): Buffer | null {
	if (!file) {
		return null;
	}
	const raw = (file as { file?: unknown }).file ?? file;
	if (Buffer.isBuffer(raw)) {
		return raw;
	}
	if (typeof raw === 'string') {
		return Buffer.from(raw, 'binary');
	}
	return null;
}

/**
 * Loads the standing data from the file storage and downloads whatever is
 * missing or older than one day. Only call `refresh()` again later (e.g.
 * every few hours): it does nothing while the files are fresh.
 *
 * @param adapter adapter
 * @param logDebug debug logger
 * @param logWarn warning logger
 * @param download download function (replaceable for tests)
 * @param nowFn clock (replaceable for tests)
 */
export function createStandingDataLoader(
	adapter: AdapterLike,
	logDebug: (msg: string, level?: number) => void,
	logWarn: (msg: string) => void,
	download: (url: string) => Promise<Buffer> = downloadBuffer,
	nowFn: () => number = Date.now,
): { refresh: () => Promise<void> } {
	let running = false;
	let warnedMissing = false;

	const readFileText = async (name: string): Promise<string | null> => {
		try {
			const res = await adapter.readFileAsync(FILE_STORAGE, `${STORAGE_DIR}/${name}`);
			const buf = toBuffer(res);
			return buf ? buf.toString('utf8') : null;
		} catch {
			return null;
		}
	};

	const readGz = async (kind: Kind): Promise<string | null> => {
		try {
			const res = await adapter.readFileAsync(FILE_STORAGE, `${STORAGE_DIR}/${kind}.csv.gz`);
			const buf = toBuffer(res);
			return buf ? zlib.gunzipSync(buf).toString('utf8') : null;
		} catch {
			return null;
		}
	};

	const apply = (sd: StandingData, kind: Kind, csv: string): void => {
		if (kind === 'airlines') {
			sd.loadAirlines(csv);
		} else if (kind === 'airports') {
			sd.loadAirports(csv);
		} else {
			sd.loadRoutes(csv);
		}
	};

	const refresh = async (): Promise<void> => {
		if (running) {
			return;
		}
		running = true;

		try {
			const sd = current || new StandingData();
			let meta: Partial<Record<Kind, number>> = {};
			try {
				meta = JSON.parse((await readFileText('meta.json')) || '{}');
			} catch {
				meta = {};
			}

			let changed = false;

			const isLoaded = (kind: Kind): boolean =>
				kind === 'airlines' ? sd.airlineCount > 0 : kind === 'airports' ? sd.airportCount > 0 : sd.routes > 0;

			for (const kind of KINDS) {
				if (!isLoaded(kind)) {
					const csv = await readGz(kind);
					if (csv) {
						apply(sd, kind, csv);
						changed = true;
						logDebug(`Standing data ${kind} loaded from storage`, 1);
					}
				}

				const age = nowFn() - (Number(meta[kind]) || 0);
				if (age < MAX_AGE_MS && isLoaded(kind)) {
					continue;
				}

				try {
					const buf = await download(SOURCES[kind]);
					const csv = buf.toString('utf8');
					if (!csv.includes(',') || csv.trimStart().startsWith('<')) {
						throw new Error('unexpected content');
					}
					apply(sd, kind, csv);
					await adapter.writeFileAsync(FILE_STORAGE, `${STORAGE_DIR}/${kind}.csv.gz`, zlib.gzipSync(csv));
					meta[kind] = nowFn();
					await adapter.writeFileAsync(FILE_STORAGE, `${STORAGE_DIR}/meta.json`, JSON.stringify(meta));
					changed = true;
					logDebug(`Standing data ${kind} updated`, 1);
				} catch (e) {
					logDebug(`Standing data ${kind} download failed: ${e instanceof Error ? e.message : String(e)}`, 1);
				}
			}

			if (changed || !current) {
				current = sd;
				logDebug(
					`Standing data ready: ${sd.routes} routes, ${sd.airportCount} airports, ${sd.airlineCount} airlines`,
					1,
				);
			}

			if (sd.routes === 0 && !warnedMissing) {
				warnedMissing = true;
				logWarn('Standing data (routes) not available yet – using online route sources until it is');
			}
		} finally {
			running = false;
		}
	};

	return { refresh };
}
