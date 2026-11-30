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
var adsb_exports = {};
__export(adsb_exports, {
  fetchAdsb: () => fetchAdsb,
  parseAircraft: () => parseAircraft,
  resetAdsbSourceHealth: () => resetAdsbSourceHealth
});
module.exports = __toCommonJS(adsb_exports);
const RATE_LIMIT_PAUSE_MS = 5 * 60 * 1e3;
const ERROR_PAUSE_BASE_MS = 30 * 1e3;
const MAX_PAUSE_MS = 30 * 60 * 1e3;
const SOFT_ERROR_LOG_INTERVAL_MS = 5 * 60 * 1e3;
const MIN_SPACING_MS = { "airplanes.live": 1100, "adsb.fi": 1100 };
const SOURCE_HEALTH = {};
function health(name) {
  if (!SOURCE_HEALTH[name]) {
    SOURCE_HEALTH[name] = { failures: 0, pausedUntil: 0, lastSoftLog: 0, lastRequest: 0 };
  }
  return SOURCE_HEALTH[name];
}
function resetAdsbSourceHealth() {
  for (const k of Object.keys(SOURCE_HEALTH)) {
    delete SOURCE_HEALTH[k];
  }
}
function selectSources(sources, now) {
  const available = sources.filter((s) => health(s.name).pausedUntil <= now);
  if (available.length > 0) {
    return available;
  }
  const earliest = [...sources].sort((a, b) => health(a.name).pausedUntil - health(b.name).pausedUntil)[0];
  return earliest ? [earliest] : [];
}
function markFailure(name, errText, now) {
  const h = health(name);
  h.failures++;
  const base = errText.includes("HTTP 429") ? RATE_LIMIT_PAUSE_MS : ERROR_PAUSE_BASE_MS;
  const pause = Math.min(MAX_PAUSE_MS, base * 2 ** Math.min(h.failures - 1, 10));
  h.pausedUntil = now + pause;
  return pause;
}
function markSuccess(name) {
  const h = health(name);
  h.failures = 0;
  h.pausedUntil = 0;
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
function toNumber(v) {
  if (v === null || v === void 0 || v === "") {
    return null;
  }
  const n = Number(v);
  return Number.isFinite(n) ? n : null;
}
function parseAltitude(v) {
  if (v === null || v === void 0) {
    return 0;
  }
  if (typeof v === "string") {
    if (v.toLowerCase() === "ground") {
      return 0;
    }
    const n2 = Number(v);
    return Number.isFinite(n2) ? n2 : 0;
  }
  const n = Number(v);
  return Number.isFinite(n) ? n : 0;
}
async function fetchAdsb(config, httpJsonRaw, delayFn, logDebug, nowFn = Date.now) {
  const urls = buildAdsbUrls(config);
  const aircraftByKey = {};
  for (const primaryUrl of urls) {
    const [fiSource, airplanesSource] = buildFallbackSources(primaryUrl);
    const configured = fiSource && airplanesSource ? [fiSource, { name: "adsb.lol", url: primaryUrl }, airplanesSource] : [{ name: "adsb.lol", url: primaryUrl }];
    let body = null;
    let usedSource = "";
    for (const source of selectSources(configured, nowFn())) {
      const h = health(source.name);
      const spacing = MIN_SPACING_MS[source.name] || 0;
      const maxAttempts = source.name === "adsb.lol" ? 1 : 2;
      if (source !== configured[0]) {
        logDebug == null ? void 0 : logDebug(`ADSB ${configured[0].name} paused or failed \u2013 using ${source.name}`);
      }
      for (let attempt = 1; attempt <= maxAttempts; attempt++) {
        const waitMs = spacing - (nowFn() - h.lastRequest);
        if (waitMs > 0) {
          await delayFn(waitMs);
        }
        h.lastRequest = nowFn();
        try {
          body = await httpJsonRaw(source.url);
          usedSource = source.name;
          markSuccess(source.name);
          break;
        } catch (e) {
          const errText = errorText(e);
          const now = nowFn();
          const isRateLimit = errText.includes("HTTP 429");
          const isSoft = isRateLimit || errText.includes("HTTP 502") || errText.includes("HTTP 503") || errText.toLowerCase().includes("timeout") || errText.includes("Received HTML instead of JSON");
          const pauseMs = markFailure(source.name, errText, now);
          if (!isSoft || now - h.lastSoftLog > SOFT_ERROR_LOG_INTERVAL_MS) {
            logDebug == null ? void 0 : logDebug(
              `ADSB ${source.name} error: ${errText} \u2013 paused for ${Math.round(pauseMs / 1e3)} s`
            );
            if (isSoft) {
              h.lastSoftLog = now;
            }
          }
          if (isRateLimit) {
            break;
          }
          if (attempt < maxAttempts) {
            await delayFn(1500);
          }
        }
      }
      if (body) {
        break;
      }
    }
    if (!body) {
      continue;
    }
    logDebug == null ? void 0 : logDebug(`ADSB data received via ${usedSource}`);
    const arr = Array.isArray(body == null ? void 0 : body.aircraft) ? body.aircraft : Array.isArray(body == null ? void 0 : body.ac) ? body.ac : [];
    for (const item of arr) {
      const key = clean(
        item.hex || item.icao || item.flight || item.call || item.callsign || `${item.lat}_${item.lon}_${item.alt_baro || item.alt_geom || ""}`
      ).toLowerCase();
      if (!key) {
        continue;
      }
      aircraftByKey[key] = item;
    }
  }
  return {
    aircraft: Object.values(aircraftByKey)
  };
}
function buildAdsbUrls(config) {
  var _a, _b, _c, _d, _e, _f;
  const anyConfig = config;
  const customUrl = clean(anyConfig.adsbCustomUrl || anyConfig.customAdsbUrl || "");
  if (customUrl) {
    return [replaceAdsbUrlTokens(customUrl, config)];
  }
  const airportLat = Number((_c = (_b = (_a = anyConfig.airport) == null ? void 0 : _a.lat) != null ? _b : anyConfig.airportLat) != null ? _c : config.homeLat);
  const airportLon = Number((_f = (_e = (_d = anyConfig.airport) == null ? void 0 : _d.lon) != null ? _e : anyConfig.airportLon) != null ? _f : config.homeLon);
  const airportRadiusNm = Math.max(Number(anyConfig.radiusNm || 0), 1);
  const urls = [`https://api.adsb.lol/v2/lat/${airportLat}/lon/${airportLon}/dist/${airportRadiusNm}`];
  if (anyConfig.overflightEnabled || anyConfig.overflightOnly) {
    const homeRadiusNm = Math.max(Number(anyConfig.overflightMaxDistanceNm || 0), 1);
    const homeUrl = `https://api.adsb.lol/v2/lat/${config.homeLat}/lon/${config.homeLon}/dist/${homeRadiusNm}`;
    if (!urls.includes(homeUrl)) {
      urls.push(homeUrl);
    }
  }
  return urls;
}
function buildFallbackSources(url) {
  const m = String(url || "").match(/\/lat\/([^/]+)\/lon\/([^/]+)\/dist\/([^/?#]+)/);
  if (!m) {
    return [];
  }
  const [, lat, lon, dist] = m;
  if (!lat || !lon || !dist) {
    return [];
  }
  const distNm = Math.min(Math.max(Number(dist) || 1, 1), 250);
  return [
    { name: "adsb.fi", url: `https://opendata.adsb.fi/api/v3/lat/${lat}/lon/${lon}/dist/${dist}` },
    { name: "airplanes.live", url: `https://api.airplanes.live/v2/point/${lat}/${lon}/${distNm}` }
  ];
}
function replaceAdsbUrlTokens(url, config) {
  var _a, _b, _c, _d, _e, _f;
  const anyConfig = config;
  const airportLat = String((_c = (_b = (_a = anyConfig.airport) == null ? void 0 : _a.lat) != null ? _b : anyConfig.airportLat) != null ? _c : config.homeLat);
  const airportLon = String((_f = (_e = (_d = anyConfig.airport) == null ? void 0 : _d.lon) != null ? _e : anyConfig.airportLon) != null ? _f : config.homeLon);
  const airportRadiusNm = String(anyConfig.radiusNm || 15);
  const overflightRadiusNm = String(anyConfig.overflightMaxDistanceNm || airportRadiusNm);
  return String(url || "").replace(/\{homeLat\}/g, String(config.homeLat)).replace(/\{homeLon\}/g, String(config.homeLon)).replace(/\{airportLat\}/g, airportLat).replace(/\{airportLon\}/g, airportLon).replace(/\{radiusNm\}/g, airportRadiusNm).replace(/\{airportRadiusNm\}/g, airportRadiusNm).replace(/\{overflightRadiusNm\}/g, overflightRadiusNm);
}
function parseAircraft(body) {
  if (!body) {
    return [];
  }
  const arr = Array.isArray(body.aircraft) ? body.aircraft : Array.isArray(body.ac) ? body.ac : [];
  return arr.map(
    (a) => {
      var _a, _b, _c, _d, _e, _f;
      return {
        hex: clean(a.hex || ""),
        callsign: clean(a.flight || a.call || a.callsign || ""),
        type: clean(a.t || a.type || ""),
        registration: clean(a.r || a.reg || ""),
        squawk: clean(a.squawk || a.squawk_code || a.squawkCode || ""),
        emergency: clean(a.emergency || ""),
        lat: (_a = toNumber(a.lat)) != null ? _a : 0,
        lon: (_b = toNumber(a.lon)) != null ? _b : 0,
        altFt: parseAltitude(a.alt_baro || a.alt_geom || a.altitude),
        speedKt: (_c = toNumber(a.gs || a.spd || a.speed)) != null ? _c : 0,
        trackDeg: (_d = toNumber(a.track || a.trak || a.heading)) != null ? _d : 0,
        verticalRate: (_e = toNumber(a.baro_rate || a.geom_rate || a.vsi)) != null ? _e : 0,
        seenSec: (_f = toNumber(a.seen || a.seen_pos || 0)) != null ? _f : 999
      };
    }
  ).filter(
    (a) => Number.isFinite(a.lat) && Number.isFinite(a.lon) && a.lat !== 0 && a.lon !== 0 && Number.isFinite(a.seenSec) && a.seenSec <= 90
  );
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
  fetchAdsb,
  parseAircraft,
  resetAdsbSourceHealth
});
//# sourceMappingURL=adsb.js.map
