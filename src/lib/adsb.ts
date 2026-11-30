import type { Aircraft, JetFrameConfig } from './types';

/** HTTP helper type: fetches a URL and returns the parsed JSON body. */
export type HttpJsonRaw = (url: string) => Promise<unknown>;

/** Pause after an HTTP 429 (rate limit); doubles on every further failure. */
const RATE_LIMIT_PAUSE_MS = 5 * 60 * 1000;
/** Pause after any other error; doubles on every further failure. */
const ERROR_PAUSE_BASE_MS = 30 * 1000;
/** Upper bound for a pause. */
const MAX_PAUSE_MS = 30 * 60 * 1000;
/** Debug log for soft (temporary) errors is throttled to once per interval and source. */
const SOFT_ERROR_LOG_INTERVAL_MS = 5 * 60 * 1000;
/** Minimum spacing between two requests to the same source (airplanes.live and adsb.fi: 1 request/second). */
const MIN_SPACING_MS: Record<string, number> = { 'airplanes.live': 1100, 'adsb.fi': 1100 };

interface SourceHealth {
	failures: number;
	pausedUntil: number;
	lastSoftLog: number;
	lastRequest: number;
}

const SOURCE_HEALTH: Record<string, SourceHealth> = {};

interface AdsbSource {
	name: string;
	url: string;
}

function health(name: string): SourceHealth {
	if (!SOURCE_HEALTH[name]) {
		SOURCE_HEALTH[name] = { failures: 0, pausedUntil: 0, lastSoftLog: 0, lastRequest: 0 };
	}
	return SOURCE_HEALTH[name];
}

/** Resets all remembered source states (used by tests). */
export function resetAdsbSourceHealth(): void {
	for (const k of Object.keys(SOURCE_HEALTH)) {
		delete SOURCE_HEALTH[k];
	}
}

/**
 * Orders sources: all that are not paused (in configured order). If every
 * source is paused, only the one whose pause ends first is tried, so the
 * adapter never goes blind but also does not hammer rate-limited hosts.
 *
 * @param sources configured sources, preferred first
 * @param now current time in ms
 */
function selectSources(sources: AdsbSource[], now: number): AdsbSource[] {
	const available = sources.filter(s => health(s.name).pausedUntil <= now);
	if (available.length > 0) {
		return available;
	}
	const earliest = [...sources].sort((a, b) => health(a.name).pausedUntil - health(b.name).pausedUntil)[0];
	return earliest ? [earliest] : [];
}

function markFailure(name: string, errText: string, now: number): number {
	const h = health(name);
	h.failures++;
	const base = errText.includes('HTTP 429') ? RATE_LIMIT_PAUSE_MS : ERROR_PAUSE_BASE_MS;
	const pause = Math.min(MAX_PAUSE_MS, base * 2 ** Math.min(h.failures - 1, 10));
	h.pausedUntil = now + pause;
	return pause;
}

function markSuccess(name: string): void {
	const h = health(name);
	h.failures = 0;
	h.pausedUntil = 0;
}

function clean(v: unknown): string {
	if (v === null || v === undefined) {
		return '';
	}
	if (typeof v === 'string') {
		return v.trim();
	}
	if (typeof v === 'number' || typeof v === 'boolean') {
		return String(v).trim();
	}
	return '';
}

function toNumber(v: unknown): number | null {
	if (v === null || v === undefined || v === '') {
		return null;
	}
	const n = Number(v);
	return Number.isFinite(n) ? n : null;
}

function parseAltitude(v: unknown): number {
	if (v === null || v === undefined) {
		return 0;
	}

	if (typeof v === 'string') {
		if (v.toLowerCase() === 'ground') {
			return 0;
		}
		const n = Number(v);
		return Number.isFinite(n) ? n : 0;
	}

	const n = Number(v);
	return Number.isFinite(n) ? n : 0;
}

/**
 * Fetches current ADS-B traffic for the configured airport/area.
 * Sources in order: adsb.fi, adsb.lol, airplanes.live. A source that fails
 * (HTTP 429 in particular) is paused with a growing backoff and skipped until
 * the pause is over, so a rate-limited host is not asked again every cycle.
 *
 * @param config adapter configuration
 * @param httpJsonRaw HTTP helper that fetches and parses JSON
 * @param delayFn delay implementation used between retries. In production this
 *   is always `this.delay.bind(this)` from the adapter base class, so the
 *   retry pause is properly tracked and cancelled by ioBroker on unload.
 * @param logDebug optional debug logger
 * @param nowFn clock (replaceable for tests)
 */
export async function fetchAdsb(
	config: JetFrameConfig,
	httpJsonRaw: HttpJsonRaw,
	delayFn: (ms: number) => Promise<void>,
	logDebug?: (msg: string) => void,
	nowFn: () => number = Date.now,
): Promise<any> {
	const urls = buildAdsbUrls(config);

	const aircraftByKey: Record<string, any> = {};

	for (const primaryUrl of urls) {
		// adsb.fi first, adsb.lol as backup (its public API is often rate-limited per IP), airplanes.live last
		const [fiSource, airplanesSource] = buildFallbackSources(primaryUrl);
		const configured: AdsbSource[] =
			fiSource && airplanesSource
				? [fiSource, { name: 'adsb.lol', url: primaryUrl }, airplanesSource]
				: [{ name: 'adsb.lol', url: primaryUrl }];

		let body: any = null;
		let usedSource = '';

		for (const source of selectSources(configured, nowFn())) {
			const h = health(source.name);
			const spacing = MIN_SPACING_MS[source.name] || 0;
			const maxAttempts = source.name === 'adsb.lol' ? 1 : 2;

			if (source !== configured[0]) {
				logDebug?.(`ADSB ${configured[0].name} paused or failed – using ${source.name}`);
			}

			for (let attempt = 1; attempt <= maxAttempts; attempt++) {
				const waitMs = spacing - (nowFn() - h.lastRequest);
				if (waitMs > 0) {
					await delayFn(waitMs);
				}
				h.lastRequest = nowFn();

				try {
					body = await httpJsonRaw(source.url);
					usedSource = source.name;
					markSuccess(source.name);
					break;
				} catch (e) {
					const errText = errorText(e);
					const now = nowFn();
					const isRateLimit = errText.includes('HTTP 429');
					const isSoft =
						isRateLimit ||
						errText.includes('HTTP 502') ||
						errText.includes('HTTP 503') ||
						errText.toLowerCase().includes('timeout') ||
						errText.includes('Received HTML instead of JSON');

					const pauseMs = markFailure(source.name, errText, now);

					if (!isSoft || now - h.lastSoftLog > SOFT_ERROR_LOG_INTERVAL_MS) {
						logDebug?.(
							`ADSB ${source.name} error: ${errText} – paused for ${Math.round(pauseMs / 1000)} s`,
						);
						if (isSoft) {
							h.lastSoftLog = now;
						}
					}

					// Rate limit: do not retry right away, the next source takes over.
					if (isRateLimit) {
						break;
					}
					if (attempt < maxAttempts) {
						await delayFn(1500);
					}
				}
			}

			if (body) {
				break;
			}
		}

		if (!body) {
			continue;
		}

		logDebug?.(`ADSB data received via ${usedSource}`);

		const arr = Array.isArray(body?.aircraft) ? body.aircraft : Array.isArray(body?.ac) ? body.ac : [];

		for (const item of arr) {
			const key = clean(
				item.hex ||
					item.icao ||
					item.flight ||
					item.call ||
					item.callsign ||
					`${item.lat}_${item.lon}_${item.alt_baro || item.alt_geom || ''}`,
			).toLowerCase();

			if (!key) {
				continue;
			}

			aircraftByKey[key] = item;
		}
	}

	return {
		aircraft: Object.values(aircraftByKey),
	};
}

function buildAdsbUrls(config: JetFrameConfig): string[] {
	const anyConfig = config as any;

	const customUrl = clean(anyConfig.adsbCustomUrl || anyConfig.customAdsbUrl || '');

	if (customUrl) {
		return [replaceAdsbUrlTokens(customUrl, config)];
	}

	const airportLat = Number(anyConfig.airport?.lat ?? anyConfig.airportLat ?? config.homeLat);

	const airportLon = Number(anyConfig.airport?.lon ?? anyConfig.airportLon ?? config.homeLon);

	const airportRadiusNm = Math.max(Number(anyConfig.radiusNm || 0), 1);

	const urls = [`https://api.adsb.lol/v2/lat/${airportLat}/lon/${airportLon}/dist/${airportRadiusNm}`];

	if (anyConfig.overflightEnabled || anyConfig.overflightOnly) {
		const homeRadiusNm = Math.max(Number(anyConfig.overflightMaxDistanceNm || 0), 1);

		const homeUrl =
			`https://api.adsb.lol/v2/lat/${config.homeLat}` + `/lon/${config.homeLon}` + `/dist/${homeRadiusNm}`;

		if (!urls.includes(homeUrl)) {
			urls.push(homeUrl);
		}
	}

	return urls;
}

function buildFallbackSources(url: string): AdsbSource[] {
	const m = String(url || '').match(/\/lat\/([^/]+)\/lon\/([^/]+)\/dist\/([^/?#]+)/);

	if (!m) {
		return [];
	}

	const [, lat, lon, dist] = m;

	if (!lat || !lon || !dist) {
		return [];
	}

	const distNm = Math.min(Math.max(Number(dist) || 1, 1), 250);

	return [
		{ name: 'adsb.fi', url: `https://opendata.adsb.fi/api/v3/lat/${lat}/lon/${lon}/dist/${dist}` },
		{ name: 'airplanes.live', url: `https://api.airplanes.live/v2/point/${lat}/${lon}/${distNm}` },
	];
}

function replaceAdsbUrlTokens(url: string, config: JetFrameConfig): string {
	const anyConfig = config as any;

	const airportLat = String(anyConfig.airport?.lat ?? anyConfig.airportLat ?? config.homeLat);

	const airportLon = String(anyConfig.airport?.lon ?? anyConfig.airportLon ?? config.homeLon);

	const airportRadiusNm = String(anyConfig.radiusNm || 15);

	const overflightRadiusNm = String(anyConfig.overflightMaxDistanceNm || airportRadiusNm);

	return String(url || '')
		.replace(/\{homeLat\}/g, String(config.homeLat))
		.replace(/\{homeLon\}/g, String(config.homeLon))
		.replace(/\{airportLat\}/g, airportLat)
		.replace(/\{airportLon\}/g, airportLon)
		.replace(/\{radiusNm\}/g, airportRadiusNm)
		.replace(/\{airportRadiusNm\}/g, airportRadiusNm)
		.replace(/\{overflightRadiusNm\}/g, overflightRadiusNm);
}

/**
 *
 * @param body
 */
export function parseAircraft(body: any): Aircraft[] {
	if (!body) {
		return [];
	}

	const arr = Array.isArray(body.aircraft) ? body.aircraft : Array.isArray(body.ac) ? body.ac : [];

	return arr
		.map(
			(a: any): Aircraft => ({
				hex: clean(a.hex || ''),
				callsign: clean(a.flight || a.call || a.callsign || ''),
				type: clean(a.t || a.type || ''),
				registration: clean(a.r || a.reg || ''),

				squawk: clean(a.squawk || a.squawk_code || a.squawkCode || ''),
				emergency: clean(a.emergency || ''),

				lat: toNumber(a.lat) ?? 0,
				lon: toNumber(a.lon) ?? 0,

				altFt: parseAltitude(a.alt_baro || a.alt_geom || a.altitude),
				speedKt: toNumber(a.gs || a.spd || a.speed) ?? 0,
				trackDeg: toNumber(a.track || a.trak || a.heading) ?? 0,
				verticalRate: toNumber(a.baro_rate || a.geom_rate || a.vsi) ?? 0,

				seenSec: toNumber(a.seen || a.seen_pos || 0) ?? 999,
			}),
		)
		.filter(
			(a: Aircraft) =>
				Number.isFinite(a.lat) &&
				Number.isFinite(a.lon) &&
				a.lat !== 0 &&
				a.lon !== 0 &&
				Number.isFinite(a.seenSec) &&
				a.seenSec <= 90,
		);
}

function errorText(e: unknown): string {
	if (!e) {
		return 'unknown error';
	}
	if (typeof e === 'string') {
		return e;
	}
	if (e instanceof Error) {
		return e.message;
	}

	try {
		return JSON.stringify(e);
	} catch {
		// Last-resort fallback for values JSON.stringify can't handle
		// (e.g. circular references). Object.prototype.toString.call()
		// is always type-safe, unlike a bare String(e) coercion.
		return Object.prototype.toString.call(e);
	}
}
