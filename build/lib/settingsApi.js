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
var settingsApi_exports = {};
__export(settingsApi_exports, {
  DEFAULT_SPEECH_TEMPLATE: () => DEFAULT_SPEECH_TEMPLATE,
  buildAirportOptions: () => buildAirportOptions,
  buildMapUrl: () => buildMapUrl,
  lookupAirport: () => lookupAirport,
  lookupHome: () => lookupHome,
  normalizeSearchText: () => normalizeSearchText
});
module.exports = __toCommonJS(settingsApi_exports);
const DEFAULT_SPEECH_TEMPLATE = "{modeSpeechText}: {airlineName} {bestCallsign} {routeDirectionText} {routeOtherAirport} in {altitudeFt} ft. {windowPositionSpeechText}.";
function normalizeSearchText(text) {
  return String(text != null ? text : "").toLowerCase().replace(/ä/g, "ae").replace(/ö/g, "oe").replace(/ü/g, "ue").replace(/ß/g, "ss").normalize("NFD").replace(/[̀-ͯ]/g, "").trim();
}
function iataOf(a) {
  return String((a == null ? void 0 : a.iata) || (a == null ? void 0 : a.IATA) || "").trim().toUpperCase();
}
function cityOf(a, lang) {
  const de = lang === "de" ? String((a == null ? void 0 : a.city_DE) || "").trim() : "";
  return de || String((a == null ? void 0 : a.city) || (a == null ? void 0 : a.municipality) || (a == null ? void 0 : a.city_DE) || "").trim();
}
function buildAirportOptions(airports, lang) {
  const out = [];
  for (const a of airports) {
    const iata = iataOf(a);
    if (!iata || a.scheduled === false) {
      continue;
    }
    const city = cityOf(a, lang);
    const name = String(a.name || "").trim();
    const label = `${iata} - ${city || name}${city && name && !name.includes(city) ? ` (${name})` : ""}`;
    out.push({ label, value: iata });
  }
  return out;
}
function lookupAirport(airports, query, lang) {
  const q = normalizeSearchText(query);
  if (!q) {
    return { error: "Please enter an airport" };
  }
  const code = q.toUpperCase();
  const names = (a) => [
    normalizeSearchText(a.city_DE),
    normalizeSearchText(a.city || a.municipality),
    normalizeSearchText(a.name)
  ];
  const withIata = airports.filter((a) => iataOf(a));
  const found = withIata.find((a) => iataOf(a) === code) || withIata.find((a) => names(a).includes(q)) || withIata.find((a) => normalizeSearchText([a.icao, a.name, a.city, a.city_DE].join(" ")).includes(q));
  if (!found) {
    return { error: "No airport found" };
  }
  const lat = Number(found.lat);
  const lon = Number(found.lon);
  if (!Number.isFinite(lat) || !Number.isFinite(lon)) {
    return { error: "Airport data incomplete" };
  }
  return {
    native: {
      airportIata: iataOf(found),
      airportName: cityOf(found, lang) || String(found.name || iataOf(found)),
      airportLat: Number(lat.toFixed(6)),
      airportLon: Number(lon.toFixed(6))
    }
  };
}
async function lookupHome(httpJson, query) {
  const q = String(query || "").trim();
  if (!q) {
    return { error: "Please enter an address" };
  }
  try {
    const result = await httpJson(
      `https://nominatim.openstreetmap.org/search?${new URLSearchParams({ q, format: "json", limit: "1" }).toString()}`
    );
    const r = Array.isArray(result) ? result[0] : null;
    const lat = Number(r == null ? void 0 : r.lat);
    const lon = Number(r == null ? void 0 : r.lon);
    if (!Number.isFinite(lat) || !Number.isFinite(lon)) {
      return { error: "Address not found" };
    }
    return { native: { homeLat: Number(lat.toFixed(6)), homeLon: Number(lon.toFixed(6)) } };
  } catch {
    return { error: "Address search failed" };
  }
}
function buildMapUrl(msg) {
  let host = "localhost";
  let protocol = "http:";
  try {
    const u = new URL(String(msg.href || ""));
    host = u.hostname.includes(":") ? `[${u.hostname}]` : u.hostname;
    protocol = u.protocol;
  } catch {
  }
  const port = Number(msg.webPort) || 8189;
  const keys = {
    lang: "lang",
    hLat: "homeLat",
    hLon: "homeLon",
    aLat: "airportLat",
    aLon: "airportLon",
    iata: "airportIata",
    bearing: "windowBearingDeg",
    fov: "windowFovDeg",
    dist: "maxHomeDistanceNm",
    radius: "radiusNm",
    ovfNm: "overflightMaxDistanceNm"
  };
  const q = new URLSearchParams();
  for (const [short, long] of Object.entries(keys)) {
    if (msg[long] !== void 0 && msg[long] !== null) {
      q.set(short, String(msg[long]));
    }
  }
  q.set("ovf", msg.overflightEnabled === true || msg.overflightEnabled === "true" ? "1" : "0");
  return `${protocol}//${host}:${port}/settingsMap.html#${q.toString()}`;
}
// Annotate the CommonJS export names for ESM import in node:
0 && (module.exports = {
  DEFAULT_SPEECH_TEMPLATE,
  buildAirportOptions,
  buildMapUrl,
  lookupAirport,
  lookupHome,
  normalizeSearchText
});
//# sourceMappingURL=settingsApi.js.map
