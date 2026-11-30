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

/** One airport match of the search page */
export interface AirportHit {
	/** text shown in the list, "FRA - Frankfurt (Name)" */
	label: string;
	/** IATA code */
	iata: string;
}

/**
 * Airport search for the search page. Order: exact IATA code first ("fra" gives Frankfurt, "dus"
 * Düsseldorf), then codes that start with the text, then cities that start with it, then
 * everything else that contains it. Larger airports come first within each group.
 *
 * @param airports airport database
 * @param query text typed so far
 * @param lang language of the admin UI
 */
export function searchAirports(airports: any[], query: string, lang: string): AirportHit[] {
	const q = normalizeSearchText(query);

	if (q.length < 2) {
		return [];
	}

	const size = (a: any): number => ['large_airport', 'medium_airport'].indexOf(String(a.type || '')) + 1 || 3;
	const ranked: { group: number; size: number; hit: AirportHit }[] = [];

	for (const a of airports) {
		const iata = iataOf(a);

		if (!iata || a.scheduled === false) {
			continue;
		}

		const city = cityOf(a, lang);
		const name = String(a.name || '').trim();
		const label = `${iata} - ${city || name}${city && name && !name.includes(city) ? ` (${name})` : ''}`;
		const code = iata.toLowerCase();
		const cities = [normalizeSearchText(city), normalizeSearchText(a.city), normalizeSearchText(a.city_DE)];
		const group =
			code === q
				? 0
				: code.startsWith(q)
					? 1
					: [...cities, normalizeSearchText(name)].some(c => c.startsWith(q))
						? 2
						: normalizeSearchText(`${label} ${name} ${a.city || ''} ${a.city_DE || ''}`).includes(q)
							? 3
							: -1;

		if (group >= 0) {
			ranked.push({ group, size: size(a), hit: { label, iata } });
		}
	}

	return ranked
		.sort((x, y) => x.group - y.group || x.size - y.size || x.hit.iata.localeCompare(y.hit.iata))
		.slice(0, 10)
		.map(r => r.hit);
}

/** Airport picked on the search page, waiting for the "apply" button */
let pendingAirport = '';

/**
 * Remembers the airport picked on the search page. Nothing is saved until the apply button is pressed.
 *
 * @param iata IATA code
 */
export function setPendingAirport(iata: unknown): boolean {
	const code = typeof iata === 'string' ? iata.trim().toUpperCase() : '';

	if (!/^[A-Z0-9]{3}$/.test(code)) {
		return false;
	}

	pendingAirport = code;

	return true;
}

/**
 * Form values for the picked airport.
 *
 * @param airports airport database
 * @param lang language of the admin UI
 */
export function applyPendingAirport(airports: any[], lang: string): SettingsLookupResult {
	return pendingAirport ? lookupAirport(airports, pendingAirport, lang) : { error: 'Pick an airport first' };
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

/** One address match */
export interface AddressHit {
	label: string;
	lat: number;
	lon: number;
}

function photonLabel(p: Record<string, any>): string {
	const street = [p.street || p.name, p.housenumber].filter(Boolean).join(' ');
	const place = [p.postcode, p.city || p.town || p.village || p.county].filter(Boolean).join(' ');

	return [street, place, p.country].filter(Boolean).join(', ');
}

async function fetchAddresses(
	httpJson: SettingsHttpJson,
	query: string,
	lang: string,
	bias?: { lat: number; lon: number },
): Promise<AddressHit[]> {
	const params = new URLSearchParams({ q: query, limit: '6' });

	if (bias) {
		// hits near the current home first (a postcode exists in many countries)
		params.set('lat', String(bias.lat));
		params.set('lon', String(bias.lon));
	}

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

/** Address picked on the search page of the admin, waiting for the "apply" button */
let pendingHome: { lat: number; lon: number; label: string } | undefined;

/**
 * Remembers the address picked on the search page. Nothing is saved: the values only reach the
 * form when the user presses the apply button.
 *
 * @param lat latitude
 * @param lon longitude
 * @param label address text
 */
export function setPendingHome(lat: unknown, lon: unknown, label: unknown): boolean {
	const text = typeof label === 'string' ? label : '';
	const la = Number(lat);
	const lo = Number(lon);

	if (!Number.isFinite(la) || !Number.isFinite(lo) || Math.abs(la) > 90 || Math.abs(lo) > 180) {
		return false;
	}

	pendingHome = { lat: la, lon: lo, label: text.slice(0, 200) };

	return true;
}

/** Form values for the picked address */
export function applyPendingHome(): SettingsLookupResult {
	if (!pendingHome) {
		return { error: 'Pick an address first' };
	}

	return {
		native: {
			homeLat: Number(pendingHome.lat.toFixed(6)),
			homeLon: Number(pendingHome.lon.toFixed(6)),
			homeSearch: pendingHome.label,
		},
	};
}

/**
 * Address search for the search page (Photon, OpenStreetMap data).
 *
 * @param httpJson HTTP helper
 * @param query text typed so far
 * @param lang language of the admin UI
 * @param lat latitude to prefer hits near (optional)
 * @param lon longitude to prefer hits near (optional)
 */
export async function searchAddresses(
	httpJson: SettingsHttpJson,
	query: string,
	lang: string,
	lat?: unknown,
	lon?: unknown,
): Promise<AddressHit[]> {
	// "herrnröther str 27" -> "herrnröther straße 27": the service does not know the abbreviation
	const q = String(query || '')
		.trim()
		.slice(0, 120)
		.replace(/(\S)str\.?(?=\s|$)/gi, '$1straße')
		.replace(/(^|\s)str\.?(?=\s|$)/gi, '$1straße');

	const bias =
		lat !== undefined &&
		lat !== null &&
		lat !== '' &&
		lon !== undefined &&
		lon !== null &&
		lon !== '' &&
		Number.isFinite(Number(lat)) &&
		Number.isFinite(Number(lon))
			? { lat: Number(lat), lon: Number(lon) }
			: undefined;

	return q.length < 3 ? [] : fetchAddresses(httpJson, q, lang, bias);
}

/**
 * URL of the address search page served by the adapter's web server (same host logic as the map).
 *
 * @param msg `href` (address of the admin page), `webPort`, `lang`, `mode` (airport or address) and the home position
 */
export function buildSearchUrl(msg: Record<string, any>): string {
	const base = buildMapUrl(msg).replace('/settingsMap.html#', '/settingsSearch.html#');
	const q = new URLSearchParams({ lang: String(msg.lang || 'en') });

	if (msg.mode === 'airport') {
		q.set('mode', 'airport');
	}

	if (
		Number.isFinite(Number(msg.homeLat)) &&
		Number.isFinite(Number(msg.homeLon)) &&
		msg.homeLat !== null &&
		msg.homeLon !== null
	) {
		q.set('hLat', String(msg.homeLat));
		q.set('hLon', String(msg.homeLon));
	}

	return `${base.replace(/#.*$/, '')}#${q.toString()}`;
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
