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
var aircraftFamily_exports = {};
__export(aircraftFamily_exports, {
  isCataloguedType: () => isCataloguedType,
  pickAircraftImageType: () => pickAircraftImageType
});
module.exports = __toCommonJS(aircraftFamily_exports);
var import_aircraftGroups = require("./aircraftGroups");
const RELATIVES = {
  // Airbus narrowbody
  A318: ["A319", "A320"],
  A19N: ["A319", "A20N"],
  A319: ["A320", "A20N"],
  A320: ["A319", "A20N", "A321"],
  A20N: ["A320", "A21N"],
  A321: ["A320", "A21N"],
  A21N: ["A321", "A20N"],
  // Airbus widebody
  A306: ["A333"],
  A310: ["A333"],
  A30B: ["A333"],
  A332: ["A333"],
  A338: ["A333"],
  A339: ["A333"],
  A342: ["A333"],
  A343: ["A333"],
  A345: ["A333"],
  A346: ["A333"],
  A35K: ["A359"],
  // Boeing narrowbody
  B731: ["B738"],
  B732: ["B738"],
  B733: ["B738"],
  B734: ["B738"],
  B735: ["B738"],
  B736: ["B738"],
  B737: ["B738"],
  B739: ["B738"],
  B37M: ["B38M", "B738"],
  B39M: ["B38M", "B738"],
  B3XM: ["B38M", "B738"],
  B38M: ["B738"],
  B738: ["B38M"],
  // Boeing widebody
  B752: ["B763"],
  B753: ["B763"],
  B762: ["B763"],
  B764: ["B763"],
  B772: ["B77W"],
  B77L: ["B77W"],
  B773: ["B77W"],
  B788: ["B789"],
  B78X: ["B789"],
  B789: ["B788"],
  B742: ["B748", "B77W"],
  B743: ["B748", "B77W"],
  B744: ["B748", "B77W"],
  // A220 / regional
  BCS1: ["BCS3"],
  E170: ["E190"],
  E75L: ["E190"],
  E75S: ["E190"],
  E195: ["E190"],
  E290: ["E190"],
  E295: ["E190"],
  CRJ2: ["CRJ9"],
  CRJ7: ["CRJ9"],
  CRJX: ["CRJ9"],
  DH8A: ["DH8D"],
  DH8B: ["DH8D"],
  DH8C: ["DH8D"],
  AT72: ["AT76"],
  AT75: ["AT76"],
  AT73: ["AT76"],
  AT45: ["AT76"],
  AT46: ["AT76"],
  // Beluga / King Air / Bonanza-Baron lines
  A3ST: ["A337"],
  A337: ["A3ST"],
  BE9L: ["BE20"],
  BE9T: ["BE20"],
  BE10: ["BE20"],
  BE30: ["BE20", "B350"],
  BE33: ["BE36"],
  BE35: ["BE36"],
  BE55: ["BE58"],
  BE56: ["BE58"],
  BE60: ["BE58"],
  BE76: ["BE58"],
  BE95: ["BE58"]
};
function numericPart(type) {
  const digits = type.slice(1).replace(/[^0-9]/g, "");
  return digits ? Number(digits.padEnd(3, "0").slice(0, 3)) : 0;
}
function pickAircraftImageType(available, type) {
  var _a;
  if (available.includes(type)) {
    return type;
  }
  for (const rel of RELATIVES[type] || []) {
    if (available.includes(rel)) {
      return rel;
    }
  }
  const group = import_aircraftGroups.TYPE_GROUP[type];
  if (group) {
    const master = (_a = import_aircraftGroups.GROUPS[group]) == null ? void 0 : _a.master;
    return master && available.includes(master) ? master : "";
  }
  const sameFamily = available.filter((a) => a.slice(0, 2) === type.slice(0, 2));
  if (sameFamily.length) {
    const score = (a) => {
      let common = 0;
      while (common < 4 && a[common] && a[common] === type[common]) {
        common++;
      }
      return [common, Math.abs(numericPart(a) - numericPart(type))];
    };
    return [...sameFamily].sort((a, b) => {
      const [ca, da] = score(a);
      const [cb, db] = score(b);
      return cb - ca || da - db || a.localeCompare(b);
    })[0];
  }
  return "";
}
function isCataloguedType(type) {
  return type in import_aircraftGroups.TYPE_GROUP;
}
// Annotate the CommonJS export names for ESM import in node:
0 && (module.exports = {
  isCataloguedType,
  pickAircraftImageType
});
//# sourceMappingURL=aircraftFamily.js.map
