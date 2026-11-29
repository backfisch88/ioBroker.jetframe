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
var stateCache_exports = {};
__export(stateCache_exports, {
  hasStateData: () => hasStateData,
  isStateFresh: () => isStateFresh
});
module.exports = __toCommonJS(stateCache_exports);
async function isStateFresh(adapter, dataId, lastUpdateId, maxAgeMs, nowFn = Date.now) {
  try {
    const last = await adapter.getForeignStateAsync(lastUpdateId);
    const ts = Date.parse(String((last == null ? void 0 : last.val) || ""));
    if (!Number.isFinite(ts) || nowFn() - ts > maxAgeMs) {
      return false;
    }
    const data = await adapter.getForeignStateAsync(dataId);
    const raw = String((data == null ? void 0 : data.val) || "");
    return raw.length > 2 && raw !== "[]";
  } catch {
    return false;
  }
}
async function hasStateData(adapter, dataId) {
  try {
    const data = await adapter.getForeignStateAsync(dataId);
    const raw = String((data == null ? void 0 : data.val) || "");
    return raw.length > 2 && raw !== "[]";
  } catch {
    return false;
  }
}
// Annotate the CommonJS export names for ESM import in node:
0 && (module.exports = {
  hasStateData,
  isStateFresh
});
//# sourceMappingURL=stateCache.js.map
