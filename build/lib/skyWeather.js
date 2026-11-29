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
var skyWeather_exports = {};
__export(skyWeather_exports, {
  getSkyWeather: () => getSkyWeather,
  parseSkyWeather: () => parseSkyWeather
});
module.exports = __toCommonJS(skyWeather_exports);
var https = __toESM(require("node:https"));
const CACHE_MS = 10 * 60 * 1e3;
const ERROR_RETRY_MS = 2 * 60 * 1e3;
let cache = null;
function num(v, fallback = 0) {
  const n = Number(v);
  return Number.isFinite(n) ? n : fallback;
}
function parseSkyWeather(json) {
  const c = json == null ? void 0 : json.current;
  if (!c || typeof c !== "object") {
    return null;
  }
  return {
    cloud: Math.max(0, Math.min(100, num(c.cloud_cover))),
    cloudLow: Math.max(0, Math.min(100, num(c.cloud_cover_low))),
    cloudMid: Math.max(0, Math.min(100, num(c.cloud_cover_mid))),
    cloudHigh: Math.max(0, Math.min(100, num(c.cloud_cover_high))),
    code: num(c.weather_code),
    precip: Math.max(0, num(c.precipitation)),
    visibility: num(c.visibility, 24e3)
  };
}
function download(url) {
  return new Promise((resolve, reject) => {
    const req = https.get(
      url,
      { timeout: 8e3, headers: { "User-Agent": "JetFrame", Accept: "application/json" } },
      (res) => {
        if (res.statusCode && res.statusCode >= 400) {
          res.resume();
          reject(new Error(`HTTP ${res.statusCode}`));
          return;
        }
        let body = "";
        res.setEncoding("utf8");
        res.on("data", (d) => {
          body += d;
          if (body.length > 2e5) {
            req.destroy(new Error("weather response too large"));
          }
        });
        res.on("end", () => {
          try {
            resolve(JSON.parse(body));
          } catch (e) {
            reject(e instanceof Error ? e : new Error(String(e)));
          }
        });
      }
    );
    req.on("timeout", () => req.destroy(new Error("weather request timed out")));
    req.on("error", reject);
  });
}
async function getSkyWeather(lat, lon) {
  const key = `${lat.toFixed(2)},${lon.toFixed(2)}`;
  const now = Date.now();
  if (cache && cache.key === key && now - cache.at < (cache.value ? CACHE_MS : ERROR_RETRY_MS)) {
    return cache.value;
  }
  let value = null;
  try {
    const url = `https://api.open-meteo.com/v1/forecast?latitude=${lat.toFixed(3)}&longitude=${lon.toFixed(3)}&current=cloud_cover,cloud_cover_low,cloud_cover_mid,cloud_cover_high,weather_code,precipitation,visibility`;
    value = parseSkyWeather(await download(url));
  } catch {
    value = cache && cache.key === key ? cache.value : null;
  }
  cache = { key, at: now, value };
  return value;
}
// Annotate the CommonJS export names for ESM import in node:
0 && (module.exports = {
  getSkyWeather,
  parseSkyWeather
});
//# sourceMappingURL=skyWeather.js.map
