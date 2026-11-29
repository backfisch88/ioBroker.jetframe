#!/usr/bin/env python3
"""Builds the fleet part of admin/aircraft/tails/index.json from tools/fleetLegacy.json (own list, kept) + a FleetGate file.
Usage: python3 tools/buildFleet.py fleet-allowlist-vN.json [--dry]
Types stay exact ICAO codes. The graphic model of a type comes from the AC list in admin/gallery.html (one table, nothing else):
a native model wins, then the alias of the closest model, else neutral. index.json gets the table as "modelMap" for frame.html."""
import json, os, re, sys, collections
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = R + '/admin/aircraft/tails/index.json'
src = [a for a in sys.argv[1:] if not a.startswith('--')][0]
import csv
d = json.load(open(src)); A = d['airlines']; S = d['specials']
leg = json.load(open(R + '/tools/fleetLegacy.json'))
idx = json.load(open(P))
html = open(R + '/admin/gallery.html', encoding='utf-8').read()
ac = json.loads(re.search(r'const AC = (\[\[.*?\]\]);\n', html).group(1))
MM = {}
for r in ac:
    MM[r[0]] = r[0]
    for a in r[3]: MM.setdefault(a, r[0])
# category per type: the existing type-group catalogue (src/lib/aircraftGroups.ts), coarsened; used only to keep generic airliner previews away from helicopters, GA, turboprops, military
tg = open(R + '/src/lib/aircraftGroups.ts', encoding='utf-8').read()
TG = dict(re.findall(r"\t(\w+): '(\w+)',", tg.split('export const GROUPS')[0]))
TG.update(json.load(open(R + '/tools/fleetVariants.json'))['typeGroupExtra'])      # types the group list got later (R44)
GC = dict(re.findall(r"\t(\w+): \{ category: '(\w+)'", tg))
WIDE = {'A330_FAMILY', 'A340_FAMILY', 'A350_FAMILY', 'A380', 'A300_FAMILY', 'B747_FAMILY', 'B767_FAMILY', 'B777_FAMILY', 'B787_FAMILY', 'MD11_TRIJET', 'HEAVY_CARGO_JET'}
def cat(g):
    if g in WIDE: return 'wide'
    c = GC.get(g, '')
    return 'narrow' if c == 'passenger_jet' else 'regional' if c == 'regional_jet' else 'other'
typeCat = {t: cat(g) for t, g in TG.items()}
OKS = ('registration_type_verified', 'previous_type_evidence')
fleet = {k: list(v) for k, v in leg['fleet'].items()}
cand = {k: list(v) for k, v in leg['fleetCand'].items()}
fsp = {k: list(v) for k, v in leg['fleetSp'].items()}
ok = []
exc = collections.defaultdict(set)
ep = os.path.join(os.path.dirname(os.path.abspath(src)), 'scoped-exclusions.csv')
if os.path.exists(ep):
    for r in csv.DictReader(open(ep, encoding='utf-8-sig'), delimiter=';'): exc[r['code']].add(r['type'])
gone = 0
for m in (fleet, cand):          # documented scoped exclusions leave the own list too; missing data never does
    for k in list(m):
        keep = [t for t in m[k] if t not in exc.get(k, ())]
        gone += len(m[k]) - len(keep); m[k] = keep
        if not keep: del m[k]
closed, conf = [], {}
for k, v in A.items():
    if v['status'] == 'positive_evidence':
        dt = list(v['defaultGalleryTypes']); ok.append(k); cand.pop(k, None)
        if v.get('fleetScope') == 'regular_brand_complete':      # documented complete regular fleet: the evidence replaces the own list
            fleet[k] = dt; closed.append(k)
        else:                                                    # partial: the own list stays, evidence only adds (a missing type proves nothing)
            old = [t for t in fleet.get(k, []) if t not in exc.get(k, ())]
            fleet[k] = dt + [t for t in old if t not in dt]; conf[k] = dt
    elif v['status'] == 'review_only' and k not in fleet:
        c = list(cand.get(k, []))
        for t in v.get('corroboratedCandidates', []) + v.get('singleSourceCandidates', []) + v.get('reviewTypes', []):
            if t not in c and t not in A[k].get('allowedTypes', []): c.append(t)
        if c: cand[k] = c
spReg, spHist = {}, []
for k, v in S.items():
    if v.get('historicalPreviewOnly'): spHist.append(k); fsp.pop(k, None); continue
    rec = v.get('typeRecords', {})
    reg = {r: x['type'] for r, x in rec.items() if x.get('status') in OKS}
    if reg: spReg[k] = reg
    ts = []
    for t in list(reg.values()) + [x['type'] for x in rec.values()] + list(v.get('candidateTypes', [])):
        if t not in ts: ts.append(t)
    if ts: fsp[k] = ts
idx['icao'] = {c: r['icao'] for c, r in sorted(A.items()) if r.get('icao') and r['icao'] != c}      # IATA / own code -> operator ICAO (the learned fleet is keyed by ICAO)
idx['fleet'] = fleet; idx['fleetCand'] = cand; idx['fleetSp'] = fsp
idx['fleetOk'] = sorted(ok); idx['fleetClosed'] = sorted(closed); idx['fleetConf'] = {k: v for k, v in sorted(conf.items())}; idx['variantRules'] = d.get('modelVariantRules', {}); idx['spVar'] = json.load(open(R + '/tools/fleetVariants.json'))['spVar']; idx['spReg'] = spReg; idx['spHist'] = sorted(spHist); idx['modelMap'] = MM; idx['typeCat'] = typeCat; idx['genModels'] = ['A320', 'B738', 'A333', 'E190']
print('own-list entries removed by documented exclusions:', gone)
used = collections.Counter()
for m in (fleet, cand, fsp):
    for ts in m.values():
        for t in ts: used[t] += 1
nat = [t for t in used if t in {r[0] for r in ac}]
sub = [t for t in used if t in MM and MM[t] != t]
non = [t for t in used if t not in MM]
print('verified airlines', len(ok), '| fleet', len(fleet), 'cand', len(cand), 'special', len(fsp), 'specialRegs', sum(map(len, spReg.values())), 'hist', len(spHist))
print('types used', len(used), '| native', len(nat), '| substitute', len(sub), '| no model', len(non))
print('substitute:', {t: MM[t] + ' x' + str(used[t]) for t in sorted(sub, key=lambda t: -used[t])})
print('no model:', {t: used[t] for t in sorted(non, key=lambda t: -used[t])})
if '--dry' not in sys.argv:
    json.dump(idx, open(P, 'w'), ensure_ascii=False, separators=(',', ':')); print('written', os.path.getsize(P))
