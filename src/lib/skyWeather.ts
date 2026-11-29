import * as https from 'node:https';

/** Current weather at the home position, reduced to what the sky backdrop needs. */
export interface SkyWeather {
	/** Total, low, mid and high cloud cover in percent */
	cloud: number;
	cloudLow: number;
	cloudMid: number;
	cloudHigh: number;
	/** WMO weather code (0 clear, 3 overcast, 45 fog, 61 rain, 71 snow, 95 thunderstorm, ...) */
	code: number;
	/** Precipitation in mm/h */
	precip: number;
	/** Visibility in metres */
	visibility: number;
}

const CACHE_MS = 10 * 60 * 1000;
const ERROR_RETRY_MS = 2 * 60 * 1000;

let cache: { key: string; at: number; value: SkyWeather | null } | null = null;

function num(v: unknown, fallback = 0): number {
	const n = Number(v);
	return Number.isFinite(n) ? n : fallback;
}

/** Maps the Open-Meteo "current" block to SkyWeather; null when it is unusable. */
export function parseSkyWeather(json: unknown): SkyWeather | null {
	const c = (json as { current?: Record<string, unknown> } | null)?.current;

	if (!c || typeof c !== 'object') {
		return null;
	}

	return {
		cloud: Math.max(0, Math.min(100, num(c.cloud_cover))),
		cloudLow: Math.max(0, Math.min(100, num(c.cloud_cover_low))),
		cloudMid: Math.max(0, Math.min(100, num(c.cloud_cover_mid))),
		cloudHigh: Math.max(0, Math.min(100, num(c.cloud_cover_high))),
		code: num(c.weather_code),
		precip: Math.max(0, num(c.precipitation)),
		visibility: num(c.visibility, 24000),
	};
}

function download(url: string): Promise<unknown> {
	return new Promise((resolve, reject) => {
		const req = https.get(
			url,
			{ timeout: 8000, headers: { 'User-Agent': 'JetFrame', Accept: 'application/json' } },
			res => {
				if (res.statusCode && res.statusCode >= 400) {
					res.resume();
					reject(new Error(`HTTP ${res.statusCode}`));
					return;
				}

				let body = '';
				res.setEncoding('utf8');
				res.on('data', d => {
					body += d;

					if (body.length > 200000) {
						req.destroy(new Error('weather response too large'));
					}
				});
				res.on('end', () => {
					try {
						resolve(JSON.parse(body));
					} catch (e) {
						reject(e instanceof Error ? e : new Error(String(e)));
					}
				});
			},
		);

		req.on('timeout', () => req.destroy(new Error('weather request timed out')));
		req.on('error', reject);
	});
}

/** Weather for the home position (Open-Meteo, no key needed). Cached for 10 minutes; null when unavailable. */
export async function getSkyWeather(lat: number, lon: number): Promise<SkyWeather | null> {
	const key = `${lat.toFixed(2)},${lon.toFixed(2)}`;
	const now = Date.now();

	if (cache && cache.key === key && now - cache.at < (cache.value ? CACHE_MS : ERROR_RETRY_MS)) {
		return cache.value;
	}

	let value: SkyWeather | null = null;

	try {
		const url =
			`https://api.open-meteo.com/v1/forecast?latitude=${lat.toFixed(3)}&longitude=${lon.toFixed(3)}` +
			'&current=cloud_cover,cloud_cover_low,cloud_cover_mid,cloud_cover_high,weather_code,precipitation,visibility';
		value = parseSkyWeather(await download(url));
	} catch {
		value = cache && cache.key === key ? cache.value : null; // keep the last good value on errors
	}

	cache = { key, at: now, value };
	return value;
}
