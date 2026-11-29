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
var fleetLearn_exports = {};
__export(fleetLearn_exports, {
  FleetLearn: () => FleetLearn,
  LEARN_MIN_REGS: () => LEARN_MIN_REGS,
  LEARN_MIN_REGS_CLOSED: () => LEARN_MIN_REGS_CLOSED,
  LEARN_WINDOW_DAYS: () => LEARN_WINDOW_DAYS,
  readFleetIndex: () => readFleetIndex
});
module.exports = __toCommonJS(fleetLearn_exports);
var fs = __toESM(require("node:fs"));
var path = __toESM(require("node:path"));
const DAY_MS = 864e5;
const LEARN_WINDOW_DAYS = 90;
const LEARN_MIN_REGS = 2;
const LEARN_MIN_REGS_CLOSED = 3;
const MAX_REGS_PER_PAIR = 12;
const TYPE_RE = /^[A-Z][A-Z0-9]{1,3}$/;
const REG_RE = /^[A-Z0-9]{3,10}$/;
const OP_RE = /^[A-Z]{3}$/;
class FleetLearn {
  constructor(index) {
    this.index = index;
  }
  pairs = /* @__PURE__ */ new Map();
  dirty = false;
  known(op) {
    return !!(this.index.airlines && this.index.airlines[op]) || !!(this.index.fleet && this.index.fleet[op]);
  }
  inLibrary(op, type) {
    const f = this.index.fleet && this.index.fleet[op];
    return !!f && f.includes(type);
  }
  isClosed(op) {
    return !!this.index.fleetClosed && this.index.fleetClosed.includes(op);
  }
  distinct(rec, now) {
    return Object.values(rec.regs).filter((ts) => ts >= now - LEARN_WINDOW_DAYS * DAY_MS).length;
  }
  need(op) {
    return this.isClosed(op) ? LEARN_MIN_REGS_CLOSED : LEARN_MIN_REGS;
  }
  /**
   * Records one sighting. Returns true when this sighting made the type newly available for the operator.
   *
   * @param opRaw operator ICAO (3 letters, from the standing data of the callsign or the registered owner)
   * @param typeRaw actual ICAO aircraft type from the feed
   * @param regRaw registration from the feed
   * @param now current time in ms
   * @param iataRaw IATA code of the operator, when known
   */
  record(opRaw, typeRaw, regRaw, now = Date.now(), iataRaw = "") {
    const op = String(opRaw || "").trim().toUpperCase();
    const type = String(typeRaw || "").trim().toUpperCase();
    const reg = String(regRaw || "").trim().toUpperCase().replace(/-/g, "");
    if (!OP_RE.test(op) || !this.known(op) || !TYPE_RE.test(type) || !REG_RE.test(reg)) {
      return false;
    }
    if (this.inLibrary(op, type)) {
      return false;
    }
    const key = `${op}|${type}`;
    let rec = this.pairs.get(key);
    if (!rec) {
      rec = { regs: {}, first: now, last: now };
      this.pairs.set(key, rec);
    }
    const before = this.distinct(rec, now);
    rec.regs[reg] = now;
    rec.last = now;
    const iata = String(iataRaw || "").trim().toUpperCase();
    if (/^[A-Z0-9]{2}$/.test(iata)) {
      rec.iata = iata;
    }
    const regs = Object.entries(rec.regs).sort((a, b) => b[1] - a[1]);
    if (regs.length > MAX_REGS_PER_PAIR) {
      rec.regs = Object.fromEntries(regs.slice(0, MAX_REGS_PER_PAIR));
    }
    this.dirty = true;
    const after = this.distinct(rec, now);
    const need = this.need(op);
    return before < need && after >= need;
  }
  overlay(now = Date.now()) {
    const airlines = {};
    const learned = [];
    const aliases = {};
    for (const [key, rec] of [...this.pairs.entries()].sort((a, b) => a[0].localeCompare(b[0]))) {
      const [op, type] = key.split("|");
      const n = this.distinct(rec, now);
      if (n < this.need(op) || this.inLibrary(op, type)) {
        continue;
      }
      (airlines[op] = airlines[op] || []).push(type);
      if (rec.iata && !(aliases[op] || []).includes(rec.iata)) {
        (aliases[op] = aliases[op] || []).push(rec.iata);
      }
      learned.push({ op, type, regs: n, closed: this.isClosed(op), lastSeen: new Date(rec.last).toISOString() });
    }
    return {
      v: 1,
      generatedAt: new Date(now).toISOString(),
      windowDays: LEARN_WINDOW_DAYS,
      airlines,
      aliases,
      learned
    };
  }
  prune(now = Date.now()) {
    for (const [key, rec] of this.pairs) {
      for (const [reg, ts] of Object.entries(rec.regs)) {
        if (ts < now - LEARN_WINDOW_DAYS * DAY_MS) {
          delete rec.regs[reg];
          this.dirty = true;
        }
      }
      if (!Object.keys(rec.regs).length) {
        this.pairs.delete(key);
      }
    }
  }
  toJSON() {
    return { v: 1, pairs: Object.fromEntries(this.pairs) };
  }
  load(data, now = Date.now()) {
    const pairs = data == null ? void 0 : data.pairs;
    if (pairs && typeof pairs === "object") {
      for (const [key, rec] of Object.entries(pairs)) {
        if (/^[A-Z]{3}\|[A-Z][A-Z0-9]{1,3}$/.test(key) && rec && typeof rec.regs === "object") {
          this.pairs.set(key, {
            regs: Object.fromEntries(
              Object.entries(rec.regs).filter(([r, t]) => REG_RE.test(r) && Number.isFinite(t))
            ),
            first: Number(rec.first) || now,
            last: Number(rec.last) || now,
            iata: /^[A-Z0-9]{2}$/.test(String(rec.iata)) ? rec.iata : void 0
          });
        }
      }
    }
    this.prune(now);
    this.dirty = false;
  }
  takeDirty() {
    const d = this.dirty;
    this.dirty = false;
    return d;
  }
}
function readFleetIndex(adminDir) {
  try {
    return JSON.parse(
      fs.readFileSync(path.join(adminDir, "aircraft", "tails", "index.json"), "utf8")
    );
  } catch {
    return {};
  }
}
// Annotate the CommonJS export names for ESM import in node:
0 && (module.exports = {
  FleetLearn,
  LEARN_MIN_REGS,
  LEARN_MIN_REGS_CLOSED,
  LEARN_WINDOW_DAYS,
  readFleetIndex
});
//# sourceMappingURL=fleetLearn.js.map
