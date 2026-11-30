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
  buildMapUrl: () => buildMapUrl,
  lookupAirport: () => lookupAirport,
  lookupHome: () => lookupHome,
  normalizeSearchText: () => normalizeSearchText,
  suggestAddresses: () => suggestAddresses,
  suggestAirports: () => suggestAirports
});
module.exports = __toCommonJS(settingsApi_exports);
const DEFAULT_SPEECH_TEMPLATE = "{modeSpeechText}: {airlineName} {bestCallsign} {routeDirectionText} {routeOtherAirport} in {altitudeFt} ft. {windowPositionSpeechText}.";
const PICK_SEP = " :: ";
const POPULAR_AIRPORTS = [
  "FRA",
  "MUC",
  "BER",
  "DUS",
  "HAM",
  "STR",
  "CGN",
  "HAJ",
  "NUE",
  "VIE",
  "ZRH",
  "AMS",
  "CDG",
  "LHR",
  "IST"
];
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
function suggestAirports(airports, query, lang) {
  const typed = String(query || "");
  const q = normalizeSearchText(typed);
  const popular = q.length < 2;
  const ranked = [];
  for (const a of airports) {
    const iata = iataOf(a);
    if (!iata || a.scheduled === false) {
      continue;
    }
    const city = cityOf(a, lang);
    const name = String(a.name || "").trim();
    const label = `${iata} - ${city || name}${city && name && !name.includes(city) ? ` (${name})` : ""}`;
    const lc = iata.toLowerCase();
    if (popular ? !POPULAR_AIRPORTS.includes(iata) : !normalizeSearchText(`${label} ${a.name || ""}`).includes(q) && !lc.includes(q)) {
      continue;
    }
    const rank = lc === q ? 0 : lc.startsWith(q) ? 1 : normalizeSearchText(city).startsWith(q) ? 2 : 3;
    ranked.push({ rank, option: { label, value: `${typed}${PICK_SEP}${iata}` } });
  }
  const list = ranked.sort((x, y) => x.rank - y.rank || x.option.label.localeCompare(y.option.label)).slice(0, 15).map((r) => r.option);
  return list.length ? list : [{ label: "No airport found", value: "hint:airport" }];
}
function lookupAirport(airports, query, lang, pick = "") {
  const prefix = `${String(query || "")}${PICK_SEP}`;
  const q = normalizeSearchText(String(pick || "").startsWith(prefix) ? String(pick).slice(prefix.length) : query);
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
const ADDRESS_CACHE = /* @__PURE__ */ new Map();
function photonLabel(p) {
  const street = [p.street || p.name, p.housenumber].filter(Boolean).join(" ");
  const place = [p.postcode, p.city || p.town || p.village || p.county].filter(Boolean).join(" ");
  return [street, place, p.country].filter(Boolean).join(", ");
}
async function fetchAddresses(httpJson, query, lang) {
  var _a;
  const params = new URLSearchParams({ q: query, limit: "6" });
  if (["de", "en", "fr", "it"].includes(lang)) {
    params.set("lang", lang);
  }
  const body = await httpJson(`https://photon.komoot.io/api/?${params.toString()}`);
  const out = [];
  for (const f of Array.isArray(body == null ? void 0 : body.features) ? body.features : []) {
    const [lon, lat] = Array.isArray((_a = f == null ? void 0 : f.geometry) == null ? void 0 : _a.coordinates) ? f.geometry.coordinates : [];
    const label = photonLabel((f == null ? void 0 : f.properties) || {});
    if (label && Number.isFinite(Number(lat)) && Number.isFinite(Number(lon)) && !out.some((o) => o.label === label)) {
      out.push({ label, lat: Number(lat), lon: Number(lon) });
    }
  }
  return out;
}
async function suggestAddresses(httpJson, query, lang) {
  const q = String(query || "");
  const hint = [{ label: "Start typing an address", value: "hint:address" }];
  if (q.trim().length < 3) {
    return hint;
  }
  try {
    const out = [];
    for (const hit of await fetchAddresses(httpJson, q.trim(), lang)) {
      const value = `${q}${PICK_SEP}${hit.label}`;
      out.push({ label: hit.label, value });
      ADDRESS_CACHE.set(value, hit);
    }
    while (ADDRESS_CACHE.size > 200) {
      ADDRESS_CACHE.delete(ADDRESS_CACHE.keys().next().value);
    }
    return out.length ? out : [{ label: "Address not found", value: "hint:address" }];
  } catch {
    return hint;
  }
}
async function lookupHome(httpJson, query, lang = "en", pick = "") {
  const q = String(query || "").trim();
  if (!q) {
    return { error: "Please enter an address" };
  }
  const done = (hit) => ({
    native: { homeLat: Number(hit.lat.toFixed(6)), homeLon: Number(hit.lon.toFixed(6)), homeSearch: hit.label }
  });
  const picked = String(pick || "").startsWith(`${String(query || "")}${PICK_SEP}`) ? ADDRESS_CACHE.get(pick) : void 0;
  if (picked) {
    return done(picked);
  }
  try {
    const first = (await fetchAddresses(httpJson, q, lang).catch(() => []))[0];
    if (first) {
      return done(first);
    }
    const result = await httpJson(
      `https://nominatim.openstreetmap.org/search?${new URLSearchParams({ q, format: "json", limit: "1" }).toString()}`
    );
    const r = Array.isArray(result) ? result[0] : null;
    const lat = Number(r == null ? void 0 : r.lat);
    const lon = Number(r == null ? void 0 : r.lon);
    if (!Number.isFinite(lat) || !Number.isFinite(lon)) {
      return { error: "Address not found" };
    }
    return done({ label: String(r.display_name || q), lat, lon });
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
  buildMapUrl,
  lookupAirport,
  lookupHome,
  normalizeSearchText,
  suggestAddresses,
  suggestAirports
});
//# sourceMappingURL=settingsApi.js.map
