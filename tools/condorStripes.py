# Condor stripe variants: plane fin transparent (stripes come from the fuselage pattern); condorViewN.svg = same fin with the stripes drawn in (colour | white | colour) for the gallery; D-ASGE keeps the emblem only.
import sys,os,re; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tailLib import *
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','admin','aircraft','tails')
COL={1:'#0D70B1',2:'#CDAE81',3:'#3AB788',4:'#F7515B',5:'#EEA932',6:'#CF3379'}   # blue gold green red yellow pink (liveries.json CFG)
for i in range(1,7):
    k=f'condor-{i}'                                    # plane: transparent, the fuselage pattern carries the stripes over the fin
    open(f'{T}/{k}.svg','w').write(sideA('','','JetFrame own tail artwork: Condor stripes'))
    open(f'{T}/{k}-b.svg','w').write(sideB('','','JetFrame own tail artwork: Condor stripes',205))
    v=f'condorView{i}'                                 # gallery (index.json "tailView"): the same fin with its stripes drawn in
    bg=f'<rect x="-10" y="-70" width="540" height="540" fill="#fff"/><rect x="-10" y="-70" width="132.5" height="540" fill="{COL[i]}"/><rect x="237.4" y="-70" width="122.5" height="540" fill="{COL[i]}"/>'
    open(f'{T}/{v}.svg','w').write(sideA(bg,'','JetFrame own tail artwork: Condor stripes'))
    open(f'{T}/{v}-b.svg','w').write(sideB(bg,'','JetFrame own tail artwork: Condor stripes',205))
src=open(f'{T}/condor-special-asge.svg').read()
m=re.search(r'<g transform="translate\(105 168\) scale\(\.6667\)">.*?</g>\s*</g>',src,re.S)
logo=m.group(0) if m else None
if not logo: raise SystemExit('logo group not found')
open(f'{T}/condor-special-asge.svg','w').write(sideA('',logo,'JetFrame own tail artwork: Eintracht emblem'))
open(f'{T}/condor-special-asge-b.svg','w').write(sideB('',logo,'JetFrame own tail artwork: Eintracht emblem',205,True))
print('ok')
# index.json: gallery shows condorViewN.svg instead of condor-N.svg ("tailView"); the emblem (logo mode) sits on the white band
import json
P=f'{T}/index.json'; ix=json.load(open(P))
ix['tailView']={f'condor-{n}.svg':f'condorView{n}.svg' for n in range(1,7)}
for n in range(1,7): ix['fins'][f'condorView{n}.svg']=dict(ix['fins'][f'condor-{n}.svg'],box=[124,228,112,112])
json.dump(ix,open(P,'w'),ensure_ascii=False,separators=(',',':'))
# Eintracht (D-ASGE): gallery view = black stripes + emblem (rm=[3] drops the emblem group when the live logo replaces it)
