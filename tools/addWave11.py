#!/usr/bin/env python3
"""Wave 11: lettering placed as measured on the reference side views (letteringBoxes.json), Emirates fin + red sweep over the rear fuselage.
Run in the project root after autoLivery.py / addWave9.py / addWave10.py."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from tailLib import sideA, sideB

D = Path('admin/aircraft/tails')
RED, GREEN, BLACK = '#D71921', '#00732F', '#111111'

# ---------------------------------------------------------------- Emirates fin: reference geometry (nose-left crop of the reference fin) mapped onto the fin outline
import numpy as np, cv2
# reference fin (Emirates A350 side view, mirrored so the nose points right like our fin): corners tip/trailing edge, tip/leading edge, root/leading edge, root/trailing edge
_SRC = np.float32([[18, 22], [150, 22], [472, 358], [140, 316]])
_DST = np.float32([[12, 30], [140, 32], [484, 426], [105, 443]])
_M = cv2.getPerspectiveTransform(_SRC, _DST)
def mp(cx, cy):
    v = _M @ np.array([cx, cy, 1.0]); return float(v[0] / v[2]), float(v[1] / v[2])
def poly(pts, col): return '<path d="M' + ' L'.join('%.1f %.1f' % mp(*p) for p in pts) + f'Z" fill="{col}"/>'
def emiratesFin():
    bg = '<rect width="514" height="462" fill="#FFFFFF"/>'
    bg += poly([(-10, 8), (18, 22), (190, 135), (272, 235), (60, 120), (-10, 70)], GREEN)                       # green band from the trailing edge up to the red sweep
    bg += poly([(70, 178), (335, 300), (386, 386), (112, 276)], BLACK)                                 # black band
    bg += poly([(190, 135), (270, 185), (350, 255), (440, 340), (500, 400), (500, 430), (420, 430), (395, 390), (340, 310), (272, 235)], RED)    # red sweep, widening towards the root
    return bg
def fin(): return sideA(emiratesFin(), '', 'JetFrame own tail artwork: Emirates-style fin'), sideB(emiratesFin(), '', 'JetFrame own tail artwork: Emirates-style fin', 257)

# red sweep over the rear fuselage (xn 0 tail .. 1 nose, v 0 roof .. 1 belly): thin tapered blade from the belly up into the fin root
SWEEP = [[0.2736, 0.923], [0.2336, 0.728], [0.1936, 0.436], [0.1756, 0.164], [0.1616, -0.1], [0.1296, -0.1], [0.1376, 0.132], [0.1656, 0.339], [0.1936, 0.611], [0.2256, 0.787]]

SKIP = {'AIQ', 'AXM', 'AK', 'AWQ', 'QZ', 'FD', 'IAD', 'I5', 'WZZ', 'W6', 'WMT', 'WUK', 'WAZ'}       # own script / slanted wordmarks keep their placement
def applyBoxes(liv):
    box = json.loads((Path(__file__).parent / 'letteringBoxes.json').read_text()) if (Path(__file__).parent / 'letteringBoxes.json').exists() else {}
    n = 0
    for c, l in liv['liveries'].items():
        b = box.get(c)
        if not b or c in SKIP: continue
        if not (.06 <= b['cap'] <= .5 and .05 <= b['w'] <= .4 and .1 <= b['base'] <= .78): continue          # implausible measurement: keep the automatic placement
        for z in l.get('zones', []):
            if z.get('mode') == 'text' and not z.get('script'):
                r = b['w'] * 10.5 / b['cap'] / (.86 * max(3, len(z.get('text', ''))))                        # width / height of the measured box against the wording it has to carry
                if not .5 < r < 3.2:
                    for k in ('exact', 'tw', 'capH', 'base'): z.pop(k, None)
                    continue
                z.update(exact=True, cx=b['xc'], tw=b['w'], capH=b['cap'], base=b['base']); n += 1
                if b.get('col'): z['color'] = '#FFFFFF' if min(int(b['col'][i:i + 2], 16) for i in (1, 3, 5)) > 235 else b['col']
    return n

def main():
    idx = json.loads((D / 'index.json').read_text()); liv = json.loads((D / 'liveries.json').read_text())
    n = applyBoxes(liv)
    cv = json.loads((Path(__file__).parent / 'condorVariants.json').read_text())          # Condor: colour scheme per registration (registrations.json -> variantFiles + variants), lost when the generic fin generator ran
    idx['airlines']['CFG'] = dict(cv['index']); idx['airlines']['DE'] = dict(cv['index']); liv['liveries']['CFG'] = cv['livery']
    a, b = fin(); (D / 'emirates-own.svg').write_text(a); (D / 'emirates-own-b.svg').write_text(b)
    if 'UAE' in idx['airlines']: idx['airlines']['UAE'].update(file='emirates-own.svg', color='#FFFFFF')
    zs = [z for z in liv['liveries']['UAE']['zones'] if z.get('mode') != 'poly']
    for z in zs:
        if z.get('mode') == 'text': z.update(text='Emirates', color='#B8884F', serif=True, keepWin=True, weight=700, exact=True, cx=0.762, tw=0.229, capH=0.44, base=0.527)
    liv['liveries']['UAE']['zones'] = [dict(mode='poly', color=RED, pts=SWEEP)] + zs
    liv['liveries']['UAE']['status'] = 'draft-wave11'
    (D / 'index.json').write_text(json.dumps(idx, ensure_ascii=False, separators=(',', ':')))
    (D / 'liveries.json').write_text(json.dumps(liv, ensure_ascii=False, separators=(',', ':')))
    print('wave 11 done, lettering placed on', n, 'zones')
if __name__ == '__main__': main()
