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
var legacyCleanup_exports = {};
__export(legacyCleanup_exports, {
  removeObsoleteImageData: () => removeObsoleteImageData
});
module.exports = __toCommonJS(legacyCleanup_exports);
const OBSOLETE_STATES = [
  "manufacturerLogoText",
  "manufacturerLogoUrl",
  "logoUrl",
  "jetphotosUrl",
  "jetphotosImageUrl",
  "localLogoUrl",
  "localImageUrl",
  "finalImageUrl"
];
const OBSOLETE_CACHE_DIRS = ["img/jet", "img/logos", "img/manufacturer"];
async function removeObsoleteImageData(adapter, dpRoot) {
  for (const base of ["current", "airport", "overflight"]) {
    for (const name of OBSOLETE_STATES) {
      try {
        const id = `${dpRoot}.${base}.${name}`;
        if (await adapter.getForeignObjectAsync(id)) {
          await adapter.delForeignObjectAsync(id);
        }
      } catch {
      }
    }
  }
  try {
    const id = `${dpRoot}.clearImageCache`;
    if (await adapter.getForeignObjectAsync(id)) {
      await adapter.delForeignObjectAsync(id);
    }
  } catch {
  }
  for (const dir of OBSOLETE_CACHE_DIRS) {
    try {
      const files = await adapter.readDirAsync("jetframe.admin", dir);
      for (const f of files || []) {
        if (f == null ? void 0 : f.file) {
          await adapter.unlinkAsync("jetframe.admin", `${dir}/${f.file}`).catch(() => void 0);
        }
      }
    } catch {
    }
  }
}
// Annotate the CommonJS export names for ESM import in node:
0 && (module.exports = {
  removeObsoleteImageData
});
//# sourceMappingURL=legacyCleanup.js.map
