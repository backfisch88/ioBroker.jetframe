import * as fs from 'node:fs';
import * as path from 'node:path';

/**
 * Self-extending fleet library: every shown flight reports operator (ICAO), actual aircraft type and registration.
 * A type that the fleet library does not know for that operator is added to a runtime overlay as soon as enough
 * different registrations of it were seen within the window. The shipped fleet data is never changed; the overlay is
 * served to the web UI, which merges it into the fleet before gating. Specials and historical designs are not touched.
 */

const DAY_MS = 86400000;
export const LEARN_WINDOW_DAYS = 90;
/** Distinct registrations needed for an operator without a closed fleet scope */
export const LEARN_MIN_REGS = 2;
/** Closed (documented, complete) fleets need stronger evidence before an unlisted type is accepted */
export const LEARN_MIN_REGS_CLOSED = 3;
const MAX_REGS_PER_PAIR = 12;

const TYPE_RE = /^[A-Z][A-Z0-9]{1,3}$/;
const REG_RE = /^[A-Z0-9]{3,10}$/;
const OP_RE = /^[A-Z]{3}$/;

interface PairRecord {
	regs: Record<string, number>;
	first: number;
	last: number;
	/** IATA code of the operator as seen with the flight (the web UI keys some fleets by it) */
	iata?: string;
}

export interface FleetIndex {
	airlines?: Record<string, unknown>;
	fleet?: Record<string, string[]>;
	fleetClosed?: string[];
}

export interface FleetOverlay {
	v: 1;
	generatedAt: string;
	windowDays: number;
	/** operator ICAO -> learned types */
	airlines: Record<string, string[]>;
	/** operator ICAO -> IATA codes seen with it */
	aliases: Record<string, string[]>;
	/** details for review: how often each learned pair was seen and whether the operator has a closed fleet */
	learned: Array<{ op: string; type: string; regs: number; closed: boolean; lastSeen: string }>;
}

export class FleetLearn {
	private pairs = new Map<string, PairRecord>();
	private dirty = false;

	public constructor(private readonly index: FleetIndex) {}

	private known(op: string): boolean {
		return !!(this.index.airlines && this.index.airlines[op]) || !!(this.index.fleet && this.index.fleet[op]);
	}

	private inLibrary(op: string, type: string): boolean {
		const f = this.index.fleet && this.index.fleet[op];
		return !!f && f.includes(type);
	}

	private isClosed(op: string): boolean {
		return !!this.index.fleetClosed && this.index.fleetClosed.includes(op);
	}

	private distinct(rec: PairRecord, now: number): number {
		return Object.values(rec.regs).filter(ts => ts >= now - LEARN_WINDOW_DAYS * DAY_MS).length;
	}

	private need(op: string): number {
		return this.isClosed(op) ? LEARN_MIN_REGS_CLOSED : LEARN_MIN_REGS;
	}

	/**
	 * Records one sighting. Returns true when this sighting made the type newly available for the operator.
	 *
	 * @param opRaw operator ICAO (3 letters, from the standing data of the callsign or the registered owner)
	 * @param typeRaw actual ICAO aircraft type from the feed
	 * @param regRaw registration from the feed
	 * @param now current time in ms
	 * @param iataRaw IATA code of the operator, when known
	 */
	public record(opRaw: string, typeRaw: string, regRaw: string, now = Date.now(), iataRaw = ''): boolean {
		const op = String(opRaw || '')
			.trim()
			.toUpperCase();
		const type = String(typeRaw || '')
			.trim()
			.toUpperCase();
		const reg = String(regRaw || '')
			.trim()
			.toUpperCase()
			.replace(/-/g, '');
		if (!OP_RE.test(op) || !this.known(op) || !TYPE_RE.test(type) || !REG_RE.test(reg)) {
			return false;
		}
		if (this.inLibrary(op, type)) {
			return false;
		}
		const key = `${op}|${type}`;
		let rec = this.pairs.get(key);
		if (!rec) {
			rec = { regs: {}, first: now, last: now };
			this.pairs.set(key, rec);
		}
		const before = this.distinct(rec, now);
		rec.regs[reg] = now;
		rec.last = now;
		const iata = String(iataRaw || '')
			.trim()
			.toUpperCase();
		if (/^[A-Z0-9]{2}$/.test(iata)) {
			rec.iata = iata;
		}
		const regs = Object.entries(rec.regs).sort((a, b) => b[1] - a[1]);
		if (regs.length > MAX_REGS_PER_PAIR) {
			rec.regs = Object.fromEntries(regs.slice(0, MAX_REGS_PER_PAIR));
		}
		this.dirty = true;
		const after = this.distinct(rec, now);
		const need = this.need(op);
		return before < need && after >= need;
	}

	public overlay(now = Date.now()): FleetOverlay {
		const airlines: Record<string, string[]> = {};
		const learned: FleetOverlay['learned'] = [];
		const aliases: Record<string, string[]> = {};
		for (const [key, rec] of [...this.pairs.entries()].sort((a, b) => a[0].localeCompare(b[0]))) {
			const [op, type] = key.split('|');
			const n = this.distinct(rec, now);
			if (n < this.need(op) || this.inLibrary(op, type)) {
				continue;
			}
			(airlines[op] = airlines[op] || []).push(type);
			if (rec.iata && !(aliases[op] || []).includes(rec.iata)) {
				(aliases[op] = aliases[op] || []).push(rec.iata);
			}
			learned.push({ op, type, regs: n, closed: this.isClosed(op), lastSeen: new Date(rec.last).toISOString() });
		}
		return {
			v: 1,
			generatedAt: new Date(now).toISOString(),
			windowDays: LEARN_WINDOW_DAYS,
			airlines,
			aliases,
			learned,
		};
	}

	public prune(now = Date.now()): void {
		for (const [key, rec] of this.pairs) {
			for (const [reg, ts] of Object.entries(rec.regs)) {
				if (ts < now - LEARN_WINDOW_DAYS * DAY_MS) {
					delete rec.regs[reg];
					this.dirty = true;
				}
			}
			if (!Object.keys(rec.regs).length) {
				this.pairs.delete(key);
			}
		}
	}

	public toJSON(): { v: 1; pairs: Record<string, PairRecord> } {
		return { v: 1, pairs: Object.fromEntries(this.pairs) };
	}

	public load(data: unknown, now = Date.now()): void {
		const pairs = (data as { pairs?: Record<string, PairRecord> } | null)?.pairs;
		if (pairs && typeof pairs === 'object') {
			for (const [key, rec] of Object.entries(pairs)) {
				if (/^[A-Z]{3}\|[A-Z][A-Z0-9]{1,3}$/.test(key) && rec && typeof rec.regs === 'object') {
					this.pairs.set(key, {
						regs: Object.fromEntries(
							Object.entries(rec.regs).filter(([r, t]) => REG_RE.test(r) && Number.isFinite(t)),
						),
						first: Number(rec.first) || now,
						last: Number(rec.last) || now,
						iata: /^[A-Z0-9]{2}$/.test(String(rec.iata)) ? rec.iata : undefined,
					});
				}
			}
		}
		this.prune(now);
		this.dirty = false;
	}

	public takeDirty(): boolean {
		const d = this.dirty;
		this.dirty = false;
		return d;
	}
}

/**
 * Reads the fleet index shipped with the adapter (admin/aircraft/tails/index.json).
 *
 * @param adminDir path of the adapter's admin folder
 */
export function readFleetIndex(adminDir: string): FleetIndex {
	try {
		return JSON.parse(
			fs.readFileSync(path.join(adminDir, 'aircraft', 'tails', 'index.json'), 'utf8'),
		) as FleetIndex;
	} catch {
		return {};
	}
}
