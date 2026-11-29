from tailLib import *
# ---- Lufthansa (navy, white) and the retro colours (gold) ----
N='#05164D'
add('lufthansa-1', rect(N)+'<circle cx="205" cy="272" r="104" fill="none" stroke="#fff" stroke-width="7"/>', lhCrane('#fff',N), 205, 'JetFrame own tail artwork: Lufthansa modern')
add('lufthansa-2', rect('#0B2D6B')+'<circle cx="205" cy="272" r="104" fill="none" stroke="#F4B400" stroke-width="7"/>', lhCrane('#F4B400','#0B2D6B'), 205, 'JetFrame own tail artwork: Lufthansa retro')
# ---- Qatar: oryx, maroon, grey brush streaks ----
M='#7A1048'
streaks=''.join(f'<path d="M{x0} {y} L{x1} {y}"/>' for x0,x1,y in [(150,330,120),(110,300,152),(100,340,186),(90,350,222),(120,380,262),(160,400,404),(190,420,432)])
qa=f'''<g fill="none" stroke="#CDCDCD" stroke-width="12" stroke-linecap="round">{streaks}</g>
<g fill="{M}"><path d="M250 270 C270 272 292 284 312 304 C334 326 352 346 362 366 C366 374 360 380 352 380 C340 380 330 372 318 368 C300 380 276 392 256 392 C236 396 216 420 200 462 L120 462 C140 400 170 350 200 312 C214 292 230 276 250 270Z"/>
<path d="M236 284 C226 256 222 240 224 224 C238 240 250 262 258 276Z"/><path d="M258 274 C200 232 130 160 36 70 C130 140 208 208 272 282Z"/><path d="M268 282 C214 254 150 214 60 150 C150 206 222 252 280 292Z"/></g>
<path d="M298 322 C318 338 334 352 346 368 C328 360 312 346 296 332Z" fill="#fff"/><circle cx="288" cy="312" r="4" fill="#fff"/>'''
add('qatar-airways-1', rect('#fff'), qa, 245, 'JetFrame own tail artwork: Qatar Airways')
# ---- Turkish: red, big ring, crescent wing and a long dagger tail ----
tk='''<circle cx="212" cy="296" r="148" fill="none" stroke="#fff" stroke-width="8"/>
<g fill="#fff"><path d="M166 170 C264 186 316 262 280 342 C282 266 240 214 146 194Z"/><path d="M96 372 L346 318 L262 342 C220 354 160 366 96 372Z"/></g>'''
add('turkish-airlines-1', rect('#FB1B1B'), tk, 212, 'JetFrame own tail artwork: Turkish Airlines')
# ---- KLM: crown with cross, bold letters ----
K='#00A1DE'
klm=f'''<g fill="{K}"><path d="M118 244 L118 222 C126 226 132 222 140 214 C146 224 156 228 165 224 L174 214 L184 224 C193 228 203 224 209 214 C217 222 223 226 231 222 L231 244Z"/>
<circle cx="125" cy="212" r="7"/><circle cx="150" cy="204" r="7"/><circle cx="175" cy="198" r="7"/><circle cx="200" cy="204" r="7"/><circle cx="225" cy="212" r="7"/>
<rect x="170" y="170" width="10" height="26"/><rect x="162" y="178" width="26" height="9"/><rect x="118" y="246" width="113" height="8" rx="2"/></g>
<text x="175" y="318" text-anchor="middle" font-family="Arial Black,Helvetica Neue,Helvetica,Arial,sans-serif" font-weight="900" font-size="68" textLength="190" lengthAdjust="spacingAndGlyphs" fill="{K}">KLM</text>'''
add('klm-1', rect('#fff'), klm, 175, 'JetFrame own tail artwork: KLM', keep=True)
# ---- Ryanair: gold harp, neck swoop, column with a head, fanned strings ----
G='#F2C82F'
st=''.join(f'<path d="M{100+30*i} {212-4*i} L{[150,176,200,222,240][i]} {[372,330,292,258,228][i]}"/>' for i in range(5))
ry=f'''<g fill="none" stroke="{G}" stroke-linecap="round"><path d="M60 218 C120 186 192 182 262 204" stroke-width="20"/><path d="M262 204 C274 252 244 314 176 394" stroke-width="22"/><g stroke-width="8">{st}</g></g><circle cx="270" cy="184" r="15" fill="{G}"/>'''
add('ryanair-1', rect('#1A3598'), ry, 175, 'JetFrame own tail artwork: Ryanair')
# ---- LOT: ring with an abstract crane built from three strokes ----
L='#1B316B'
lot=f'''<circle cx="196" cy="270" r="132" fill="none" stroke="#fff" stroke-width="7"/>
<g fill="#fff"><path d="M268 118 L288 132 C262 190 236 244 214 290 L196 280 C220 234 246 176 268 118Z"/><circle cx="280" cy="126" r="11"/>
<path d="M66 296 L212 280 L214 296 L70 306Z"/><path d="M208 290 L228 280 C252 300 272 326 286 352 L270 358 C250 332 228 308 208 290Z"/><path d="M228 280 C246 270 266 272 284 284 C264 284 246 286 228 292Z"/></g>'''
add('lot-polish-airlines-1', rect(L), lot, 196, 'JetFrame own tail artwork: LOT Polish Airlines')
# ---- Air Canada: slim ring with a gap at the bottom, big maple leaf ----
half=[(0,-54),(7,-40),(17,-46),(14,-27),(36,-36),(30,-17),(50,-12),(38,-1),(52,15),(27,10),(22,24),(8,19),(5,44)]
k=1.3; cx,cy=205,272
pts=[(cx+x*k,cy+y*k) for x,y in half]+[(cx-x*k,cy+y*k) for x,y in reversed(half)]
leaf='M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in pts)+'Z'
ac=f'''<path d="M219 367 A96 96 0 1 0 191 367" fill="none" stroke="#E32D2D" stroke-width="10" stroke-linecap="round"/><path d="{leaf}" fill="#E32D2D"/>'''
add('air-canada-1', rect('#1E1E1E'), ac, 205, 'JetFrame own tail artwork: Air Canada')
fit('qatar-airways-1',1.28,0,-14)
