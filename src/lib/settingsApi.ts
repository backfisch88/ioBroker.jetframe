/**
 * Backend of the admin settings page (jsonConfig): airport and address lookup
 * and the URL of the map preview. The admin UI asks for these with `sendTo`.
 */

/** Default announcement text (same as in io-package.json) */
export const DEFAULT_SPEECH_TEMPLATE =
	'{modeSpeechText}: {airlineName} {bestCallsign} {routeDirectionText} {routeOtherAirport} in {altitudeFt} ft. {windowPositionSpeechText}.';

/** Answer of a lookup: either new values for the form or an error text */
export interface SettingsLookupResult {
	/** values to write into the form */
	native?: Record<string, string | number>;
	/** i18n key or text of the error */
	error?: string;
}

/** Minimal HTTP helper, returns the parsed JSON body */
export type SettingsHttpJson = (url: string) => Promise<any>;

/**
 * Lower-case text without umlauts and accents, for tolerant comparison.
 *
 * @param text text to normalise
 */
export function normalizeSearchText(text: string | undefined | null): string {
	return String(text ?? '')
		.toLowerCase()
		.replace(/ä/g, 'ae')
		.replace(/ö/g, 'oe')
		.replace(/ü/g, 'ue')
		.replace(/ß/g, 'ss')
		.normalize('NFD')
		.replace(/[̀-ͯ]/g, '')
		.trim();
}

function iataOf(a: any): string {
	return String(a?.iata || a?.IATA || '')
		.trim()
		.toUpperCase();
}

function cityOf(a: any, lang: string): string {
	const de = lang === 'de' ? String(a?.city_DE || '').trim() : '';
	return de || String(a?.city || a?.municipality || a?.city_DE || '').trim();
}

/**
 * Finds an airport by IATA code or by city / airport name and returns the form values.
 *
 * @param airports airport database
 * @param query IATA code, city or airport name
 * @param lang language of the admin UI
 */
export function lookupAirport(airports: any[], query: string, lang: string): SettingsLookupResult {
	const q = normalizeSearchText(query);

	if (!q) {
		return { error: 'Please enter an airport' };
	}

	const code = q.toUpperCase();
	const names = (a: any): string[] => [
		normalizeSearchText(a.city_DE),
		normalizeSearchText(a.city || a.municipality),
		normalizeSearchText(a.name),
	];
	const withIata = airports.filter(a => iataOf(a));
	const found =
		withIata.find(a => iataOf(a) === code) ||
		withIata.find(a => names(a).includes(q)) ||
		withIata.find(a => normalizeSearchText([a.icao, a.name, a.city, a.city_DE].join(' ')).includes(q));

	if (!found) {
		return { error: 'No airport found' };
	}

	const lat = Number(found.lat);
	const lon = Number(found.lon);

	if (!Number.isFinite(lat) || !Number.isFinite(lon)) {
		return { error: 'Airport data incomplete' };
	}

	return {
		native: {
			airportIata: iataOf(found),
			airportName: cityOf(found, lang) || String(found.name || iataOf(found)),
			airportLat: Number(lat.toFixed(6)),
			airportLon: Number(lon.toFixed(6)),
		},
	};
}

interface AddressHit {
	label: string;
	lat: number;
	lon: number;
}

function photonLabel(p: Record<string, any>): string {
	const street = [p.street || p.name, p.housenumber].filter(Boolean).join(' ');
	const place = [p.postcode, p.city || p.town || p.village || p.county].filter(Boolean).join(' ');

	return [street, place, p.country].filter(Boolean).join(', ');
}

async function fetchAddresses(httpJson: SettingsHttpJson, query: string, lang: string): Promise<AddressHit[]> {
	const params = new URLSearchParams({ q: query, limit: '6' });

	if (['de', 'en', 'fr', 'it'].includes(lang)) {
		params.set('lang', lang);
	}

	const body = await httpJson(`https://photon.komoot.io/api/?${params.toString()}`);
	const out: AddressHit[] = [];

	for (const f of Array.isArray(body?.features) ? body.features : []) {
		const [lon, lat] = Array.isArray(f?.geometry?.coordinates) ? f.geometry.coordinates : [];
		const label = photonLabel(f?.properties || {});

		if (
			label &&
			Number.isFinite(Number(lat)) &&
			Number.isFinite(Number(lon)) &&
			!out.some(o => o.label === label)
		) {
			out.push({ label, lat: Number(lat), lon: Number(lon) });
		}
	}

	return out;
}

/**
 * Finds the home coordinates of an address, place or postcode (Photon first, OpenStreetMap
 * Nominatim as fallback) and returns the form values.
 *
 * @param httpJson HTTP helper
 * @param query address, place or postcode as typed
 * @param lang language of the admin UI
 */
export async function lookupHome(
	httpJson: SettingsHttpJson,
	query: string,
	lang = 'en',
): Promise<SettingsLookupResult> {
	const q = String(query || '').trim();

	if (!q) {
		return { error: 'Please enter an address' };
	}

	const done = (hit: AddressHit): SettingsLookupResult => ({
		native: { homeLat: Number(hit.lat.toFixed(6)), homeLon: Number(hit.lon.toFixed(6)), homeSearch: hit.label },
	});

	try {
		const first = (await fetchAddresses(httpJson, q, lang).catch(() => [] as AddressHit[]))[0];

		if (first) {
			return done(first);
		}

		const result = await httpJson(
			`https://nominatim.openstreetmap.org/search?${new URLSearchParams({ q, format: 'json', limit: '1' }).toString()}`,
		);
		const r = Array.isArray(result) ? result[0] : null;
		const lat = Number(r?.lat);
		const lon = Number(r?.lon);

		if (!Number.isFinite(lat) || !Number.isFinite(lon)) {
			return { error: 'Address not found' };
		}

		return done({ label: String(r.display_name || q), lat, lon });
	} catch {
		return { error: 'Address search failed' };
	}
}

/**
 * URL of the map preview served by the adapter's web server. The host is taken from the
 * address the admin page was opened with, all values travel in the URL hash.
 *
 * @param msg values from the form plus `href` (address of the admin page)
 */
export function buildMapUrl(msg: Record<string, any>): string {
	let host = 'localhost';
	let protocol = 'http:';

	try {
		const u = new URL(String(msg.href || ''));
		host = u.hostname.includes(':') ? `[${u.hostname}]` : u.hostname;
		protocol = u.protocol;
	} catch {
		// keep the defaults
	}

	const port = Number(msg.webPort) || 8189;
	const keys: Record<string, string> = {
		lang: 'lang',
		hLat: 'homeLat',
		hLon: 'homeLon',
		aLat: 'airportLat',
		aLon: 'airportLon',
		iata: 'airportIata',
		bearing: 'windowBearingDeg',
		fov: 'windowFovDeg',
		dist: 'maxHomeDistanceNm',
		radius: 'radiusNm',
		ovfNm: 'overflightMaxDistanceNm',
	};
	const q = new URLSearchParams();

	for (const [short, long] of Object.entries(keys)) {
		if (msg[long] !== undefined && msg[long] !== null) {
			q.set(short, String(msg[long]));
		}
	}

	q.set('ovf', msg.overflightEnabled === true || msg.overflightEnabled === 'true' ? '1' : '0');

	return `${protocol}//${host}:${port}/settingsMap.html#${q.toString()}`;
}
