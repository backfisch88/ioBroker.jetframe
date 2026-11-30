/**
 * Backend of the admin settings page (jsonConfig): airport search, address search
 * and the URL of the map preview. The admin UI asks for these with `sendTo`.
 */

/** Default announcement text (same as in io-package.json) */
export const DEFAULT_SPEECH_TEMPLATE =
	'{modeSpeechText}: {airlineName} {bestCallsign} {routeDirectionText} {routeOtherAirport} in {altitudeFt} ft. {windowPositionSpeechText}.';

/** Option of an autocomplete / select field */
export interface SettingsOption {
	/** text shown in the list */
	label: string;
	/** value written into the config */
	value: string;
}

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
 * Entries for the airport field: airports with scheduled service, "FRA - Frankfurt (Name)".
 *
 * @param airports airport database
 * @param lang language of the admin UI
 */
export function buildAirportOptions(airports: any[], lang: string): SettingsOption[] {
	const out: SettingsOption[] = [];

	for (const a of airports) {
		const iata = iataOf(a);

		if (!iata || a.scheduled === false) {
			continue;
		}

		const city = cityOf(a, lang);
		const name = String(a.name || '').trim();
		const label = `${iata} - ${city || name}${city && name && !name.includes(city) ? ` (${name})` : ''}`;

		out.push({ label, value: iata });
	}

	return out;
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

/**
 * Looks up an address with OpenStreetMap Nominatim and returns the home coordinates.
 *
 * @param httpJson HTTP helper
 * @param query address, place or postcode
 */
export async function lookupHome(httpJson: SettingsHttpJson, query: string): Promise<SettingsLookupResult> {
	const q = String(query || '').trim();

	if (!q) {
		return { error: 'Please enter an address' };
	}

	try {
		const result = await httpJson(
			`https://nominatim.openstreetmap.org/search?${new URLSearchParams({ q, format: 'json', limit: '1' }).toString()}`,
		);
		const r = Array.isArray(result) ? result[0] : null;
		const lat = Number(r?.lat);
		const lon = Number(r?.lon);

		if (!Number.isFinite(lat) || !Number.isFinite(lon)) {
			return { error: 'Address not found' };
		}

		return { native: { homeLat: Number(lat.toFixed(6)), homeLon: Number(lon.toFixed(6)) } };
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
