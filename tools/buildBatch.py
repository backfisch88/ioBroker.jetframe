import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tailLib import *
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),sys.argv[1])).read())
out=sys.argv[2]; os.makedirs(out,exist_ok=True)
for k,(bg,logo,lx,label,keep) in DESIGNS.items():
    open(f'{out}/{k}.svg','w').write(sideA(bg,logo,label)); open(f'{out}/{k}-b.svg','w').write(sideB(bg,logo,label,lx,keep))
print(len(DESIGNS),'designs ->',out)
