/**
 * Backend of the admin settings page (jsonConfig): airport and address lookup
 * and the URL of the map preview. The admin UI asks for these with `sendTo`.
 */

/** Default announcement text (same as in io-package.json) */
export const DEFAULT_SPEECH_TEMPLATE =
	'{modeSpeechText}: {airlineName} {bestCallsign} {routeDirectionText} {routeOtherAirport} in {altitudeFt} ft. {windowPositionSpeechText}.';

/** Option of a select field */
export interface SettingsOption {
	/** text shown in the list */
	label: string;
	/** value written into the config */
	value: string;
}

/** Separates the typed text from the picked entry in the value of a suggestion */
const PICK_SEP = ' :: ';

/** Airports shown before anything is typed */
const POPULAR_AIRPORTS = [
	'FRA',
	'MUC',
	'BER',
	'DUS',
	'HAM',
	'STR',
	'CGN',
	'HAJ',
	'NUE',
	'VIE',
	'ZRH',
	'AMS',
	'CDG',
	'LHR',
	'IST',
];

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
 * Matches for the airport field: best first (exact IATA code, code prefix, city prefix, then
 * everything that contains the text). The value of every entry starts with the typed text, so
 * a pick made for older text can be told from one made for the current text.
 *
 * @param airports airport database
 * @param query text typed so far
 * @param lang language of the admin UI
 */
export function suggestAirports(airports: any[], query: string, lang: string): SettingsOption[] {
	const typed = String(query || '');
	const q = normalizeSearchText(typed);
	const popular = q.length < 2;
	const ranked: { rank: number; option: SettingsOption }[] = [];

	for (const a of airports) {
		const iata = iataOf(a);

		if (!iata || a.scheduled === false) {
			continue;
		}

		const city = cityOf(a, lang);
		const name = String(a.name || '').trim();
		const label = `${iata} - ${city || name}${city && name && !name.includes(city) ? ` (${name})` : ''}`;
		const lc = iata.toLowerCase();

		if (
			popular
				? !POPULAR_AIRPORTS.includes(iata)
				: !normalizeSearchText(`${label} ${a.name || ''}`).includes(q) && !lc.includes(q)
		) {
			continue;
		}

		const rank = lc === q ? 0 : lc.startsWith(q) ? 1 : normalizeSearchText(city).startsWith(q) ? 2 : 3;

		ranked.push({ rank, option: { label, value: `${typed}${PICK_SEP}${iata}` } });
	}

	const list = ranked
		.sort((x, y) => x.rank - y.rank || x.option.label.localeCompare(y.option.label))
		.slice(0, 15)
		.map(r => r.option);

	return list.length ? list : [{ label: 'No airport found', value: 'hint:airport' }];
}

/**
 * Finds an airport by IATA code or by city / airport name and returns the form values.
 *
 * @param airports airport database
 * @param query IATA code, city or airport name
 * @param lang language of the admin UI
 * @param pick value of the picked match, only used if it was made for the current text
 */
export function lookupAirport(airports: any[], query: string, lang: string, pick = ''): SettingsLookupResult {
	const prefix = `${String(query || '')}${PICK_SEP}`;
	const q = normalizeSearchText(String(pick || '').startsWith(prefix) ? String(pick).slice(prefix.length) : query);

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

/** Last address matches by option value, so a picked match needs no second request */
const ADDRESS_CACHE = new Map<string, AddressHit>();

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
 * Matches for the address field (Photon, OpenStreetMap data). The value of every entry
 * starts with the typed text, see `suggestAirports`.
 *
 * @param httpJson HTTP helper
 * @param query text typed so far
 * @param lang language of the admin UI
 */
export async function suggestAddresses(
	httpJson: SettingsHttpJson,
	query: string,
	lang: string,
): Promise<SettingsOption[]> {
	const q = String(query || '');
	const hint = [{ label: 'Start typing an address', value: 'hint:address' }];

	if (q.trim().length < 3) {
		return hint;
	}

	try {
		const out: SettingsOption[] = [];

		for (const hit of await fetchAddresses(httpJson, q.trim(), lang)) {
			const value = `${q}${PICK_SEP}${hit.label}`;

			out.push({ label: hit.label, value });
			ADDRESS_CACHE.set(value, hit);
		}

		while (ADDRESS_CACHE.size > 200) {
			ADDRESS_CACHE.delete(ADDRESS_CACHE.keys().next().value as string);
		}

		return out.length ? out : [{ label: 'Address not found', value: 'hint:address' }];
	} catch {
		return hint;
	}
}

/**
 * Finds the home coordinates of an address, place or postcode (Photon first, OpenStreetMap
 * Nominatim as fallback) and returns the form values.
 *
 * @param httpJson HTTP helper
 * @param query address, place or postcode as typed
 * @param lang language of the admin UI
 * @param pick value of the picked match, only used if it was made for the current text
 */
export async function lookupHome(
	httpJson: SettingsHttpJson,
	query: string,
	lang = 'en',
	pick = '',
): Promise<SettingsLookupResult> {
	const q = String(query || '').trim();

	if (!q) {
		return { error: 'Please enter an address' };
	}

	const done = (hit: AddressHit): SettingsLookupResult => ({
		native: { homeLat: Number(hit.lat.toFixed(6)), homeLon: Number(hit.lon.toFixed(6)), homeSearch: hit.label },
	});

	const picked = String(pick || '').startsWith(`${String(query || '')}${PICK_SEP}`)
		? ADDRESS_CACHE.get(pick)
		: undefined;

	if (picked) {
		return done(picked);
	}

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
