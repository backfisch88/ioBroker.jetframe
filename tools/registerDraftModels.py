#!/usr/bin/env python3
"""Registers the imported draft base models (tools/importDraftMasks.py) everywhere the adapter lists its types:
gallery AC list (+ alias moves), heli sets, frame.html (HELI/SMALL, test names, GEAR_GEO), gear sprites (copied from a relative),
index.json modelMap, Lufthansa-family lettering overrides.   usage: python3 tools/registerDraftModels.py   (run in the project root)"""
import re, json, shutil
from pathlib import Path

A = Path('admin'); AC = A / 'aircraft'; TL = AC / 'tails'
# code: (name, group, aliases, gear relative or None)
M = {
 'A306': ('Airbus A300-600', 'wide', ['A30B'], 'A333'), 'A310': ('Airbus A310', 'wide', [], 'A333'), 'A318': ('Airbus A318', 'narrow', [], 'A319'),
 'A19N': ('Airbus A319neo', 'narrow', [], 'A20N'), 'A338': ('Airbus A330-800', 'wide', [], 'A339'), 'A342': ('Airbus A340-200', 'wide', [], 'A333'),
 'A343': ('Airbus A340-300', 'wide', [], 'A333'), 'A345': ('Airbus A340-500', 'wide', [], 'A333'), 'A346': ('Airbus A340-600', 'wide', [], 'A333'),
 'A35K': ('Airbus A350-1000', 'wide', [], 'A359'), 'B742': ('Boeing 747-200', 'wide', [], 'B748'), 'B744': ('Boeing 747-400', 'wide', ['B743'], 'B748'),
 'B752': ('Boeing 757-200', 'narrow', [], 'B763'), 'B753': ('Boeing 757-300', 'narrow', [], 'B763'), 'B773': ('Boeing 777-300', 'wide', [], 'B77W'),
 'BCS1': ('Airbus A220-100', 'narrow', [], 'BCS3'), 'CRJ2': ('Bombardier CRJ-200', 'regional', ['CRJ1'], 'CRJ9'), 'CRJ7': ('Bombardier CRJ-700', 'regional', [], 'CRJ9'),
 'E170': ('Embraer E170', 'regional', [], 'E190'), 'E175': ('Embraer E175', 'regional', ['E75L', 'E75S'], 'E190'), 'E195': ('Embraer E195', 'regional', [], 'E190'),
 'E290': ('Embraer E190-E2', 'regional', [], 'E190'), 'E295': ('Embraer E195-E2', 'regional', [], 'E190'), 'F100': ('Fokker 100', 'regional', [], 'CRJ9'),
 'F70': ('Fokker 70', 'regional', [], 'CRJ9'), 'F50': ('Fokker 50', 'turbo', [], 'AT76'), 'SF34': ('Saab 340', 'turbo', [], 'DH8D'), 'AT75': ('ATR 72-500', 'turbo', ['AT72'], 'AT76'),
 'A109': ('AgustaWestland AW109', 'heli', [], None), 'A119': ('AgustaWestland AW119', 'heli', [], None), 'A169': ('AgustaWestland AW169', 'heli', [], None),
 'AS32': ('Eurocopter AS332 Super Puma', 'heli', [], None), 'B407': ('Bell 407', 'heli', [], None), 'EC20': ('Eurocopter EC120', 'heli', [], None),
 'EC35': ('Eurocopter EC135', 'heli', [], None), 'H500': ('MD Helicopters MD 500', 'heli', [], None), 'R66': ('Robinson R66', 'heli', [], None),
}
HELI = [t for t, v in M.items() if v[1] == 'heli']

# ---- gallery.html
p = A / 'gallery.html'; s = p.read_text(encoding='utf-8')
m = re.search(r'const AC = (\[.*?\]);\n', s, re.S); ac = json.loads(m.group(1)); by = {r[0]: r for r in ac}
alias = {a for v in M.values() for a in v[2]} | set(M)
for r in ac: r[3] = [a for a in r[3] if a not in alias]            # the aliases move to their own native model
for t, (name, grp, al, rel) in M.items():
    row = [t, name, grp, al]
    if rel: row.append(by[rel][4] if len(by[rel]) > 4 else [])
    if t in by: ac[[r[0] for r in ac].index(t)] = row
    else: ac.append(row)
s = s.replace(m.group(0), 'const AC = ' + json.dumps(ac, separators=(',', ':'), ensure_ascii=False) + ';\n', 1)
hm = re.search(r"const HELI_TYPES = new Set\(\[(.*?)\]\);", s)
hs = sorted(set(re.findall(r"'(\w+)'", hm.group(1))) | set(HELI))
s = s.replace(hm.group(0), "const HELI_TYPES = new Set([" + ', '.join("'" + x + "'" for x in hs) + "]);", 1)
p.write_text(s, encoding='utf-8')

# ---- frame.html
p = A / 'frame.html'; s = p.read_text(encoding='utf-8')
def addset(name):
    global s
    mm = re.search(r"const " + name + r" = new Set\(\[(.*?)\]\);", s)
    cur = re.findall(r"'(\w+)'", mm.group(1)); new = cur + [h for h in HELI if h not in cur]
    s = s.replace(mm.group(0), "const " + name + " = new Set([" + ', '.join("'" + x + "'" for x in new) + "]);", 1)
addset('HELI'); addset('SMALL')
mm = re.search(r"\['A139', 'AgustaWestland AW139'\],\n", s)
s = s.replace(mm.group(0), mm.group(0) + ''.join("\t['%s', '%s'],\n" % (t, M[t][0]) for t in M if t not in ('A139',)), 1)
g = re.search(r"const GEAR_GEO = (\{.*?\});\n", s, re.S); geo = json.loads(g.group(1))
for t, (name, grp, al, rel) in M.items():
    if not rel: continue
    j = json.loads((AC / 'paintMasks' / f'{t}.json').read_text())
    geo[t] = {'s': f"{j['xTail']}|{j['xNose']}", 'w': 2172, 'h': 724, 'p': geo[rel]['p']}
    for part in ('nose', 'main', 'body'):
        f = TL / f'gear-{rel}-{part}.svg'
        if f.exists(): shutil.copy(f, TL / f'gear-{t}-{part}.svg')
s = s.replace(g.group(0), 'const GEAR_GEO = ' + json.dumps(geo, separators=(',', ':')) + ';\n', 1)
p.write_text(s, encoding='utf-8')

# ---- index.json: modelMap
p = TL / 'index.json'; D = json.loads(p.read_text(encoding='utf-8')); mm = D['modelMap']
for t, (name, grp, al, rel) in M.items():
    mm[t] = t
    for a in al: mm[a] = t
# aliases of the relatives that now belong to a native model are already re-pointed above
p.write_text(json.dumps(D, separators=(',', ':'), ensure_ascii=False), encoding='utf-8')

# ---- Lufthansa-family lettering overrides for the new jets (front edge = first window + .006, baseline .2 capH above the window top)
p = TL / 'liveries.json'; L = json.loads(p.read_text(encoding='utf-8'))
def at(pts, x):
    for a, b in zip(pts, pts[1:]):
        if x <= b[0]: return a[1] + (b[1] - a[1]) * (x - a[0]) / ((b[0] - a[0]) or 1)
    return pts[-1][1]
WIDE = ['A306', 'A310', 'A338', 'A342', 'A343', 'A345', 'A346', 'A35K', 'B773']; NARROW = ['A318', 'A19N', 'B752', 'B753']; DECK2 = ['B742', 'B744']
def ov(t):
    j = json.loads((AC / 'paintMasks' / f'{t}.json').read_text())
    if 'win1' not in j: return None
    if t in DECK2: tw, cap = .1802, .17
    elif t in WIDE: tw, cap = .1751, .1875
    else: tw, cap = .1988, .1875
    xT, xN = j['xTail'], j['xNose']; Lx = xN - xT; hRef = max(b[1] - a[1] for a, b in zip(j['top'], j['bottom']))
    cx = j['win1'] + .006 - tw / 2; xc = xT + cx * Lx
    top, bot = at(j['top'], xc), at(j['bottom'], xc); wy = j['win'][0] * xc + j['win'][1]
    yb = wy - (j.get('winH', 14) / 2 + .2 * cap * hRef)
    return {'cx': round(cx, 4), 'tw': tw, 'capH': cap, 'base': round((yb - top) / (bot - top), 4)}
new = {t: ov(t) for t in WIDE + NARROW + DECK2}; new = {k: v for k, v in new.items() if v}
n = 0
for lid in ('LH', 'CIT', 'GEC', 'CLH', 'DLH', 'LH_MOUSE', 'DLH_CENTURY'):
    for z in L['liveries'].get(lid, {}).get('zones', []):
        if z.get('mode') == 'text' and z.get('ov') is not None and z.get('exact'):
            z['ov'].update(new); n += 1
p.write_text(json.dumps(L, separators=(',', ':'), ensure_ascii=False), encoding='utf-8')
print('types', len(M), 'lettering zones', n, 'ov types', len(new))
