"use strict";
var __create = Object.create;
var __defProp = Object.defineProperty;
var __getOwnPropDesc = Object.getOwnPropertyDescriptor;
var __getOwnPropNames = Object.getOwnPropertyNames;
var __getProtoOf = Object.getPrototypeOf;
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
var __toESM = (mod, isNodeMode, target) => (target = mod != null ? __create(__getProtoOf(mod)) : {}, __copyProps(
  // If the importer is in node compatibility mode or this is not an ESM
  // file that has been converted to a CommonJS file using a Babel-
  // compatible transform (i.e. "__esModule" has not been set), then set
  // "default" to the CommonJS "module.exports" for node compatibility.
  isNodeMode || !mod || !mod.__esModule ? __defProp(target, "default", { value: mod, enumerable: true }) : target,
  mod
));
var __toCommonJS = (mod) => __copyProps(__defProp({}, "__esModule", { value: true }), mod);
var airports_exports = {};
__export(airports_exports, {
  parseAirportCsv: () => parseAirportCsv,
  updateAirportJson: () => updateAirportJson
});
module.exports = __toCommonJS(airports_exports);
var https = __toESM(require("node:https"));
var import_airportNamesDe = require("./airportNamesDe");
var import_stateCache = require("./stateCache");
const AIRPORTS_URL = "https://davidmegginson.github.io/ourairports-data/airports.csv";
const RUNWAYS_URL = "https://davidmegginson.github.io/ourairports-data/runways.csv";
const AIRPORT_DB_MAX_AGE_MS = 30 * 24 * 60 * 60 * 1e3;
function countryFlagEmoji(countryCode) {
  if (!countryCode || countryCode.length !== 2) {
    return "";
  }
  return countryCode.toUpperCase().replace(/./g, (char) => String.fromCodePoint(127397 + char.charCodeAt(0)));
}
async function updateAirportJson(adapter, logDebug, logWarn) {
  const dataId = `${adapter.namespace}.airportjson`;
  try {
    if (await (0, import_stateCache.isStateFresh)(adapter, dataId, `${adapter.namespace}.airportjsonLastUpdate`, AIRPORT_DB_MAX_AGE_MS)) {
      logDebug == null ? void 0 : logDebug("Airport database is up to date, no download needed", 1);
      return;
    }
    logDebug == null ? void 0 : logDebug("Loading airport database...", 1);
    const csv = await downloadCsv(AIRPORTS_URL, 0, "iata_code");
    const runwayCsv = await downloadCsv(RUNWAYS_URL, 0, "airport_ident");
    const runwaysByIdent = parseRunwayCsv(runwayCsv);
    let airports = parseAirportCsv(csv).map((a) => ({
      ...a,
      runways: runwaysByIdent[a.ident] || []
    }));
    logDebug == null ? void 0 : logDebug(`Airport DB parsed: ${airports.length} airports`, 1);
    logDebug == null ? void 0 : logDebug(`Runways parsed: ${Object.keys(runwaysByIdent).length} airports with runways`, 1);
    try {
      const deNames = await getGermanIataNamesCached(adapter, logDebug);
      airports = airports.map((a) => ({
        ...a,
        city_DE: deNames[a.iata] || ""
      }));
      logDebug == null ? void 0 : logDebug(`Airport DB DE names added: ${Object.keys(deNames).length}`, 1);
    } catch (e) {
      logWarn == null ? void 0 : logWarn(`Airport DB DE names error: ${(e == null ? void 0 : e.message) || e}`);
    }
    await adapter.setForeignStateAsync(`${adapter.namespace}.airportjson`, JSON.stringify(airports), true);
    await adapter.setForeignStateAsync(
      `${adapter.namespace}.airportjsonLastUpdate`,
      (/* @__PURE__ */ new Date()).toISOString(),
      true
    );
    logDebug == null ? void 0 : logDebug("Airport database updated", 1);
  } catch (e) {
    if (await (0, import_stateCache.hasStateData)(adapter, dataId)) {
      logDebug == null ? void 0 : logDebug(`Airport DB refresh failed, keeping existing data: ${(e == null ? void 0 : e.message) || e}`, 1);
    } else {
      logWarn == null ? void 0 : logWarn(`Airport DB error: ${(e == null ? void 0 : e.message) || e}`);
    }
  }
}
async function getGermanIataNamesCached(adapter, logDebug) {
  try {
    const st = await adapter.getForeignStateAsync(`${adapter.namespace}.airportjson`);
    const raw = (st == null ? void 0 : st.val) ? String(st.val) : "";
    if (raw && raw !== "[]") {
      const airports = JSON.parse(raw);
      if (Array.isArray(airports)) {
        const cached = {};
        for (const a of airports) {
          const iata = String(a.iata || a.IATA || "").trim().toUpperCase();
          const cityDe = String(a.city_DE || "").trim();
          if (iata && cityDe) {
            cached[iata] = cityDe;
          }
        }
        if (Object.keys(cached).length > 100) {
          logDebug == null ? void 0 : logDebug(`Airport DB DE names loaded from cache: ${Object.keys(cached).length}`, 1);
          return cached;
        }
      }
    }
  } catch {
  }
  return (0, import_airportNamesDe.loadGermanIataNames)(logDebug);
}
function parseAirportCsv(csv) {
  const lines = csv.split("\n").map((l) => l.trim()).filter(Boolean);
  if (lines.length < 2) {
    return [];
  }
  const headers = parseCsvLine(lines[0]);
  const idx = (name) => headers.indexOf(name);
  const result = [];
  for (let i = 1; i < lines.length; i++) {
    try {
      const row = parseCsvLine(lines[i]);
      const iata = String(row[idx("iata_code")] || "").trim().toUpperCase();
      if (!iata || iata.length !== 3) {
        continue;
      }
      const type = String(row[idx("type")] || "");
      if (type === "closed") {
        continue;
      }
      const lat = Number(row[idx("latitude_deg")]);
      const lon = Number(row[idx("longitude_deg")]);
      if (!Number.isFinite(lat) || !Number.isFinite(lon)) {
        continue;
      }
      const country = String(row[idx("iso_country")] || "").trim().toUpperCase();
      const ident = String(row[idx("ident")] || "").trim().toUpperCase();
      result.push({
        iata,
        ident,
        icao: String(row[idx("icao_code")] || row[idx("gps_code")] || ident || "").trim().toUpperCase(),
        name: String(row[idx("name")] || "").trim(),
        city: String(row[idx("municipality")] || "").trim(),
        country,
        flag: country,
        flagEmoji: countryFlagEmoji(country),
        lat,
        lon,
        type,
        scheduled: String(row[idx("scheduled_service")] || "").trim().toLowerCase() === "yes"
      });
    } catch {
    }
  }
  result.sort((a, b) => {
    return a.iata.localeCompare(b.iata);
  });
  return result;
}
function parseRunwayCsv(csv) {
  const lines = csv.split("\n").map((l) => l.trim()).filter(Boolean);
  if (lines.length < 2) {
    return {};
  }
  const headers = parseCsvLine(lines[0]);
  const idx = (name) => headers.indexOf(name);
  const result = {};
  for (let i = 1; i < lines.length; i++) {
    try {
      const row = parseCsvLine(lines[i]);
      const airportIdent = String(row[idx("airport_ident")] || "").trim().toUpperCase();
      if (!airportIdent) {
        continue;
      }
      if (String(row[idx("closed")] || "").trim() === "1") {
        continue;
      }
      const leIdent = String(row[idx("le_ident")] || "").trim().toUpperCase();
      const heIdent = String(row[idx("he_ident")] || "").trim().toUpperCase();
      const leHeadingDegRaw = Number(row[idx("le_heading_degT")]);
      const heHeadingDegRaw = Number(row[idx("he_heading_degT")]);
      if (!leIdent && !heIdent) {
        continue;
      }
      const runway = {
        airportIdent,
        lengthFt: Number(row[idx("length_ft")]) || 0,
        widthFt: Number(row[idx("width_ft")]) || 0,
        surface: String(row[idx("surface")] || "").trim(),
        lighted: String(row[idx("lighted")] || "").trim() === "1",
        leIdent,
        leHeadingDeg: Number.isFinite(leHeadingDegRaw) ? Math.round(leHeadingDegRaw) : null,
        heIdent,
        heHeadingDeg: Number.isFinite(heHeadingDegRaw) ? Math.round(heHeadingDegRaw) : null
      };
      if (!result[airportIdent]) {
        result[airportIdent] = [];
      }
      result[airportIdent].push(runway);
    } catch {
    }
  }
  for (const ident of Object.keys(result)) {
    result[ident].sort((a, b) => Number(b.lengthFt || 0) - Number(a.lengthFt || 0));
  }
  return result;
}
function parseCsvLine(line) {
  const result = [];
  let current = "";
  let inQuotes = false;
  for (let i = 0; i < line.length; i++) {
    const c = line[i];
    if (c === '"') {
      if (inQuotes && line[i + 1] === '"') {
        current += '"';
        i++;
      } else {
        inQuotes = !inQuotes;
      }
      continue;
    }
    if (c === "," && !inQuotes) {
      result.push(current);
      current = "";
      continue;
    }
    current += c;
  }
  result.push(current);
  return result;
}
function downloadCsv(url, redirects = 0, expectedHeader = "iata_code") {
  return new Promise((resolve, reject) => {
    const req = https.get(
      url,
      {
        timeout: 2e4,
        headers: {
          "User-Agent": "Mozilla/5.0 JetFrame",
          Accept: "text/csv,text/plain,*/*"
        }
      },
      (res) => {
        if (res.statusCode && res.statusCode >= 300 && res.statusCode < 400 && res.headers.location) {
          if (redirects >= 5) {
            reject(new Error("Too many redirects during airport CSV download"));
            return;
          }
          const nextUrl = res.headers.location.startsWith("http") ? res.headers.location : new URL(res.headers.location, url).toString();
          resolve(downloadCsv(nextUrl, redirects + 1, expectedHeader));
          return;
        }
        if (res.statusCode && res.statusCode >= 400) {
          reject(new Error(`HTTP ${res.statusCode} during airport CSV download`));
          return;
        }
        let body = "";
        res.setEncoding("utf8");
        res.on("data", (chunk) => {
          body += chunk;
        });
        res.on("end", () => {
          const text = String(body || "").trim();
          if (!text) {
            return reject(new Error("Airport CSV is empty"));
          }
          if (text.startsWith("<")) {
            return reject(new Error("Airport CSV download returned HTML instead of CSV"));
          }
          if (expectedHeader && !text.includes(expectedHeader)) {
            return reject(new Error(`CSV looks invalid: header ${expectedHeader} is missing`));
          }
          resolve(text);
        });
      }
    );
    req.on("timeout", () => {
      req.destroy(new Error("Airport CSV download timeout"));
    });
    req.on("error", reject);
  });
}
// Annotate the CommonJS export names for ESM import in node:
0 && (module.exports = {
  parseAirportCsv,
  updateAirportJson
});
//# sourceMappingURL=airports.js.map
