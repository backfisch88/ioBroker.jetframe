"use strict";
var __defProp = Object.defineProperty;
var __getOwnPropDesc = Object.getOwnPropertyDescriptor;
var __getOwnPropNames = Object.getOwnPropertyNames;
var __hasOwnProp = Object.prototype.hasOwnProperty;
var __export = (target, all) => {
  for (var name in all)
    __defProp(target, name, { get: all[name], enumerable: true });
};
var __copyProps = (to, from, except, desc) => {
  if (from && typeof from === "object" || typeof from === "function") {
    for (let key of __getOwnPropNames(from))
      if (!__hasOwnProp.call(to, key) && key !== except)
        __defProp(to, key, { get: () => from[key], enumerable: !(desc = __getOwnPropDesc(from, key)) || desc.enumerable });
  }
  return to;
};
var __toCommonJS = (mod) => __copyProps(__defProp({}, "__esModule", { value: true }), mod);
var flightInfo_exports = {};
__export(flightInfo_exports, {
  enrichFlightInfo: () => enrichFlightInfo
});
module.exports = __toCommonJS(flightInfo_exports);
var import_lang = require("./lang");
var import_standingData = require("./standingData");
const adsbLolRouteCache = {};
const adsbdbCallsignCache = {};
const hexdbRouteCache = {};
const hexdbAirlineCache = {};
const CACHE = {
  adsbLolMs: 6 * 60 * 60 * 1e3,
  adsbdbMs: 12 * 60 * 60 * 1e3,
  hexdbRouteMs: 6 * 60 * 60 * 1e3,
  hexdbAirlineMs: 24 * 60 * 60 * 1e3
};
async function enrichFlightInfo(adapter, config, a, httpJson, httpText, logDebug, logWarn) {
  var _a, _b;
  if (!a.callsign) {
    return {
      ...a,
      aircraftType: a.aircraftType || a.type || "",
      ...buildSpecialInfo(a)
    };
  }
  try {
    const operationalCallsign = clean(a.callsign).toUpperCase();
    const standing = (0, import_standingData.getStandingData)();
    const standingAirline = (standing == null ? void 0 : standing.airlineForCallsign(operationalCallsign)) || null;
    const standingRoute = standing == null ? void 0 : standing.routeFor(operationalCallsign, a.mode || "", {
      iata: (_a = config.airport) == null ? void 0 : _a.iata,
      icao: (_b = config.airport) == null ? void 0 : _b.icao
    });
    const operationalData = standingAirline && (standingRoute == null ? void 0 : standingRoute.route) ? null : await loadAdsbdbByCallsign(operationalCallsign, httpJson, logDebug, logWarn);
    const hexOwner = await resolveAirlineViaHexDb(a.hex, httpText, logDebug);
    const hexAirline = standingAirline ? null : hexOwner;
    let parsed = parseAdsbdbResponse(config, operationalData, a, operationalCallsign, operationalCallsign);
    if (standingAirline) {
      parsed.airlineName = standingAirline.name;
      parsed.airlineIata = standingAirline.iata || parsed.airlineIata || "";
      parsed.airlineIcao = standingAirline.icao;
      logDebug(`Standing data airline: ${parsed.airlineName}`);
    } else if (hexAirline == null ? void 0 : hexAirline.name) {
      parsed.airlineName = hexAirline.name;
      parsed.airlineIata = hexAirline.iata || parsed.airlineIata || "";
      parsed.airlineIcao = hexAirline.icao || parsed.airlineIcao || guessAirlineIcao(operationalCallsign);
      logDebug(`HexDB airline preferred: ${parsed.airlineName}`);
    }
    parsed.ownerName = (hexOwner == null ? void 0 : hexOwner.name) || "";
    let routeFound = false;
    if (standingRoute == null ? void 0 : standingRoute.route) {
      parsed.routeCallsign = operationalCallsign;
      parsed.originIata = standingRoute.route.originIata;
      parsed.destIata = standingRoute.route.destIata;
      parsed.routeReliable = true;
      parsed.routeWarning = (0, import_lang.t)(config.contentLang, "routeStandingData");
      parsed.routeSource = "standing-data+airportjson";
      parsed.routeText = `${parsed.originIata} \u2192 ${parsed.destIata}`;
      routeFound = true;
    } else if ((standingRoute == null ? void 0 : standingRoute.reason) === "mode-conflict") {
      logDebug(
        `Standing data route for ${operationalCallsign} contradicts flight mode ${a.mode} \u2013 asking online sources`
      );
    }
    const hexRoute = routeFound ? null : await resolveRouteViaHexDb(adapter, operationalCallsign, httpJson, logDebug, logWarn, config);
    if ((hexRoute == null ? void 0 : hexRoute.originIata) && (hexRoute == null ? void 0 : hexRoute.destIata)) {
      parsed.routeCallsign = hexRoute.routeCallsign || parsed.routeCallsign || operationalCallsign;
      parsed.originIata = hexRoute.originIata;
      parsed.destIata = hexRoute.destIata;
      parsed.routeReliable = true;
      parsed.routeWarning = (0, import_lang.t)(config.contentLang, "routeHexdbOnly");
      parsed.routeSource = "hexdb-route+airportjson";
      parsed.routeText = `${parsed.originIata} \u2192 ${parsed.destIata}`;
      routeFound = true;
    }
    if (!routeFound) {
      const adsbdbRoute = parseAdsbdbRouteFallback(operationalData, a.mode || "", config);
      if ((adsbdbRoute == null ? void 0 : adsbdbRoute.originIata) && (adsbdbRoute == null ? void 0 : adsbdbRoute.destIata)) {
        parsed.routeCallsign = adsbdbRoute.routeCallsign || parsed.routeCallsign || operationalCallsign;
        parsed.originIata = adsbdbRoute.originIata;
        parsed.destIata = adsbdbRoute.destIata;
        parsed.routeReliable = true;
        parsed.routeWarning = (0, import_lang.t)(config.contentLang, "routeAdsbdbFallback");
        parsed.routeSource = "adsbdb-route-fallback+airportjson";
        parsed.routeText = `${parsed.originIata} \u2192 ${parsed.destIata}`;
        routeFound = true;
      }
    }
    if (!routeFound) {
      const lolRoute = await resolveRouteViaAdsbLol(operationalCallsign, a, httpJson, logDebug, config);
      if ((lolRoute == null ? void 0 : lolRoute.originIata) && (lolRoute == null ? void 0 : lolRoute.destIata)) {
        parsed.routeCallsign = lolRoute.routeCallsign || parsed.routeCallsign || operationalCallsign;
        parsed.originIata = lolRoute.originIata;
        parsed.destIata = lolRoute.destIata;
        parsed.routeReliable = true;
        parsed.routeWarning = (0, import_lang.t)(config.contentLang, "routeAdsbLolFallback");
        parsed.routeSource = "adsblol-routeset+airportjson";
        parsed.routeText = `${parsed.originIata} \u2192 ${parsed.destIata}`;
        routeFound = true;
      }
    }
    if (!routeFound) {
      parsed = makeUnknownAirportRoute(a.mode || "", parsed, config);
    }
    parsed = await applyAirportNamesFromJson(adapter, config, parsed, logWarn);
    const baseInfo = {
      ...parsed,
      operationalCallsign,
      aircraftType: parsed.aircraftType || a.aircraftType || a.type || "",
      aircraftModel: parsed.aircraftModel || parsed.aircraftType || a.aircraftModel || a.aircraftType || a.type || ""
    };
    const specialInfo = buildSpecialInfo({
      ...a,
      ...baseInfo
    });
    return {
      ...a,
      ...baseInfo,
      ...specialInfo
    };
  } catch (e) {
    logWarn(`FlightInfo error: ${errorText(e)}`);
    return {
      ...a,
      aircraftType: a.aircraftType || a.type || "",
      ...buildSpecialInfo(a)
    };
  }
}
async function resolveAirlineViaHexDb(hex, httpText, logDebug) {
  const cleanHex = clean(hex).toLowerCase().replace(/[^a-f0-9]/g, "");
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
    if (!name || name.toLowerCase().includes("not found")) {
      hexdbAirlineCache[cleanHex] = {
        ts: now,
        data: null
      };
      return null;
    }
    const result = normalizeHexDbAirlineName(name);
    hexdbAirlineCache[cleanHex] = {
      ts: now,
      data: result
    };
    return result;
  } catch (e) {
    hexdbAirlineCache[cleanHex] = {
      ts: now,
      data: null
    };
    logDebug(`HexDB airline not usable: ${errorText(e)}`);
    return null;
  }
}
function normalizeHexDbAirlineName(name) {
  return {
    name: clean(name),
    iata: "",
    icao: ""
  };
}
async function loadAdsbdbByCallsign(callsign, httpJson, logDebug, logWarn) {
  const cs = clean(callsign).toUpperCase();
  if (!cs || cs.length < 3) {
    logDebug("ADSBDB skipped: invalid callsign");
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
      data: data || null
    };
    return data || null;
  } catch (e) {
    adsbdbCallsignCache[cs] = {
      ts: now,
      data: null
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
function parseAdsbdbResponse(config, data, a, operationalCallsign, routeCallsign) {
  const response = (data == null ? void 0 : data.response) || {};
  const route = response.flightroute || null;
  const aircraft = response.aircraft || null;
  const airlineName = (route == null ? void 0 : route.airline) ? clean(route.airline.name) : guessAirlineName(operationalCallsign);
  const airlineIata = (route == null ? void 0 : route.airline) ? clean(route.airline.iata) : guessAirlineIata(operationalCallsign);
  const airlineIcao = (route == null ? void 0 : route.airline) ? clean(route.airline.icao) : guessAirlineIcao(operationalCallsign);
  const aircraftType = aircraft ? clean(aircraft.type) : a.type || "";
  const aircraftModel = (aircraft ? clean(aircraft.model) : "") || aircraftType || a.aircraftModel || "";
  const registration = aircraft ? clean(aircraft.registration) : a.registration || "";
  return {
    operationalCallsign,
    routeCallsign,
    airlineName,
    airlineIata,
    airlineIcao,
    originIata: "",
    destIata: "",
    originName: "",
    destName: "",
    routeText: "",
    routeTextLong: "",
    routeReliable: false,
    routeWarning: "",
    routeSource: "adsbdb-no-route",
    aircraftModel,
    aircraftType,
    registration
  };
}
function parseAdsbdbRouteFallback(data, mode, config) {
  const response = (data == null ? void 0 : data.response) || {};
  const route = response.flightroute || null;
  if (!route) {
    return null;
  }
  const originIata = route.origin ? clean(route.origin.iata_code).toUpperCase() : "";
  const destIata = route.destination ? clean(route.destination.iata_code).toUpperCase() : "";
  const callsign = clean(route.callsign || route.flight_number || "").toUpperCase();
  if (!isIataCode(originIata) || !isIataCode(destIata)) {
    return null;
  }
  if (originIata === destIata) {
    return null;
  }
  if (mode === "TAKEOFF" && originIata !== config.airport.iata) {
    return null;
  }
  if (mode === "LANDING" && destIata !== config.airport.iata) {
    return null;
  }
  return {
    routeCallsign: callsign,
    originIata,
    destIata
  };
}
async function resolveRouteViaHexDb(adapter, operationalCallsign, httpJson, logDebug, logWarn, config) {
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
    logDebug(`HexDB route request: ${op} \u2192 ${url}`);
    const data = await httpJson(url);
    if ((data == null ? void 0 : data.status) === "404" || (data == null ? void 0 : data.error)) {
      hexdbRouteCache[op] = {
        ts: now,
        data: null
      };
      logDebug(`HexDB route not found: ${op}`);
      return null;
    }
    const routeRaw = clean(data == null ? void 0 : data.route).toUpperCase();
    if (!routeRaw || !routeRaw.includes("-")) {
      hexdbRouteCache[op] = {
        ts: now,
        data: null
      };
      return null;
    }
    const parts = routeRaw.split("-").map((x) => clean(x).toUpperCase());
    const originIcao = parts[0] || "";
    const destIcao = parts[1] || "";
    if (!isIcaoCode(originIcao) || !isIcaoCode(destIcao)) {
      hexdbRouteCache[op] = {
        ts: now,
        data: null
      };
      return null;
    }
    const originIata = await iataFromIcao(adapter, config, originIcao);
    const destIata = await iataFromIcao(adapter, config, destIcao);
    if (!originIata || !destIata) {
      hexdbRouteCache[op] = {
        ts: now,
        data: null
      };
      logDebug(`HexDB route without IATA mapping: ${originIcao}-${destIcao}`);
      return null;
    }
    const result = {
      routeCallsign: clean(data == null ? void 0 : data.flight).toUpperCase() || op,
      originIata,
      destIata,
      isLive: true
    };
    hexdbRouteCache[op] = {
      ts: now,
      data: result
    };
    logDebug(`HexDB route parsed: ${op} | ${originIata} \u2192 ${destIata}`);
    return result;
  } catch (e) {
    hexdbRouteCache[op] = {
      ts: now,
      data: null
    };
    logDebug(`HexDB route error for ${op}: ${errorText(e)}`);
    return null;
  }
}
async function iataFromIcao(adapter, config, icao) {
  icao = clean(icao).toUpperCase();
  if (!icao) {
    return "";
  }
  if (icao === clean(config.airport.icao).toUpperCase()) {
    return clean(config.airport.iata).toUpperCase();
  }
  try {
    const st = await adapter.getForeignStateAsync(config.airportJsonDp);
    const raw = (st == null ? void 0 : st.val) ? String(st.val) : "";
    if (!raw || raw === "[]") {
      return "";
    }
    const airports = JSON.parse(raw);
    if (!Array.isArray(airports)) {
      return "";
    }
    const found = airports.find((a) => clean(a.icao || a.ICAO).toUpperCase() === icao);
    if (!found) {
      return "";
    }
    return clean(found.iata || found.IATA || "").toUpperCase();
  } catch {
    return "";
  }
}
function isIcaoCode(code) {
  code = clean(code).toUpperCase();
  return /^[A-Z]{4}$/.test(code);
}
async function resolveRouteViaAdsbLol(callsign, a, httpJson, logDebug, config) {
  const cs = clean(callsign).toUpperCase();
  if (!cs || cs.length < 3 || typeof a.lat !== "number" || typeof a.lon !== "number") {
    return null;
  }
  const now = Date.now();
  const cached = adsbLolRouteCache[cs];
  if (cached && now - cached.ts < CACHE.adsbLolMs) {
    return cached.data ? parseAdsbLolRoute(cached.data, cs, a.mode || "", config) : null;
  }
  try {
    logDebug(`adsb.lol routeset request ONCE: ${cs}`);
    const data = await httpJson("https://api.adsb.lol/api/0/routeset", {
      planes: [{ callsign: cs, lat: a.lat, lng: a.lon }]
    });
    adsbLolRouteCache[cs] = { ts: now, data: data || null };
    return data ? parseAdsbLolRoute(data, cs, a.mode || "", config) : null;
  } catch (e) {
    adsbLolRouteCache[cs] = { ts: now, data: null };
    logDebug(`adsb.lol routeset failed for ${cs}: ${errorText(e)}`);
    return null;
  }
}
function parseAdsbLolRoute(data, cs, mode, config) {
  var _a, _b;
  const list = Array.isArray(data) ? data : data ? [data] : [];
  const item = list.find((x) => clean(x == null ? void 0 : x.callsign).toUpperCase() === cs) || list[0];
  if (!item || item.plausible === false) {
    return null;
  }
  let originIata = "";
  let destIata = "";
  const airports = Array.isArray(item.airports) ? item.airports : [];
  if (airports.length >= 2) {
    originIata = clean((_a = airports[0]) == null ? void 0 : _a.iata).toUpperCase();
    destIata = clean((_b = airports[airports.length - 1]) == null ? void 0 : _b.iata).toUpperCase();
  }
  if ((!isIataCode(originIata) || !isIataCode(destIata)) && typeof item._airport_codes_iata === "string") {
    const parts = item._airport_codes_iata.split("-");
    originIata = clean(parts[0]).toUpperCase();
    destIata = clean(parts[parts.length - 1]).toUpperCase();
  }
  if (!isIataCode(originIata) || !isIataCode(destIata) || originIata === destIata) {
    return null;
  }
  if (mode === "TAKEOFF" && originIata !== config.airport.iata) {
    return null;
  }
  if (mode === "LANDING" && destIata !== config.airport.iata) {
    return null;
  }
  return { routeCallsign: cs, originIata, destIata };
}
async function applyAirportNamesFromJson(adapter, config, parsed, logWarn) {
  const originName = parsed.originIata ? await cityNameFromIata(adapter, config, parsed.originIata, logWarn) : "";
  const destName = parsed.destIata ? await cityNameFromIata(adapter, config, parsed.destIata, logWarn) : "";
  parsed.originName = originName;
  parsed.destName = destName;
  if (parsed.originIata && parsed.destIata) {
    parsed.routeText = `${parsed.originIata} \u2192 ${parsed.destIata}`;
  }
  if (originName && destName) {
    parsed.routeTextLong = `${originName} \u2192 ${destName}`;
  } else if (originName && !destName && parsed.destIata) {
    parsed.routeTextLong = `${originName} \u2192 ${parsed.destIata}`;
  } else if (!originName && destName && parsed.originIata) {
    parsed.routeTextLong = `${parsed.originIata} \u2192 ${destName}`;
  } else {
    parsed.routeTextLong = "";
  }
  return parsed;
}
async function cityNameFromIata(adapter, config, iata, logWarn) {
  const useGermanNames = config.contentLang === "de";
  const code = clean(iata).toUpperCase();
  if (!code) {
    return "";
  }
  try {
    const st = await adapter.getForeignStateAsync(config.airportJsonDp);
    const raw = (st == null ? void 0 : st.val) ? String(st.val) : "";
    if (!raw || raw === "[]") {
      return code;
    }
    const airports = JSON.parse(raw);
    if (!Array.isArray(airports)) {
      return code;
    }
    const found = airports.find((a) => clean(a.iata || a.IATA).toUpperCase() === code);
    if (!found) {
      return code;
    }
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
      return airport.replace(/international airport/gi, "").replace(/international/gi, "").replace(/airport/gi, "").replace(/\s+/g, " ").trim();
    }
    return code;
  } catch (e) {
    logWarn(`airportjson lookup error for ${code}: ${errorText(e)}`);
    return code;
  }
}
function makeUnknownAirportRoute(mode, parsed, config) {
  const A = config.airport.iata;
  if (mode === "TAKEOFF") {
    return {
      ...parsed,
      originIata: A,
      destIata: "",
      originName: "",
      destName: "",
      routeText: `${A} \u2192 ?`,
      routeTextLong: "",
      routeReliable: false,
      routeWarning: (0, import_lang.t)(config.contentLang, "routeDestUnknown"),
      routeSource: "no-route"
    };
  }
  if (mode === "LANDING") {
    return {
      ...parsed,
      originIata: "",
      destIata: A,
      originName: "",
      destName: "",
      routeText: `? \u2192 ${A}`,
      routeTextLong: "",
      routeReliable: false,
      routeWarning: (0, import_lang.t)(config.contentLang, "routeOriginUnknown"),
      routeSource: "no-route"
    };
  }
  return {
    ...parsed,
    originIata: "",
    destIata: "",
    routeText: "",
    routeTextLong: "",
    routeReliable: false,
    routeWarning: (0, import_lang.t)(config.contentLang, "routeUnknown"),
    routeSource: "no-route"
  };
}
function buildSpecialInfo(a) {
  const model = String(a.aircraftModel || a.aircraftType || a.type || "").toUpperCase();
  const callsign = String(a.callsign || "").toUpperCase();
  const tags = [];
  let score = 0;
  if (/A38/i.test(model)) {
    tags.push("Airbus A380");
    score += 10;
  }
  if (/B74/i.test(model)) {
    tags.push("Boeing 747");
    score += 8;
  }
  if (containsAny(model, ["BELUGA"])) {
    tags.push("Airbus Beluga");
    score += 10;
  }
  if (containsAny(model, ["AN-124", "ANTONOV", "AN225", "AN-225"])) {
    tags.push("Antonov");
    score += 10;
  }
  if (containsAny(callsign, ["GAF", "GOV", "BAF", "NAF", "RCH", "IAM"])) {
    tags.push("Government/military flight");
    score += 8;
  }
  return {
    isSpecial: score >= 8,
    specialText: tags.length ? tags.join(", ") : ""
  };
}
function guessAirlineIata(callsign) {
  callsign = clean(callsign).toUpperCase();
  const map = {
    DLH: "LH",
    CFG: "DE",
    CPA: "CX",
    KAL: "KE",
    GEC: "LH",
    BOX: "3S",
    EWG: "EW",
    RYR: "FR",
    EZY: "U2",
    BAW: "BA",
    KLM: "KL",
    AFR: "AF",
    SWR: "LX",
    AUA: "OS",
    SIA: "SQ",
    THY: "TK",
    UAE: "EK",
    QTR: "QR",
    CCA: "CA",
    ROT: "RO",
    SAS: "SK",
    SEH: "GQ"
  };
  return map[callsign.substring(0)] || "";
}
function guessAirlineIcao(callsign) {
  callsign = clean(callsign).toUpperCase();
  return callsign.length >= 3 ? callsign.substring(0, 3) : "";
}
function guessAirlineName(callsign) {
  callsign = clean(callsign).toUpperCase();
  if (callsign.startsWith("DLH")) {
    return "Lufthansa";
  }
  if (callsign.startsWith("CFG")) {
    return "Condor";
  }
  if (callsign.startsWith("CPA")) {
    return "Cathay Pacific";
  }
  if (callsign.startsWith("KAL")) {
    return "Korean Air Cargo";
  }
  if (callsign.startsWith("GEC")) {
    return "Lufthansa Cargo";
  }
  if (callsign.startsWith("BOX")) {
    return "AeroLogic";
  }
  if (callsign.startsWith("EWG")) {
    return "Eurowings";
  }
  if (callsign.startsWith("RYR")) {
    return "Ryanair";
  }
  if (callsign.startsWith("EZY")) {
    return "easyJet";
  }
  if (callsign.startsWith("BAW")) {
    return "British Airways";
  }
  if (callsign.startsWith("KLM")) {
    return "KLM";
  }
  if (callsign.startsWith("AFR")) {
    return "Air France";
  }
  if (callsign.startsWith("SWR")) {
    return "SWISS";
  }
  if (callsign.startsWith("AUA")) {
    return "Austrian";
  }
  if (callsign.startsWith("SIA")) {
    return "Singapore Airlines";
  }
  if (callsign.startsWith("THY")) {
    return "Turkish Airlines";
  }
  if (callsign.startsWith("UAE")) {
    return "Emirates";
  }
  if (callsign.startsWith("QTR")) {
    return "Qatar Airways";
  }
  if (callsign.startsWith("CCA")) {
    return "Air China";
  }
  if (callsign.startsWith("ROT")) {
    return "TAROM";
  }
  if (callsign.startsWith("SAS")) {
    return "SAS";
  }
  if (callsign.startsWith("SEH")) {
    return "Sky Express";
  }
  return "";
}
function isIataCode(code) {
  code = clean(code).toUpperCase();
  if (!/^[A-Z]{3}$/.test(code)) {
    return false;
  }
  const bad = [
    "THE",
    "AND",
    "FOR",
    "YOU",
    "ARE",
    "NOT",
    "YES",
    "NEW",
    "OLD",
    "AIR",
    "API",
    "APP",
    "MAP",
    "UTC",
    "ETA",
    "STD",
    "STA",
    "ATD",
    "ATA",
    "IMG",
    "PNG",
    "JPG",
    "WEB",
    "CSS",
    "DIV",
    "SVG",
    "WWW",
    "TOP",
    "VAR",
    "REL",
    "ORG",
    "USE",
    "DAY",
    "PER",
    "MMM",
    "MAY",
    "BTN",
    "HEX",
    "NET",
    "SRC",
    "PAN",
    "COL",
    "VON",
    "NACH",
    "ABF",
    "ANK",
    "LIVE"
  ];
  return !bad.includes(code);
}
function containsAny(text, arr) {
  text = String(text || "").toUpperCase();
  return arr.some((x) => text.includes(String(x).toUpperCase()));
}
function clean(v) {
  if (v === null || v === void 0) {
    return "";
  }
  if (typeof v === "string") {
    return v.trim();
  }
  if (typeof v === "number" || typeof v === "boolean") {
    return String(v).trim();
  }
  return "";
}
function errorText(e) {
  if (!e) {
    return "unknown error";
  }
  if (typeof e === "string") {
    return e;
  }
  if (e instanceof Error) {
    return e.message;
  }
  try {
    return JSON.stringify(e);
  } catch {
    return Object.prototype.toString.call(e);
  }
}
// Annotate the CommonJS export names for ESM import in node:
0 && (module.exports = {
  enrichFlightInfo
});
//# sourceMappingURL=flightInfo.js.map
