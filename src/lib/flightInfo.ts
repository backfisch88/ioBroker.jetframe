import type { Aircraft, JetFrameConfig, AdapterLike } from './types';
import { t } from './lang';
import { getStandingData } from './standingData';

export type HttpJson = (url: string, post?: unknown) => Promise<any>;
export type HttpText = (url: string) => Promise<string>;

const adsbLolRouteCache: Record<string, CacheEntry<any>> = {};
const adsbdbCallsignCache: Record<string, CacheEntry<any>> = {};
const hexdbRouteCache: Record<string, CacheEntry<any>> = {};
const hexdbAirlineCache: Record<string, CacheEntry<any>> = {};

const CACHE = {
	adsbLolMs: 6 * 60 * 60 * 1000,
	adsbdbMs: 12 * 60 * 60 * 1000,
	hexdbRouteMs: 6 * 60 * 60 * 1000,
	hexdbAirlineMs: 24 * 60 * 60 * 1000,
};

interface CacheEntry<T> {
	ts: number;
	data?: T | null;
}

/**
 *
 */
export async function enrichFlightInfo(
	adapter: AdapterLike,
	config: JetFrameConfig,
	a: Aircraft,
	httpJson: HttpJson,
	httpText: HttpText,
	logDebug: (msg: string, level?: number) => void,
	logWarn: (msg: string) => void,
): Promise<Aircraft> {
	if (!a.callsign) {
		return {
			...a,
			aircraftType: a.aircraftType || a.type || '',
			...buildSpecialInfo(a),
		};
	}

	try {
		const operationalCallsign = clean(a.callsign).toUpperCase();

		const standing = getStandingData();
		const standingAirline = standing?.airlineForCallsign(operationalCallsign) || null;

		// Route from the local standing data, checked against the flight mode
		// (a landing flight must end at the home airport, a departing one start there).
		const standingRoute = standing?.routeFor(operationalCallsign, a.mode || '', {
			iata: config.airport?.iata,
			icao: config.airport?.icao,
		});

		// ADSBDB is only asked when the standing data cannot provide airline and route.
		const operationalData =
			standingAirline && standingRoute?.route
				? null
				: await loadAdsbdbByCallsign(operationalCallsign, httpJson, logDebug, logWarn);

		// Airline of the flight from the standing data (callsign prefix); the
		// online HexDB lookup (owner of the aircraft by its hex) is also kept as ownerName:
		// wet-lease machines fly under another airline's callsign but wear their owner's livery.
		const hexOwner = await resolveAirlineViaHexDb(a.hex, httpText, logDebug);
		const hexAirline = standingAirline ? null : hexOwner;

		let parsed = parseAdsbdbResponse(config, operationalData, a, operationalCallsign, operationalCallsign);

		if (standingAirline) {
			parsed.airlineName = standingAirline.name;
			parsed.airlineIata = standingAirline.iata || parsed.airlineIata || '';
			parsed.airlineIcao = standingAirline.icao;
			logDebug(`Standing data airline: ${parsed.airlineName}`);
		} else if (hexAirline?.name) {
			parsed.airlineName = hexAirline.name;
			parsed.airlineIata = hexAirline.iata || parsed.airlineIata || '';
			parsed.airlineIcao = hexAirline.icao || parsed.airlineIcao || guessAirlineIcao(operationalCallsign);
			logDebug(`HexDB airline preferred: ${parsed.airlineName}`);
		}

		parsed.ownerName = hexOwner?.name || '';

		let routeFound = false;

		// 1) Route from the local standing data (looked up above).
		if (standingRoute?.route) {
			parsed.routeCallsign = operationalCallsign;
			parsed.originIata = standingRoute.route.originIata;
			parsed.destIata = standingRoute.route.destIata;
			parsed.routeReliable = true;
			parsed.routeWarning = t(config.contentLang, 'routeStandingData');
			parsed.routeSource = 'standing-data+airportjson';
			parsed.routeText = `${parsed.originIata} → ${parsed.destIata}`;
			routeFound = true;
		} else if (standingRoute?.reason === 'mode-conflict') {
			logDebug(
				`Standing data route for ${operationalCallsign} contradicts flight mode ${a.mode} – asking online sources`,
			);
		}

		// 2) Online sources only when the standing data has no usable route.
		const hexRoute = routeFound
			? null
			: await resolveRouteViaHexDb(adapter, operationalCallsign, httpJson, logDebug, logWarn, config);

		if (hexRoute?.originIata && hexRoute?.destIata) {
			parsed.routeCallsign = hexRoute.routeCallsign || parsed.routeCallsign || operationalCallsign;

			parsed.originIata = hexRoute.originIata;
			parsed.destIata = hexRoute.destIata;
			parsed.routeReliable = true;
			parsed.routeWarning = t(config.contentLang, 'routeHexdbOnly');
			parsed.routeSource = 'hexdb-route+airportjson';
			parsed.routeText = `${parsed.originIata} → ${parsed.destIata}`;
			routeFound = true;
		}

		if (!routeFound) {
			const adsbdbRoute = parseAdsbdbRouteFallback(operationalData, a.mode || '', config);

			if (adsbdbRoute?.originIata && adsbdbRoute?.destIata) {
				parsed.routeCallsign = adsbdbRoute.routeCallsign || parsed.routeCallsign || operationalCallsign;

				parsed.originIata = adsbdbRoute.originIata;
				parsed.destIata = adsbdbRoute.destIata;
				parsed.routeReliable = true;
				parsed.routeWarning = t(config.contentLang, 'routeAdsbdbFallback');
				parsed.routeSource = 'adsbdb-route-fallback+airportjson';
				parsed.routeText = `${parsed.originIata} → ${parsed.destIata}`;
				routeFound = true;
			}
		}

		if (!routeFound) {
			const lolRoute = await resolveRouteViaAdsbLol(operationalCallsign, a, httpJson, logDebug, config);

			if (lolRoute?.originIata && lolRoute?.destIata) {
				parsed.routeCallsign = lolRoute.routeCallsign || parsed.routeCallsign || operationalCallsign;

				parsed.originIata = lolRoute.originIata;
				parsed.destIata = lolRoute.destIata;
				parsed.routeReliable = true;
				parsed.routeWarning = t(config.contentLang, 'routeAdsbLolFallback');
				parsed.routeSource = 'adsblol-routeset+airportjson';
				parsed.routeText = `${parsed.originIata} → ${parsed.destIata}`;
				routeFound = true;
			}
		}

		if (!routeFound) {
			parsed = makeUnknownAirportRoute(a.mode || '', parsed, config);
		}

		parsed = await applyAirportNamesFromJson(adapter, config, parsed, logWarn);

		const baseInfo: Partial<Aircraft> = {
			...parsed,

			operationalCallsign,

			aircraftType: parsed.aircraftType || a.aircraftType || a.type || '',

			aircraftModel:
				parsed.aircraftModel || parsed.aircraftType || a.aircraftModel || a.aircraftType || a.type || '',
		};

		const specialInfo = buildSpecialInfo({
			...a,
			...baseInfo,
		});

		return {
			...a,
			...baseInfo,
			...specialInfo,
		};
	} catch (e) {
		logWarn(`FlightInfo error: ${errorText(e)}`);

		return {
			...a,
			aircraftType: a.aircraftType || a.type || '',
			...buildSpecialInfo(a),
		};
	}
}

async function resolveAirlineViaHexDb(
	hex: string,
	httpText: HttpText,
	logDebug: (msg: string, level?: number) => void,
): Promise<{ name: string; iata: string; icao: string } | null> {
	const cleanHex = clean(hex)
		.toLowerCase()
		.replace(/[^a-f0-9]/g, '');

	if (!cleanHex) {
		return null;
	}

	const now = Date.now();
	const cached = hexdbAirlineCache[cleanHex];

	if (cached && now - cached.ts < CACHE.hexdbAirlineMs) {
		logDebug(`HexDB airline cache hit: ${cleanHex}`);
		return cached.data || null;
	}

	try {
		logDebug(`HexDB airline request: ${cleanHex}`);

		const data = await httpText(`https://hexdb.io/hex-airline?hex=${encodeURIComponent(cleanHex)}`);

		const name = clean(data);

		if (!name || name.toLowerCase().includes('not found')) {
			hexdbAirlineCache[cleanHex] = {
				ts: now,
				data: null,
			};

			return null;
		}

		const result = normalizeHexDbAirlineName(name);

		hexdbAirlineCache[cleanHex] = {
			ts: now,
			data: result,
		};

		return result;
	} catch (e) {
		hexdbAirlineCache[cleanHex] = {
			ts: now,
			data: null,
		};

		logDebug(`HexDB airline not usable: ${errorText(e)}`);
		return null;
	}
}

function normalizeHexDbAirlineName(name: string): { name: string; iata: string; icao: string } {
	return {
		name: clean(name),
		iata: '',
		icao: '',
	};
}

/************************************************************
 * ADSBDB
 ************************************************************/

async function loadAdsbdbByCallsign(
	callsign: string,
	httpJson: HttpJson,
	logDebug: (msg: string, level?: number) => void,
	logWarn: (msg: string) => void,
): Promise<null> {
	const cs = clean(callsign).toUpperCase();

	if (!cs || cs.length < 3) {
		logDebug('ADSBDB skipped: invalid callsign');
		return null;
	}

	const now = Date.now();
	const cached = adsbdbCallsignCache[cs];

	if (cached && now - cached.ts < CACHE.adsbdbMs) {
		logDebug(`ADSBDB cache hit: ${cs}`);
		return cached.data || null;
	}

	try {
		logDebug(`ADSBDB request ONCE: ${cs}`);

		const data = await httpJson(`https://api.adsbdb.com/v0/callsign/${encodeURIComponent(cs)}`);

		adsbdbCallsignCache[cs] = {
			ts: now,
			data: data || null,
		};

		return data || null;
	} catch (e) {
		adsbdbCallsignCache[cs] = {
			ts: now,
			data: null,
		};

		const message = errorText(e);

		if (/HTTP (400|404) at/.test(message)) {
			logDebug(`ADSBDB not found for ${cs}: ${message}`);
		} else {
			logWarn(`ADSBDB error cached for ${cs}: ${message}`);
		}
		return null;
	}
}

function parseAdsbdbResponse(
	config: JetFrameConfig,
	data: any,
	a: Aircraft,
	operationalCallsign: string,
	routeCallsign: string,
): ParsedInfo {
	const response = data?.response || {};
	const route = response.flightroute || null;
	const aircraft = response.aircraft || null;

	const airlineName = route?.airline ? clean(route.airline.name) : guessAirlineName(operationalCallsign);

	const airlineIata = route?.airline ? clean(route.airline.iata) : guessAirlineIata(operationalCallsign);

	const airlineIcao = route?.airline ? clean(route.airline.icao) : guessAirlineIcao(operationalCallsign);

	const aircraftType = aircraft ? clean(aircraft.type) : a.type || '';
	const aircraftModel = (aircraft ? clean(aircraft.model) : '') || aircraftType || a.aircraftModel || '';
	const registration = aircraft ? clean(aircraft.registration) : a.registration || '';
	return {
		operationalCallsign,
		routeCallsign,

		airlineName,
		airlineIata,
		airlineIcao,

		originIata: '',
		destIata: '',
		originName: '',
		destName: '',
		routeText: '',
		routeTextLong: '',
		routeReliable: false,
		routeWarning: '',
		routeSource: 'adsbdb-no-route',

		aircraftModel,
		aircraftType,
		registration,
	};
}

function parseAdsbdbRouteFallback(data: any, mode: string, config: JetFrameConfig): RouteResult | null {
	const response = data?.response || {};
	const route = response.flightroute || null;

	if (!route) {
		return null;
	}

	const originIata = route.origin ? clean(route.origin.iata_code).toUpperCase() : '';

	const destIata = route.destination ? clean(route.destination.iata_code).toUpperCase() : '';

	const callsign = clean(route.callsign || route.flight_number || '').toUpperCase();

	if (!isIataCode(originIata) || !isIataCode(destIata)) {
		return null;
	}
	if (originIata === destIata) {
		return null;
	}

	if (mode === 'TAKEOFF' && originIata !== config.airport.iata) {
		return null;
	}
	if (mode === 'LANDING' && destIata !== config.airport.iata) {
		return null;
	}

	return {
		routeCallsign: callsign,
		originIata,
		destIata,
	};
}

/************************************************************
 * HexDB Route
 ************************************************************/

async function resolveRouteViaHexDb(
	adapter: AdapterLike,
	operationalCallsign: string,
	httpJson: HttpJson,
	logDebug: (msg: string, level?: number) => void,
	logWarn: (msg: string) => void,
	config: JetFrameConfig,
): Promise<RouteResult | null> {
	const op = clean(operationalCallsign).toUpperCase();

	if (!op) {
		return null;
	}

	const now = Date.now();
	const cached = hexdbRouteCache[op];

	if (cached && now - cached.ts < CACHE.hexdbRouteMs) {
		logDebug(`HexDB route cache hit: ${op}`);
		return cached.data || null;
	}

	try {
		const url = `https://hexdb.io/api/v1/route/icao/${encodeURIComponent(op)}`;

		logDebug(`HexDB route request: ${op} → ${url}`);

		const data = await httpJson(url);

		if (data?.status === '404' || data?.error) {
			hexdbRouteCache[op] = {
				ts: now,
				data: null,
			};

			logDebug(`HexDB route not found: ${op}`);
			return null;
		}

		const routeRaw = clean(data?.route).toUpperCase();

		if (!routeRaw || !routeRaw.includes('-')) {
			hexdbRouteCache[op] = {
				ts: now,
				data: null,
			};

			return null;
		}

		const parts = routeRaw.split('-').map(x => clean(x).toUpperCase());
		const originIcao = parts[0] || '';
		const destIcao = parts[1] || '';

		if (!isIcaoCode(originIcao) || !isIcaoCode(destIcao)) {
			hexdbRouteCache[op] = {
				ts: now,
				data: null,
			};

			return null;
		}

		const originIata = await iataFromIcao(adapter, config, originIcao);
		const destIata = await iataFromIcao(adapter, config, destIcao);

		if (!originIata || !destIata) {
			hexdbRouteCache[op] = {
				ts: now,
				data: null,
			};

			logDebug(`HexDB route without IATA mapping: ${originIcao}-${destIcao}`);
			return null;
		}

		const result: RouteResult = {
			routeCallsign: clean(data?.flight).toUpperCase() || op,
			originIata,
			destIata,
			isLive: true,
		};

		hexdbRouteCache[op] = {
			ts: now,
			data: result,
		};

		logDebug(`HexDB route parsed: ${op} | ${originIata} → ${destIata}`);

		return result;
	} catch (e) {
		hexdbRouteCache[op] = {
			ts: now,
			data: null,
		};

		logDebug(`HexDB route error for ${op}: ${errorText(e)}`);
		return null;
	}
}

async function iataFromIcao(adapter: AdapterLike, config: JetFrameConfig, icao: string): Promise<string> {
	icao = clean(icao).toUpperCase();

	if (!icao) {
		return '';
	}

	// fast local main-airport shortcut
	if (icao === clean(config.airport.icao).toUpperCase()) {
		return clean(config.airport.iata).toUpperCase();
	}

	try {
		const st = await adapter.getForeignStateAsync(config.airportJsonDp);
		const raw = st?.val ? String(st.val) : '';

		if (!raw || raw === '[]') {
			return '';
		}

		const airports = JSON.parse(raw);

		if (!Array.isArray(airports)) {
			return '';
		}

		const found = airports.find((a: any) => clean(a.icao || a.ICAO).toUpperCase() === icao);

		if (!found) {
			return '';
		}

		return clean(found.iata || found.IATA || '').toUpperCase();
	} catch {
		return '';
	}
}

function isIcaoCode(code: string): boolean {
	code = clean(code).toUpperCase();
	return /^[A-Z]{4}$/.test(code);
}

/************************************************************
 * adsb.lol route set (ODbL, free, position checked)
 ************************************************************/

async function resolveRouteViaAdsbLol(
	callsign: string,
	a: Aircraft,
	httpJson: HttpJson,
	logDebug: (msg: string, level?: number) => void,
	config: JetFrameConfig,
): Promise<RouteResult | null> {
	const cs = clean(callsign).toUpperCase();

	if (!cs || cs.length < 3 || typeof a.lat !== 'number' || typeof a.lon !== 'number') {
		return null;
	}

	const now = Date.now();
	const cached = adsbLolRouteCache[cs];

	if (cached && now - cached.ts < CACHE.adsbLolMs) {
		return cached.data ? parseAdsbLolRoute(cached.data, cs, a.mode || '', config) : null;
	}

	try {
		logDebug(`adsb.lol routeset request ONCE: ${cs}`);

		const data = await httpJson('https://api.adsb.lol/api/0/routeset', {
			planes: [{ callsign: cs, lat: a.lat, lng: a.lon }],
		});

		adsbLolRouteCache[cs] = { ts: now, data: data || null };

		return data ? parseAdsbLolRoute(data, cs, a.mode || '', config) : null;
	} catch (e) {
		adsbLolRouteCache[cs] = { ts: now, data: null };

		logDebug(`adsb.lol routeset failed for ${cs}: ${errorText(e)}`);

		return null;
	}
}

function parseAdsbLolRoute(data: any, cs: string, mode: string, config: JetFrameConfig): RouteResult | null {
	const list: any[] = Array.isArray(data) ? data : data ? [data] : [];
	const item = list.find(x => clean(x?.callsign).toUpperCase() === cs) || list[0];

	if (!item || item.plausible === false) {
		return null;
	}

	let originIata = '';
	let destIata = '';

	const airports: any[] = Array.isArray(item.airports) ? item.airports : [];

	if (airports.length >= 2) {
		originIata = clean(airports[0]?.iata).toUpperCase();
		destIata = clean(airports[airports.length - 1]?.iata).toUpperCase();
	}

	if ((!isIataCode(originIata) || !isIataCode(destIata)) && typeof item._airport_codes_iata === 'string') {
		const parts = item._airport_codes_iata.split('-');

		originIata = clean(parts[0]).toUpperCase();
		destIata = clean(parts[parts.length - 1]).toUpperCase();
	}

	if (!isIataCode(originIata) || !isIataCode(destIata) || originIata === destIata) {
		return null;
	}

	if (mode === 'TAKEOFF' && originIata !== config.airport.iata) {
		return null;
	}
	if (mode === 'LANDING' && destIata !== config.airport.iata) {
		return null;
	}

	return { routeCallsign: cs, originIata, destIata };
}

/************************************************************
 * Airport names / unknown route
 ************************************************************/

async function applyAirportNamesFromJson(
	adapter: AdapterLike,
	config: JetFrameConfig,
	parsed: ParsedInfo,
	logWarn: (msg: string) => void,
): Promise<ParsedInfo> {
	const originName = parsed.originIata ? await cityNameFromIata(adapter, config, parsed.originIata, logWarn) : '';

	const destName = parsed.destIata ? await cityNameFromIata(adapter, config, parsed.destIata, logWarn) : '';

	parsed.originName = originName;
	parsed.destName = destName;

	if (parsed.originIata && parsed.destIata) {
		parsed.routeText = `${parsed.originIata} → ${parsed.destIata}`;
	}

	if (originName && destName) {
		parsed.routeTextLong = `${originName} → ${destName}`;
	} else if (originName && !destName && parsed.destIata) {
		parsed.routeTextLong = `${originName} → ${parsed.destIata}`;
	} else if (!originName && destName && parsed.originIata) {
		parsed.routeTextLong = `${parsed.originIata} → ${destName}`;
	} else {
		parsed.routeTextLong = '';
	}

	return parsed;
}

async function cityNameFromIata(
	adapter: AdapterLike,
	config: JetFrameConfig,
	iata: string,
	logWarn: (msg: string) => void,
): Promise<string> {
	const useGermanNames = config.contentLang === 'de';
	const code = clean(iata).toUpperCase();

	if (!code) {
		return '';
	}

	try {
		const st = await adapter.getForeignStateAsync(config.airportJsonDp);
		const raw = st?.val ? String(st.val) : '';

		if (!raw || raw === '[]') {
			return code;
		}

		const airports = JSON.parse(raw);

		if (!Array.isArray(airports)) {
			return code;
		}

		const found = airports.find((a: any) => clean(a.iata || a.IATA).toUpperCase() === code);

		if (!found) {
			return code;
		}

		// Prefer municipality:
		// IAD => Washington instead of Dulles
		// CDG => Paris instead of Roissy

		const cityDe = clean(found.city_DE);

		const municipality = clean(found.municipality);

		const city = clean(found.city);

		const airport = clean(found.airport || found.name);

		if (useGermanNames && cityDe && cityDe.length >= 3) {
			return cityDe;
		}

		if (municipality && municipality.length >= 3 && !/airport|flug|intl|international/i.test(municipality)) {
			return municipality;
		}

		if (city && city.length >= 3) {
			return city;
		}

		if (airport) {
			return airport
				.replace(/international airport/gi, '')
				.replace(/international/gi, '')
				.replace(/airport/gi, '')
				.replace(/\s+/g, ' ')
				.trim();
		}

		return code;
	} catch (e) {
		logWarn(`airportjson lookup error for ${code}: ${errorText(e)}`);
		return code;
	}
}

function makeUnknownAirportRoute(mode: string, parsed: ParsedInfo, config: JetFrameConfig): ParsedInfo {
	const A = config.airport.iata;

	if (mode === 'TAKEOFF') {
		return {
			...parsed,
			originIata: A,
			destIata: '',
			originName: '',
			destName: '',
			routeText: `${A} → ?`,
			routeTextLong: '',
			routeReliable: false,
			routeWarning: t(config.contentLang, 'routeDestUnknown'),
			routeSource: 'no-route',
		};
	}

	if (mode === 'LANDING') {
		return {
			...parsed,
			originIata: '',
			destIata: A,
			originName: '',
			destName: '',
			routeText: `? → ${A}`,
			routeTextLong: '',
			routeReliable: false,
			routeWarning: t(config.contentLang, 'routeOriginUnknown'),
			routeSource: 'no-route',
		};
	}

	return {
		...parsed,
		originIata: '',
		destIata: '',
		routeText: '',
		routeTextLong: '',
		routeReliable: false,
		routeWarning: t(config.contentLang, 'routeUnknown'),
		routeSource: 'no-route',
	};
}

/************************************************************
 * Guessing / special
 ************************************************************/

function buildSpecialInfo(a: Partial<Aircraft>): Partial<Aircraft> {
	const model = String(a.aircraftModel || a.aircraftType || a.type || '').toUpperCase();

	const callsign = String(a.callsign || '').toUpperCase();

	const tags: string[] = [];
	let score = 0;

	// --------------------------------------------------
	// A380
	// --------------------------------------------------

	if (/A38/i.test(model)) {
		tags.push('Airbus A380');
		score += 10;
	}
	// --------------------------------------------------
	// B747 / Jumbo
	// --------------------------------------------------

	if (/B74/i.test(model)) {
		tags.push('Boeing 747');
		score += 8;
	}

	// --------------------------------------------------
	// Beluga
	// --------------------------------------------------

	if (containsAny(model, ['BELUGA'])) {
		tags.push('Airbus Beluga');
		score += 10;
	}

	// --------------------------------------------------
	// Antonov
	// --------------------------------------------------

	if (containsAny(model, ['AN-124', 'ANTONOV', 'AN225', 'AN-225'])) {
		tags.push('Antonov');
		score += 10;
	}

	// --------------------------------------------------
	// Government/military flight
	// --------------------------------------------------

	if (containsAny(callsign, ['GAF', 'GOV', 'BAF', 'NAF', 'RCH', 'IAM'])) {
		tags.push('Government/military flight');
		score += 8;
	}

	return {
		isSpecial: score >= 8,
		specialText: tags.length ? tags.join(', ') : '',
	};
}

function guessAirlineIata(callsign: string): string {
	callsign = clean(callsign).toUpperCase();

	const map: Record<string, string> = {
		DLH: 'LH',
		CFG: 'DE',
		CPA: 'CX',
		KAL: 'KE',
		GEC: 'LH',
		BOX: '3S',
		EWG: 'EW',
		RYR: 'FR',
		EZY: 'U2',
		BAW: 'BA',
		KLM: 'KL',
		AFR: 'AF',
		SWR: 'LX',
		AUA: 'OS',
		SIA: 'SQ',
		THY: 'TK',
		UAE: 'EK',
		QTR: 'QR',
		CCA: 'CA',
		ROT: 'RO',
		SAS: 'SK',
		SEH: 'GQ',
	};

	return map[callsign.substring(0)] || '';
}

function guessAirlineIcao(callsign: string): string {
	callsign = clean(callsign).toUpperCase();
	return callsign.length >= 3 ? callsign.substring(0, 3) : '';
}

function guessAirlineName(callsign: string): string {
	callsign = clean(callsign).toUpperCase();

	if (callsign.startsWith('DLH')) {
		return 'Lufthansa';
	}
	if (callsign.startsWith('CFG')) {
		return 'Condor';
	}
	if (callsign.startsWith('CPA')) {
		return 'Cathay Pacific';
	}
	if (callsign.startsWith('KAL')) {
		return 'Korean Air Cargo';
	}
	if (callsign.startsWith('GEC')) {
		return 'Lufthansa Cargo';
	}
	if (callsign.startsWith('BOX')) {
		return 'AeroLogic';
	}
	if (callsign.startsWith('EWG')) {
		return 'Eurowings';
	}
	if (callsign.startsWith('RYR')) {
		return 'Ryanair';
	}
	if (callsign.startsWith('EZY')) {
		return 'easyJet';
	}
	if (callsign.startsWith('BAW')) {
		return 'British Airways';
	}
	if (callsign.startsWith('KLM')) {
		return 'KLM';
	}
	if (callsign.startsWith('AFR')) {
		return 'Air France';
	}
	if (callsign.startsWith('SWR')) {
		return 'SWISS';
	}
	if (callsign.startsWith('AUA')) {
		return 'Austrian';
	}
	if (callsign.startsWith('SIA')) {
		return 'Singapore Airlines';
	}
	if (callsign.startsWith('THY')) {
		return 'Turkish Airlines';
	}
	if (callsign.startsWith('UAE')) {
		return 'Emirates';
	}
	if (callsign.startsWith('QTR')) {
		return 'Qatar Airways';
	}
	if (callsign.startsWith('CCA')) {
		return 'Air China';
	}
	if (callsign.startsWith('ROT')) {
		return 'TAROM';
	}
	if (callsign.startsWith('SAS')) {
		return 'SAS';
	}
	if (callsign.startsWith('SEH')) {
		return 'Sky Express';
	}

	return '';
}

/************************************************************
 * Helpers
 ************************************************************/

function isIataCode(code: string): boolean {
	code = clean(code).toUpperCase();

	if (!/^[A-Z]{3}$/.test(code)) {
		return false;
	}

	const bad = [
		'THE',
		'AND',
		'FOR',
		'YOU',
		'ARE',
		'NOT',
		'YES',
		'NEW',
		'OLD',
		'AIR',
		'API',
		'APP',
		'MAP',
		'UTC',
		'ETA',
		'STD',
		'STA',
		'ATD',
		'ATA',
		'IMG',
		'PNG',
		'JPG',
		'WEB',
		'CSS',
		'DIV',
		'SVG',
		'WWW',
		'TOP',
		'VAR',
		'REL',
		'ORG',
		'USE',
		'DAY',
		'PER',
		'MMM',
		'MAY',
		'BTN',
		'HEX',
		'NET',
		'SRC',
		'PAN',
		'COL',
		'VON',
		'NACH',
		'ABF',
		'ANK',
		'LIVE',
	];

	return !bad.includes(code);
}

function containsAny(text: string, arr: string[]): boolean {
	text = String(text || '').toUpperCase();
	return arr.some(x => text.includes(String(x).toUpperCase()));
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

/************************************************************
 * Interfaces
 ************************************************************/

type ParsedInfo = Partial<Aircraft>;

interface RouteResult {
	routeCallsign?: string;
	originIata: string;
	destIata: string;
	isLive?: boolean;
}
