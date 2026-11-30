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
var webServer_exports = {};
__export(webServer_exports, {
  startWebServer: () => startWebServer
});
module.exports = __toCommonJS(webServer_exports);
var import_aircraftFamily = require("./aircraftFamily");
var import_skyWeather = require("./skyWeather");
var fs = __toESM(require("node:fs"));
var http = __toESM(require("node:http"));
var path = __toESM(require("node:path"));
var zlib = __toESM(require("node:zlib"));
var import_webI18n = require("./webI18n");
const GZIP_CACHE = /* @__PURE__ */ new Map();
const STATIC_FILES = {
  "/": { file: "index.html", contentType: "text/html; charset=utf-8" },
  "/index.html": { file: "index.html", contentType: "text/html; charset=utf-8" },
  "/frame.html": { file: "frame.html", contentType: "text/html; charset=utf-8" },
  "/heatmap.html": { file: "heatmap.html", contentType: "text/html; charset=utf-8" },
  "/stats.html": { file: "stats.html", contentType: "text/html; charset=utf-8" },
  "/gallery.html": { file: "gallery.html", contentType: "text/html; charset=utf-8" },
  "/settingsSearch.html": { file: "settingsSearch.html", contentType: "text/html; charset=utf-8" },
  "/settingsMap.html": { file: "settingsMap.html", contentType: "text/html; charset=utf-8" },
  "/leaflet/leaflet.js": { file: "leaflet/leaflet.js", contentType: "text/javascript; charset=utf-8" },
  "/leaflet/leaflet.css": { file: "leaflet/leaflet.css", contentType: "text/css; charset=utf-8" },
  "/leaflet/images/marker-icon.png": { file: "leaflet/images/marker-icon.png", contentType: "image/png" },
  "/leaflet/images/marker-icon-2x.png": { file: "leaflet/images/marker-icon-2x.png", contentType: "image/png" },
  "/leaflet/images/marker-shadow.png": { file: "leaflet/images/marker-shadow.png", contentType: "image/png" },
  "/jetframe.css": { file: "jetframe.css", contentType: "text/css; charset=utf-8" },
  "/jetframeRender.css": { file: "jetframeRender.css", contentType: "text/css; charset=utf-8" },
  "/jetframeSky.js": { file: "jetframeSky.js", contentType: "text/javascript; charset=utf-8" },
  "/jetframe.png": { file: "jetframe.png", contentType: "image/png" },
  "/fonts/inter.woff2": { file: "fonts/inter.woff2", contentType: "font/woff2" },
  "/fonts/sourceSans.woff2": { file: "fonts/sourceSans.woff2", contentType: "font/woff2" },
  "/fonts/nunito.woff2": { file: "fonts/nunito.woff2", contentType: "font/woff2" },
  "/fonts/montserrat.woff2": { file: "fonts/montserrat.woff2", contentType: "font/woff2" },
  "/fonts/sourceSerif.woff2": { file: "fonts/sourceSerif.woff2", contentType: "font/woff2" },
  "/fonts/robotoCondensed.woff2": { file: "fonts/robotoCondensed.woff2", contentType: "font/woff2" },
  "/fonts/dancingScript.woff2": { file: "fonts/dancingScript.woff2", contentType: "font/woff2" },
  "/fonts/jost.woff2": { file: "fonts/jost.woff2", contentType: "font/woff2" },
  "/fonts/outfit.woff2": { file: "fonts/outfit.woff2", contentType: "font/woff2" },
  "/fonts/raleway.woff2": { file: "fonts/raleway.woff2", contentType: "font/woff2" },
  "/fonts/saira.woff2": { file: "fonts/saira.woff2", contentType: "font/woff2" },
  "/fonts/sairaItalic.woff2": { file: "fonts/sairaItalic.woff2", contentType: "font/woff2" },
  "/fonts/marcellus.woff2": { file: "fonts/marcellus.woff2", contentType: "font/woff2" },
  "/fonts/kaushanScript.woff2": { file: "fonts/kaushanScript.woff2", contentType: "font/woff2" },
  "/manifest.webmanifest": { file: "manifest.webmanifest", contentType: "application/manifest+json" }
};
const WRITABLE_STATE_SUFFIXES = [".enabled", ".speechEnabled"];
function sendText(res, status, body, contentType = "text/plain; charset=utf-8") {
  res.writeHead(status, { "Content-Type": contentType, "Cache-Control": "no-store" });
  res.end(body);
}
function startWebServer(adapter, config) {
  const staticDir = path.resolve(__dirname, "../../admin");
  const server = http.createServer((req, res) => {
    void handleRequest(adapter, config, staticDir, req, res).catch((e) => {
      adapter.log.warn(`[JetFrame] Web server request error: ${e instanceof Error ? e.message : String(e)}`);
      try {
        sendText(res, 500, "Internal error");
      } catch {
      }
    });
  });
  server.on("error", (e) => {
    adapter.log.error(
      `[JetFrame] Web server could not be started on port ${config.webPort}: ${e instanceof Error ? e.message : String(e)}`
    );
  });
  server.listen(config.webPort, () => {
    adapter.log.info(`[JetFrame] Web server listening on port ${config.webPort}`);
  });
  return server;
}
const AIRCRAFT_IMAGE_RE = /^\/aircraft\/([A-Z0-9]{2,4})\.png$/;
const TAIL_MASK_RE = /^\/aircraft\/tail\/([A-Z0-9]{2,4})\.(png|json)$/;
const TAIL_FILE_RE = /^\/aircraft\/tails\/([A-Za-z0-9-]{1,60}\.(?:svg|png)|index\.json|registrations\.json|liveries\.json)$/;
const LIGHT_CFG_RE = /^\/aircraft\/lights\/(phase-presets|manufacturer-profiles)\.json$/;
const PAINT_RE = /^\/aircraft\/paint\/([A-Z0-9]{2,4})(_fuselage\.png|_engine\.png|_stab\.png|\.json)$/;
const BLANK_FALLBACK_TYPE = "A21N";
async function handleRequest(adapter, config, staticDir, req, res) {
  const url = new URL(req.url || "/", "http://localhost");
  const pathname = decodeURIComponent(url.pathname);
  if (pathname === "/config") {
    res.writeHead(200, { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" });
    res.end(
      JSON.stringify({
        dpRoot: config.dpRoot,
        visualSource: config.visualSource,
        tailLivery: config.tailLivery,
        logoKey: config.logoKey || "",
        logoSoaring: config.logoSoaring === true,
        homeLat: config.homeLat,
        homeLon: config.homeLon
      })
    );
    return;
  }
  if (pathname === "/sky") {
    const w = typeof config.homeLat === "number" && typeof config.homeLon === "number" ? await (0, import_skyWeather.getSkyWeather)(config.homeLat, config.homeLon) : null;
    sendText(res, 200, JSON.stringify(w || {}), "application/json; charset=utf-8");
    return;
  }
  if (pathname === "/states" && req.method === "GET") {
    const ids = (url.searchParams.get("ids") || "").split(",").map((i) => i.trim()).filter((i) => i && (i.startsWith(`${config.dpRoot}.`) || i === config.dpRoot)).slice(0, 80);
    const out = {};
    await Promise.all(
      ids.map(async (id) => {
        const state = await adapter.getForeignStateAsync(id);
        out[id] = state && state.val !== null && state.val !== void 0 ? String(state.val) : "";
      })
    );
    sendText(res, 200, JSON.stringify(out), "application/json; charset=utf-8");
    return;
  }
  if (pathname === "/settings/geocode" && req.method === "GET" && config.geocode) {
    try {
      const hits = await config.geocode(
        url.searchParams.get("q") || "",
        url.searchParams.get("lang") || "en",
        url.searchParams.get("lat"),
        url.searchParams.get("lon")
      );
      sendText(res, 200, JSON.stringify(hits), "application/json; charset=utf-8");
    } catch (e) {
      sendText(
        res,
        502,
        JSON.stringify({ error: e instanceof Error ? e.message : String(e) }),
        "application/json; charset=utf-8"
      );
    }
    return;
  }
  if (pathname === "/settings/airports" && req.method === "GET" && config.airportSearch) {
    try {
      const hits = await config.airportSearch(
        url.searchParams.get("q") || "",
        url.searchParams.get("lang") || "en"
      );
      sendText(res, 200, JSON.stringify(hits), "application/json; charset=utf-8");
    } catch (e) {
      sendText(
        res,
        502,
        JSON.stringify({ error: e instanceof Error ? e.message : String(e) }),
        "application/json; charset=utf-8"
      );
    }
    return;
  }
  if (pathname === "/settings/airportPick" && req.method === "POST" && config.pickAirport) {
    const ok = config.pickAirport(url.searchParams.get("iata"));
    sendText(res, ok ? 200 : 400, ok ? "OK" : "Bad request");
    return;
  }
  if (pathname === "/settings/homePick" && req.method === "POST" && config.pickHome) {
    const ok = config.pickHome(
      url.searchParams.get("lat"),
      url.searchParams.get("lon"),
      url.searchParams.get("label")
    );
    sendText(res, ok ? 200 : 400, ok ? "OK" : "Bad request");
    return;
  }
  if (pathname.startsWith("/state/")) {
    await handleStateRequest(adapter, config, pathname.slice("/state/".length), url, req, res);
    return;
  }
  const staticEntry = STATIC_FILES[pathname];
  if (staticEntry) {
    serveStaticFile(adapter, staticDir, staticEntry, config.webLang, res);
    return;
  }
  if (pathname === "/aircraft/tails/fleetObserved.json") {
    sendText(
      res,
      200,
      JSON.stringify(config.fleetOverlay && config.fleetOverlay() || { v: 1, airlines: {}, learned: [] }),
      "application/json; charset=utf-8"
    );
    return;
  }
  if (pathname === "/aircraft/index.json") {
    serveAircraftIndex(adapter, staticDir, res);
    return;
  }
  const maskMatch = TAIL_MASK_RE.exec(pathname);
  if (maskMatch) {
    serveAircraftImage(req, staticDir, maskMatch[1], res, "tailMasks", maskMatch[2] === "json" ? "json" : "png");
    return;
  }
  const paintMatch = PAINT_RE.exec(pathname);
  if (paintMatch) {
    servePaintFile(req, staticDir, paintMatch[1], paintMatch[2], res);
    return;
  }
  const lightCfg = LIGHT_CFG_RE.exec(pathname);
  if (lightCfg) {
    fs.readFile(path.join(staticDir, "aircraft", "lights", `${lightCfg[1]}.json`), (err, data) => {
      if (err) {
        sendText(res, 404, "Not found");
        return;
      }
      sendRevalidated(req, res, { "Content-Type": "application/json; charset=utf-8" }, data, lightCfg[1]);
    });
    return;
  }
  const tailMatch = TAIL_FILE_RE.exec(pathname);
  if (tailMatch) {
    serveTailFile(req, staticDir, tailMatch[1], res);
    return;
  }
  const aircraftMatch = AIRCRAFT_IMAGE_RE.exec(pathname);
  if (aircraftMatch) {
    serveAircraftImage(req, staticDir, aircraftMatch[1], res);
    return;
  }
  sendText(res, 404, "Not found");
}
function sendRevalidated(req, res, headers, data, tag) {
  const etag = `"${tag}-${data.length}"`;
  const h = { ...headers, "Cache-Control": "no-cache", ETag: etag };
  if (req.headers["if-none-match"] === etag) {
    res.writeHead(304, h);
    res.end();
    return;
  }
  res.writeHead(200, h);
  res.end(data);
}
function serveAircraftIndex(adapter, staticDir, res) {
  fs.readdir(path.join(staticDir, "aircraft"), (err, files) => {
    const types = err ? [] : files.map((f) => {
      var _a;
      return (_a = /^([A-Z0-9]{2,4})\.png$/.exec(f)) == null ? void 0 : _a[1];
    }).filter((t) => !!t).sort();
    if (err && err.code !== "ENOENT") {
      adapter.log.debug(`[JetFrame] Could not list blank aircraft images: ${err.message}`);
    }
    const fallback = types.includes(BLANK_FALLBACK_TYPE) ? BLANK_FALLBACK_TYPE : "";
    res.writeHead(200, { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" });
    res.end(JSON.stringify({ types, fallback }));
  });
}
function serveAircraftImage(req, staticDir, type, res, subDir = "", ext = "png") {
  const dir = path.join(staticDir, "aircraft", subDir);
  fs.readdir(dir, (listErr, files) => {
    const available = listErr ? [] : files.map((f) => {
      var _a;
      return (_a = new RegExp(`^([A-Z0-9]{2,4})\\.${ext}$`).exec(f)) == null ? void 0 : _a[1];
    }).filter((t) => !!t);
    let chosen = (0, import_aircraftFamily.pickAircraftImageType)(available, type);
    if (!chosen && !(0, import_aircraftFamily.isCataloguedType)(type) && available.includes(BLANK_FALLBACK_TYPE)) {
      chosen = BLANK_FALLBACK_TYPE;
    }
    if (!chosen) {
      sendText(res, 404, "Not found");
      return;
    }
    fs.readFile(path.join(dir, `${chosen}.${ext}`), (err, data) => {
      if (err) {
        sendText(res, 404, "Not found");
        return;
      }
      const headers = {
        "Content-Type": ext === "json" ? "application/json; charset=utf-8" : "image/png"
      };
      if (chosen !== type) {
        headers["X-JetFrame-Placeholder"] = chosen;
      }
      sendRevalidated(req, res, headers, data, `${chosen}${subDir}${ext}`);
    });
  });
}
function serveStaticFile(adapter, staticDir, entry, webLang, res) {
  const filePath = path.join(staticDir, entry.file);
  fs.readFile(filePath, (err, data) => {
    if (err) {
      adapter.log.warn(`[JetFrame] Web server could not read static file ${entry.file}: ${err.message}`);
      sendText(res, 404, "Not found");
      return;
    }
    res.writeHead(200, {
      "Content-Type": entry.contentType,
      "Cache-Control": entry.file.endsWith(".woff2") ? "public, max-age=86400" : "no-store"
    });
    if (entry.file.endsWith(".html")) {
      res.end((0, import_webI18n.applyWebTranslations)(data.toString("utf8"), webLang));
    } else {
      res.end(data);
    }
  });
}
async function handleStateRequest(adapter, config, rawId, url, req, res) {
  var _a;
  const id = rawId.replace(/\/+$/, "");
  if (!id.startsWith(`${config.dpRoot}.`) && id !== config.dpRoot) {
    sendText(res, 403, "Forbidden");
    return;
  }
  if (req.method === "GET") {
    const state = await adapter.getForeignStateAsync(id);
    sendText(res, 200, state && state.val !== null && state.val !== void 0 ? String(state.val) : "");
    return;
  }
  if (req.method === "POST") {
    const isWritable = WRITABLE_STATE_SUFFIXES.some((suffix) => id.endsWith(suffix));
    if (!isWritable) {
      sendText(res, 403, "Forbidden");
      return;
    }
    const rawValue = (_a = url.searchParams.get("value")) != null ? _a : await readRequestBodyValue(req);
    const value = coerceStateValue(rawValue);
    await adapter.setForeignStateAsync(id, value, false);
    sendText(res, 200, "OK");
    return;
  }
  sendText(res, 405, "Method not allowed");
}
function coerceStateValue(raw) {
  if (raw === null) {
    return "";
  }
  if (raw === "true") {
    return true;
  }
  if (raw === "false") {
    return false;
  }
  if (raw !== "" && !Number.isNaN(Number(raw))) {
    return Number(raw);
  }
  return raw;
}
function readRequestBodyValue(req) {
  return new Promise((resolve) => {
    let body = "";
    req.on("data", (chunk) => {
      body += chunk;
    });
    req.on("end", () => {
      const params = new URLSearchParams(body);
      resolve(params.get("value"));
    });
    req.on("error", () => resolve(null));
  });
}
function serveTailFile(req, staticDir, name, res) {
  const file = path.join(staticDir, "aircraft", "tails", name);
  fs.stat(file, (statErr, st) => {
    if (statErr) {
      sendText(res, 404, "Not found");
      return;
    }
    const isPng = name.endsWith(".png");
    const key = `${file}|${st.mtimeMs}|${st.size}`;
    const etag = `"${st.size.toString(16)}-${Math.round(st.mtimeMs).toString(16)}"`;
    const headers = {
      "Content-Type": name.endsWith(".svg") ? "image/svg+xml" : isPng ? "image/png" : "application/json; charset=utf-8",
      // JSON: revalidate (304) instead of re-sending the big index / livery files on every page load; SVG / PNG carry ?v=
      "Cache-Control": name.endsWith(".json") ? "no-cache" : "public, max-age=3600",
      ETag: etag,
      Vary: "Accept-Encoding",
      "X-Content-Type-Options": "nosniff",
      "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'"
    };
    if (req.headers["if-none-match"] === etag) {
      res.writeHead(304, headers);
      res.end();
      return;
    }
    const wantGzip = !isPng && /\bgzip\b/.test(String(req.headers["accept-encoding"] || ""));
    const cached = wantGzip ? GZIP_CACHE.get(key) : void 0;
    if (cached) {
      res.writeHead(200, { ...headers, "Content-Encoding": "gzip" });
      res.end(cached);
      return;
    }
    fs.readFile(file, (err, data) => {
      if (err) {
        sendText(res, 404, "Not found");
        return;
      }
      if (!wantGzip) {
        res.writeHead(200, headers);
        res.end(data);
        return;
      }
      zlib.gzip(data, { level: 6 }, (zErr, zipped) => {
        if (zErr) {
          res.writeHead(200, headers);
          res.end(data);
          return;
        }
        if (GZIP_CACHE.size > 400) {
          GZIP_CACHE.clear();
        }
        GZIP_CACHE.set(key, zipped);
        res.writeHead(200, { ...headers, "Content-Encoding": "gzip" });
        res.end(zipped);
      });
    });
  });
}
function servePaintFile(req, staticDir, type, suffix, res) {
  fs.readdir(path.join(staticDir, "aircraft"), (listErr, files) => {
    const available = listErr ? [] : files.map((f) => {
      var _a;
      return (_a = /^([A-Z0-9]{2,4})\.png$/.exec(f)) == null ? void 0 : _a[1];
    }).filter((t) => !!t);
    let chosen = (0, import_aircraftFamily.pickAircraftImageType)(available, type);
    if (!chosen && !(0, import_aircraftFamily.isCataloguedType)(type) && available.includes(BLANK_FALLBACK_TYPE)) {
      chosen = BLANK_FALLBACK_TYPE;
    }
    if (!chosen) {
      sendText(res, 404, "Not found");
      return;
    }
    fs.readFile(path.join(staticDir, "aircraft", "paintMasks", `${chosen}${suffix}`), (err, data) => {
      if (err) {
        sendText(res, 404, "Not found");
        return;
      }
      sendRevalidated(
        req,
        res,
        { "Content-Type": suffix.endsWith(".json") ? "application/json; charset=utf-8" : "image/png" },
        data,
        `${chosen}${suffix}`
      );
    });
  });
}
// Annotate the CommonJS export names for ESM import in node:
0 && (module.exports = {
  startWebServer
});
//# sourceMappingURL=webServer.js.map
