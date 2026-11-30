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
  applyPendingAirport: () => applyPendingAirport,
  applyPendingHome: () => applyPendingHome,
  buildMapUrl: () => buildMapUrl,
  buildSearchUrl: () => buildSearchUrl,
  lookupAirport: () => lookupAirport,
  normalizeSearchText: () => normalizeSearchText,
  searchAddresses: () => searchAddresses,
  searchAirports: () => searchAirports,
  setPendingAirport: () => setPendingAirport,
  setPendingHome: () => setPendingHome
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
function searchAirports(airports, query, lang) {
  const q = normalizeSearchText(query);
  if (q.length < 2) {
    return [];
  }
  const size = (a) => ["large_airport", "medium_airport"].indexOf(String(a.type || "")) + 1 || 3;
  const ranked = [];
  for (const a of airports) {
    const iata = iataOf(a);
    if (!iata || a.scheduled === false) {
      continue;
    }
    const city = cityOf(a, lang);
    const name = String(a.name || "").trim();
    const label = `${iata} - ${city || name}${city && name && !name.includes(city) ? ` (${name})` : ""}`;
    const code = iata.toLowerCase();
    const cities = [normalizeSearchText(city), normalizeSearchText(a.city), normalizeSearchText(a.city_DE)];
    const group = code === q ? 0 : code.startsWith(q) ? 1 : [...cities, normalizeSearchText(name)].some((c) => c.startsWith(q)) ? 2 : normalizeSearchText(`${label} ${name} ${a.city || ""} ${a.city_DE || ""}`).includes(q) ? 3 : -1;
    if (group >= 0) {
      ranked.push({ group, size: size(a), hit: { label, iata } });
    }
  }
  return ranked.sort((x, y) => x.group - y.group || x.size - y.size || x.hit.iata.localeCompare(y.hit.iata)).slice(0, 10).map((r) => r.hit);
}
let pendingAirport = "";
function setPendingAirport(iata) {
  const code = typeof iata === "string" ? iata.trim().toUpperCase() : "";
  if (!/^[A-Z0-9]{3}$/.test(code)) {
    return false;
  }
  pendingAirport = code;
  return true;
}
function applyPendingAirport(airports, lang) {
  return pendingAirport ? lookupAirport(airports, pendingAirport, lang) : { error: "Pick an airport first" };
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
function photonLabel(p) {
  const street = [p.street || p.name, p.housenumber].filter(Boolean).join(" ");
  const place = [p.postcode, p.city || p.town || p.village || p.county].filter(Boolean).join(" ");
  return [street, place, p.country].filter(Boolean).join(", ");
}
async function fetchAddresses(httpJson, query, lang, bias) {
  var _a;
  const params = new URLSearchParams({ q: query, limit: "6" });
  if (bias) {
    params.set("lat", String(bias.lat));
    params.set("lon", String(bias.lon));
  }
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
let pendingHome;
function setPendingHome(lat, lon, label) {
  const text = typeof label === "string" ? label : "";
  const la = Number(lat);
  const lo = Number(lon);
  if (!Number.isFinite(la) || !Number.isFinite(lo) || Math.abs(la) > 90 || Math.abs(lo) > 180) {
    return false;
  }
  pendingHome = { lat: la, lon: lo, label: text.slice(0, 200) };
  return true;
}
function applyPendingHome() {
  if (!pendingHome) {
    return { error: "Pick an address first" };
  }
  return {
    native: {
      homeLat: Number(pendingHome.lat.toFixed(6)),
      homeLon: Number(pendingHome.lon.toFixed(6)),
      homeSearch: pendingHome.label
    }
  };
}
async function searchAddresses(httpJson, query, lang, lat, lon) {
  const q = String(query || "").trim().slice(0, 120).replace(/(\S)str\.?(?=\s|$)/gi, "$1stra\xDFe").replace(/(^|\s)str\.?(?=\s|$)/gi, "$1stra\xDFe");
  const bias = lat !== void 0 && lat !== null && lat !== "" && lon !== void 0 && lon !== null && lon !== "" && Number.isFinite(Number(lat)) && Number.isFinite(Number(lon)) ? { lat: Number(lat), lon: Number(lon) } : void 0;
  return q.length < 3 ? [] : fetchAddresses(httpJson, q, lang, bias);
}
function buildSearchUrl(msg) {
  const base = buildMapUrl(msg).replace("/settingsMap.html#", "/settingsSearch.html#");
  const q = new URLSearchParams({ lang: String(msg.lang || "en") });
  if (msg.mode === "airport") {
    q.set("mode", "airport");
  }
  if (Number.isFinite(Number(msg.homeLat)) && Number.isFinite(Number(msg.homeLon)) && msg.homeLat !== null && msg.homeLon !== null) {
    q.set("hLat", String(msg.homeLat));
    q.set("hLon", String(msg.homeLon));
  }
  return `${base.replace(/#.*$/, "")}#${q.toString()}`;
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
  applyPendingAirport,
  applyPendingHome,
  buildMapUrl,
  buildSearchUrl,
  lookupAirport,
  normalizeSearchText,
  searchAddresses,
  searchAirports,
  setPendingAirport,
  setPendingHome
});
//# sourceMappingURL=settingsApi.js.map
