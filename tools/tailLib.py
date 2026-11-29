# Own tail logos: every design = background (stripes, colours) + logo group; the port side (B) is the mirrored tail with the logo kept upright.
import math
CLIP='M70 1 C44 1 14 4 8 30 C4 39 9 58 14 80 L105 443 Q108 459 126 459 L469 459 Q500 459 484 426 L140 32 Q109 -1 70 1 Z'
def sideA(bg, logo, label):
    label = label.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="514" height="462" viewBox="0 0 514 462" role="img" aria-label="{label}">'
            f'<defs><clipPath id="tailClip"><path d="{CLIP}"/></clipPath></defs><g clip-path="url(#tailClip)">{bg}{logo}</g></svg>')
def sideB(bg, logo, label, lx, keep=False):
    label = label.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;')
    inner = f'<g transform="translate({2*lx} 0) scale(-1 1)">{logo}</g>' if keep else logo
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="514" height="462" viewBox="0 0 514 462" role="img" aria-label="{label} (port side)">'
            f'<defs><clipPath id="tailClip"><path d="{CLIP}"/></clipPath></defs><g transform="translate(514 0) scale(-1 1)"><g clip-path="url(#tailClip)">{bg}{inner}</g></g></svg>')
def rect(c): return f'<rect width="514" height="462" fill="{c}"/>'
def blade(P,t,w,bow):                                   # curved tapered feather from P to tip t
    dx,dy=t[0]-P[0],t[1]-P[1]; L=math.hypot(dx,dy); nx,ny=-dy/L,dx/L
    c=((P[0]+t[0])/2-nx*bow,(P[1]+t[1])/2-ny*bow)
    a=(P[0]+nx*w,P[1]+ny*w); b=(P[0]-nx*w,P[1]-ny*w)
    return f'<path d="M{a[0]:.1f} {a[1]:.1f} Q{c[0]+nx*w*.6:.1f} {c[1]+ny*w*.6:.1f} {t[0]} {t[1]} Q{c[0]-nx*w*.6:.1f} {c[1]-ny*w*.6:.1f} {b[0]:.1f} {b[1]:.1f}Z"/>'
def lhCrane(col,bg,cx=205,cy=272,sc=.9,tips=None,face=1):
    P=(204,284); tips=tips or [(96,222),(100,244),(110,266),(126,288)]
    bl=''.join(blade(P,t,9-i*1.2,14) for i,t in enumerate(tips))
    return (f'<g transform="translate({cx} {cy}) scale({sc*face} {sc}) translate(-205 -272)"><g fill="{col}">{bl}'
            f'<path d="M302 247 L284 255 C270 254 260 262 250 274 C238 290 222 302 200 310 C184 316 166 316 150 314 C170 302 188 292 204 278 C220 264 234 252 252 245 C266 239 282 240 294 244Z"/>'
            f'<circle cx="204" cy="286" r="12"/></g><g stroke="{col}" stroke-width="4" stroke-linecap="round" fill="none"><path d="M158 312 L124 334"/><path d="M168 314 L136 344"/></g>'
            f'<circle cx="283" cy="248" r="2.6" fill="{bg}"/></g>')
DESIGNS={}
def add(key, bg, logo, lx, label, keep=False): DESIGNS[key]=(bg,logo,lx,label,keep)
# ---- shared helpers for the batch files ----
def dband(c0,c1,col,k=.873):                            # band parallel to the trailing edge
    return f'<path d="M{c0} 0 L{c1} 0 L{c1+k*462:.0f} 462 L{c0+k*462:.0f} 462Z" fill="{col}"/>'
def star(cx,cy,R,r,n=5,rot=-90,col='#fff'):
    p=[]
    for i in range(2*n):
        a=math.radians(rot+i*180/n); q=R if i%2==0 else r
        p.append(f'{cx+q*math.cos(a):.1f} {cy+q*math.sin(a):.1f}')
    return f'<path d="M{" L".join(p)}Z" fill="{col}"/>'
def ring(cx,cy,r,w,col): return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{col}" stroke-width="{w}"/>'
def leaf(cx,cy,k,col):
    half=[(0,-54),(7,-40),(17,-46),(14,-27),(36,-36),(30,-17),(50,-12),(38,-1),(52,15),(27,10),(22,24),(8,19),(5,44)]
    pts=[(cx+x*k,cy+y*k) for x,y in half]+[(cx-x*k,cy+y*k) for x,y in reversed(half)]
    return f'<path d="M{" L".join(f"{x:.1f} {y:.1f}" for x,y in pts)}Z" fill="{col}"/>'
def acRing(col,cx=205,cy=272):
    return f'<path d="M{cx+14} 367 A96 96 0 1 0 {cx-14} 367" fill="none" stroke="{col}" stroke-width="10" stroke-linecap="round"/>'+leaf(cx,cy,1.3,col)
def dots(lst,col):  return ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c or col}"/>' for x,y,r,c in lst)
def gull(col,cx=200,cy=270,s=1):
    return (f'<g transform="translate({cx} {cy}) scale({s}) translate(-200 -270)" fill="{col}"><path d="M150 360 C160 300 190 230 236 168 C228 214 214 262 196 300 C230 276 262 262 292 262 C258 290 214 326 150 360Z"/>'
            f'<path d="M236 168 C246 166 254 170 258 178 C250 176 244 176 238 180Z"/></g>')
def lband(c0,c1,col,k=.079): return f'<path d="M{c0} 0 L{c1} 0 L{c1+k*462:.0f} 462 L{c0+k*462:.0f} 462Z" fill="{col}"/>'
def fit(k,sc=1,dx=0,dy=0):
    bg,logo,lx,label,keep=DESIGNS[k]; DESIGNS[k]=(bg,f'<g transform="translate({205+dx} {290+dy}) scale({sc}) translate(-205 -290)">{logo}</g>',lx,label,keep)
