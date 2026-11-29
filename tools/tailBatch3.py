from tailLib import *
W='#fff'
def A(k,bg,logo,lx,label,keep=False): add(k,bg,logo,lx,'JetFrame own tail artwork: '+label,keep)
# aegean: blue, light-blue and white waves
wv=lambda y,col,w: f'<path d="M40 {y} C120 {y-60} 190 {y+60} 260 {y} S 360 {y-50} 440 {y-20}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>'
A('aegean-airlines-1',rect('#1441BF'),wv(150,'#fff',26)+wv(215,'#9FD5FF',34)+wv(285,'#fff',22)+wv(345,'#9FD5FF',30),205,'Aegean waves')
# aer lingus: teal with a shamrock
heart='M0 0 C-34 -26 -52 -62 -26 -78 C-12 -86 0 -74 0 -62 C0 -74 12 -86 26 -78 C52 -62 34 -26 0 0Z'
sham=''.join(f'<path transform="translate(205 262) rotate({a}) translate(0 -6)" d="{heart}" fill="#82C341"/>' for a in (0,120,240))+'<path d="M205 262 C214 300 236 326 262 340" fill="none" stroke="#82C341" stroke-width="12" stroke-linecap="round"/>'
A('aer-lingus-1',rect('#007E7E'),sham,205,'Aer Lingus shamrock')
# aeroitalia: green, white and red bands with a curve
A('aeroitalia-1',rect('#fff')+dband(10,112,'#2B783A')+dband(-30,10,'#fff')+dband(-72,-36,'#FC171D')+'<path d="M60 330 C160 300 260 330 420 440 L420 462 L60 462Z" fill="#4BA03F"/>','',205,'Aeroitalia bands')
# aeromexico: eagle head in white on dark blue
head='<path d="M110 340 C112 262 160 206 238 196 C290 190 330 214 340 252 C312 242 288 248 284 266 C306 272 322 286 322 306 C298 296 276 300 268 318 C250 350 200 366 110 340Z" fill="#fff"/><path d="M284 266 C306 272 322 286 322 306" fill="none" stroke="#0C2F59" stroke-width="6"/><circle cx="262" cy="236" r="9" fill="#0C2F59"/><path d="M120 300 L230 296 M126 320 L226 316 M140 340 L214 338" stroke="#0C2F59" stroke-width="6"/>'
A('aeromexico-1',rect('#0C2F59'),head,225,'Aeromexico eagle')
# airBaltic: lime with navy swooshes and a dot
A('air-baltic-1',rect('#CDDA32'),'<path d="M40 340 C150 280 270 300 440 400 L440 462 L40 462Z" fill="#152649"/><path d="M40 300 C150 240 270 260 440 360" fill="none" stroke="#152649" stroke-width="14"/><circle cx="196" cy="200" r="26" fill="#152649"/>',200,'airBaltic lime')
# air berlin: red swirl on white
A('air-berlin-1',rect('#fff'),'<path d="M170 390 C80 320 110 190 220 190 C310 190 336 270 292 318 C262 346 214 334 214 296 C214 270 244 262 258 276" fill="none" stroke="#F72323" stroke-width="40" stroke-linecap="round"/>',210,'Air Berlin swirl')
# air canada rouge / tango
A('air-canada-rouge-1',rect('#EF0909'),acRing('#fff'),205,'Air Canada Rouge')
A('air-canada-tango-1',rect('#2A1361'),acRing('#C478CD'),205,'Air Canada Tango')
# air china: red double curl on white
A('air-china-1',rect('#fff'),'<g fill="none" stroke="#E60012" stroke-width="30" stroke-linecap="round"><path d="M120 330 C110 240 190 190 250 230 C290 258 270 320 222 316 C196 312 192 280 214 270"/><path d="M130 392 C200 400 300 380 330 300"/></g><path d="M300 190 C320 170 340 176 350 196 C330 192 312 196 300 190Z" fill="#E60012"/>',225,'Air China curl')
# air dolomiti: teal with two white diamonds
A('air-dolomiti-1',rect('#008E8F'),'<g fill="#fff"><path d="M110 282 L170 238 L232 282 L170 326Z"/><path d="M240 250 L300 206 L356 250 L300 294Z"/><path d="M240 318 L300 274 L356 318 L300 362Z"/></g>',233,'Air Dolomiti diamonds')
# air france: slanted navy / white / red bands
A('air-france-1',rect('#fff')+dband(-20,16,'#002C56')+dband(26,50,'#002C56')+dband(60,76,'#002C56')+dband(-70,-30,'#F20102')+dband(-104,-84,'#F20102'),'',205,'Air France bands')
# air india: red with an arch window and a spoked wheel
spokes=''.join(f'<path d="M205 290 L{205+60*math.cos(math.radians(a)):.1f} {290+60*math.sin(math.radians(a)):.1f}" />' for a in range(0,360,30))
A('air-india-1',rect('#F50026'),f'<path d="M110 400 L110 270 A95 95 0 0 1 300 270 L300 400Z" fill="#fff"/><path d="M142 400 L142 272 A63 63 0 0 1 268 272 L268 400Z" fill="#71357B"/><g stroke="#F50026" stroke-width="4">{spokes}</g>'+ring(205,290,60,5,'#F50026'),205,'Air India arch')
# air inuit: orange with a white bird
A('air-inuit-1',rect('#F1471D'),'<path d="M110 346 C130 280 190 232 262 236 C286 238 300 252 304 270 L338 282 L304 292 C298 330 250 372 180 376 L210 392 C160 400 120 380 110 346Z" fill="#fff"/><circle cx="278" cy="258" r="7" fill="#F1471D"/>',215,'Air Inuit bird')
# air new zealand: black with a white koru
A('air-new-zealand-1',rect('#2D2D2D'),'<path d="M270 360 C150 400 100 270 180 222 C250 190 310 260 262 302 C228 328 188 292 212 266" fill="none" stroke="#fff" stroke-width="26" stroke-linecap="round"/><circle cx="214" cy="268" r="17" fill="#fff"/>',200,'Air New Zealand koru')
# air north: orange with a compass star
cs=''.join(f'<path d="M205 280 L{205+88*math.cos(math.radians(a)):.1f} {280+88*math.sin(math.radians(a)):.1f} L{205+16*math.cos(math.radians(a+45)):.1f} {280+16*math.sin(math.radians(a+45)):.1f}Z" fill="#fff"/>' for a in range(-90,270,90))
A('air-north-1',rect('#FD5000'),ring(205,280,102,8,'#fff')+cs+star(205,280,56,18,4,-45),205,'Air North compass')
# air transat: sky blue with a white star
A('air-transat-1',rect('#00B3F0'),star(215,300,110,46,5,-72)+'<path d="M80 390 C150 350 250 350 330 400" fill="none" stroke="#fff" stroke-width="14" stroke-linecap="round"/>',215,'Air Transat star')
# airtran: teal with a white loop
A('airtran-airways-1',rect('#007A9C'),'<g fill="none" stroke="#fff" stroke-width="30" stroke-linecap="round"><ellipse cx="190" cy="300" rx="62" ry="78" transform="rotate(20 190 300)"/><path d="M258 214 C262 290 262 340 300 372"/></g>',215,'AirTran loop')
# alaska: navy, arctic hood with a fur ruff
ruff=''.join(f'<circle cx="{205+86*math.cos(math.radians(a)):.1f}" cy="{275+104*math.sin(math.radians(a)):.1f}" r="19" fill="#fff"/>' for a in range(0,360,24))
A('alaska-airlines-1',rect('#00416A'),ruff+'<ellipse cx="205" cy="275" rx="70" ry="88" fill="#46A8C6"/><ellipse cx="205" cy="288" rx="46" ry="60" fill="#E8F0F4"/><circle cx="188" cy="270" r="5" fill="#00416A"/><circle cx="224" cy="270" r="5" fill="#00416A"/><path d="M190 312 C200 322 212 322 222 312" fill="none" stroke="#00416A" stroke-width="5" stroke-linecap="round"/>',205,'Alaska arctic hood')
# allegiant: blue with an orange sun burst
sp=''.join(f'<path d="M110 450 L{110+300*math.cos(math.radians(a-3)):.0f} {450+300*math.sin(math.radians(a-3)):.0f} L{110+(210+60*(i%2))*math.cos(math.radians(a+3)):.0f} {450+(210+60*(i%2))*math.sin(math.radians(a+3)):.0f}Z" fill="{["#F58220","#FDB913"][i%2]}"/>' for i,a in enumerate(range(-90,-2,11)))
A('allegiant-1',rect('#01579B'),sp,205,'Allegiant sunburst')
# american: red, white and blue streaks
A('american-airlines-1',rect('#fff')+dband(-130,-96,'#CA0C39')+dband(-90,-62,'#E9E9E9')+dband(-56,-18,'#CA0C39')+dband(-12,18,'#E9E9E9')+dband(24,60,'#0B3A74')+dband(66,86,'#CA0C39')+dband(92,112,'#0B3A74'),'',205,'American stripes')
# ana: blue with a cyan leading edge and a white chevron
A('ana-1',rect('#223F9A')+'<path d="M60 0 L90 0 L140 462 L100 462Z" fill="#00B3F0"/>','<path d="M110 200 L270 300 L110 400 L110 352 L196 300 L110 248Z" fill="#fff"/><path d="M200 200 L330 280 L330 330 L200 250Z" fill="#fff"/>',200,'ANA chevrons')
# austrian: red top, white middle, red band at the bottom, red arrow
A('austrian-airlines-1',rect('#fff'),'<path d="M0 0 L240 0 L170 190 L0 190Z" fill="#D7211B"/><rect y="394" width="514" height="68" fill="#D7211B"/><path d="M100 290 L258 262 L190 296 L258 304Z" fill="#D7211B"/>',200,'Austrian arrow')
# avelo: purple with yellow and turquoise strokes
A('avelo-1',rect('#4C12A1'),'<g fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="22"><path d="M110 170 L190 170 L150 330" stroke="#00C1D4"/><path d="M190 190 L270 190 L226 360" stroke="#FFCD00"/></g>',200,'Avelo strokes')
# avianca: red tones
A('avianca-1',rect('#FF6B6B')+'<path d="M40 462 L200 140 L514 462Z" fill="#FF4040"/>','',200,'Avianca red')
# bahamasair: white with a chain of coloured dots
A('bahamasair-1',rect('#fff'),dots([(150,230,16,'#F2A93B'),(185,262,13,'#AD4565'),(214,298,15,'#74A2BA'),(238,330,12,'#6AA84F'),(168,300,9,'#AD4565'),(260,278,10,'#F2A93B'),(278,350,13,'#74A2BA'),(226,376,9,'#AD4565'),(132,272,8,'#6AA84F')],'#000'),205,'Bahamasair dots')
# bangkok airways: white with a blue and red swoosh
A('bangkok-airways-1',rect('#fff'),'<path d="M118 190 C190 230 290 270 330 372 C270 330 180 290 118 190Z" fill="#2A4BA0"/><path d="M150 214 C220 262 280 300 300 380 C260 330 190 288 150 214Z" fill="#ED1C24"/><path d="M130 200 C196 250 250 300 270 392" fill="none" stroke="#B49142" stroke-width="6"/>',215,'Bangkok Airways flame')
# bearskin: paw print
A('bearskin-airlines-1',rect('#fff'),'<ellipse cx="200" cy="320" rx="52" ry="44" fill="#F1551A"/><g fill="#F1551A"><ellipse cx="140" cy="256" rx="17" ry="24" transform="rotate(-24 140 256)"/><ellipse cx="180" cy="228" rx="17" ry="25" transform="rotate(-8 180 228)"/><ellipse cx="226" cy="228" rx="17" ry="25" transform="rotate(8 226 228)"/><ellipse cx="266" cy="256" rx="17" ry="24" transform="rotate(24 266 256)"/></g>',203,'Bearskin paw')
# breeze: blue with a pale wedge
A('breeze-1',rect('#445CC1'),'<path d="M60 462 C180 300 330 330 514 462Z" fill="#E9F4FF"/>',200,'Breeze wedge')
# british airways: red, white and navy waving bands
bw=lambda y,col,h: f'<path d="M40 {y} C150 {y-50} 250 {y+40} 480 {y-30} L480 {y-30+h} C250 {y+40+h} 150 {y-50+h} 40 {y+h}Z" fill="{col}"/>'
A('british-airways-1',rect('#fff'),bw(130,'#E9273C',50)+bw(220,'#003781',70)+bw(320,'#E9273C',50),205,'British Airways ribbons')
# bmi: blue with a pale X lattice
A('british-midlands-international-1',rect('#2E8FDC'),'<g stroke="#E6F3FF" stroke-width="10" opacity=".85"><path d="M90 250 L330 462 M200 250 L440 462 M330 250 L90 462 M440 250 L200 462"/></g><path d="M0 330 L514 330 L514 462 L0 462Z" fill="#E6F3FF" opacity=".25"/>',205,'bmi lattice')
# brussels airlines: white with red and grey dots
A('brussels-airlines-1',rect('#fff'),dots([(120,200,18,'#FF2C2C'),(180,180,12,'#FF2C2C'),(150,250,22,'#FF2C2C'),(225,230,14,'#FF2C2C'),(110,305,16,'#FF2C2C'),(190,310,19,'#FF2C2C'),(260,300,11,'#FF2C2C'),(150,375,18,'#A8A8A8'),(215,380,18,'#A8A8A8'),(285,372,18,'#A8A8A8')],''),205,'Brussels Airlines dots')
# calm air: navy with gold concentric arcs
A('calm-air-1',rect('#001140'),'<g fill="none" stroke="#F9B524" stroke-width="9"><ellipse cx="200" cy="290" rx="100" ry="64"/><ellipse cx="200" cy="290" rx="70" ry="44"/><ellipse cx="200" cy="290" rx="40" ry="24"/></g>',200,'Calm Air rings')
# cambodia airways: white with blue spirals
A('cambodia-airways-1',rect('#fff'),'<g fill="none" stroke="#003BA8" stroke-width="22" stroke-linecap="round"><path d="M130 220 C120 160 210 150 220 210 C226 250 180 262 172 232"/><path d="M90 330 C170 300 230 360 300 320 C340 296 350 340 322 356"/><path d="M110 410 C190 380 260 420 330 394"/></g>',215,'Cambodia Airways spirals')
# canada 3000: white with a red and a gold swoosh at the bottom
A('canada-3000-1',rect('#fff'),'<path d="M60 380 C160 330 300 350 440 440 L440 462 L60 462Z" fill="#DAB428"/><path d="M60 418 C170 380 290 396 440 462 L60 462Z" fill="#D62B31"/><path d="M110 200 C170 180 250 186 320 214" fill="none" stroke="#D62B31" stroke-width="16" stroke-linecap="round"/>',200,'Canada 3000 swooshes')
# canada jetlines: sky blue with a white plane in a ring
pl='<g fill="#fff"><path d="M196 150 L214 150 L222 262 L300 310 L300 330 L222 304 L216 360 L244 380 L244 394 L205 384 L166 394 L166 380 L194 360 L188 304 L110 330 L110 310 L188 262Z"/></g>'
A('canada-jetlines-1',rect('#5DD8F8'),'<g transform="rotate(35 205 270)">'+pl+'</g>',205,'Canada Jetlines plane')
# canadian airlines: red chevron over grey and navy bands
A('canadian-airlines-1',rect('#C0C0C0')+'<rect y="400" width="514" height="62" fill="#08226A"/><rect y="0" width="514" height="130" fill="#08226A"/><g stroke="#08226A" stroke-width="3"><path d="M0 200H514M0 240H514M0 280H514M0 320H514M0 360H514"/></g>','<path d="M110 150 L200 150 L290 280 L200 400 L110 400 L200 280Z" fill="#E32D2D"/>',200,'Canadian Airlines chevron')
# canadian north: crimson with a white faceted shape
A('canadian-north-1',rect('#CE1942'),'<path d="M120 200 L170 200 L170 262 L260 200 L320 200 L220 282 L300 392 L240 392 L170 300 L170 392 L120 392Z" fill="#fff"/><path d="M0 250 L514 250" stroke="#981432" stroke-width="10"/>',215,'Canadian North angular mark')
# canjet: blue with a white diagonal and a red leaf
A('canjet-1',rect('#1B60C7')+dband(-60,-8,'#fff'),leaf(120,300,.7,'#ED1C2E')+'<path d="M180 150 L330 330" stroke="#fff" stroke-width="0"/>',200,'CanJet band and leaf')
# cape air: blue with a white gull, and the rainbow version
A('cape-air-1',rect('#1F4FA2'),gull('#fff'),200,'Cape Air gull')
A('cape-air-2',''.join(f'<rect y="{i*66}" width="514" height="66" fill="{c}"/>' for i,c in enumerate(['#EE3B4C','#F58B3F','#FFE91F','#3AA52E','#2B54A7','#1F4FA2','#1F4FA2'])),gull('#fff'),200,'Cape Air rainbow and gull')
def fit(k,sc=1,dx=0,dy=0):
    bg,logo,lx,label,keep=DESIGNS[k]; DESIGNS[k]=(bg,f'<g transform="translate({205+dx} {290+dy}) scale({sc}) translate(-205 -290)">{logo}</g>',lx,label,keep)
fit('bahamasair-1',1.7,0,-10); fit('bangkok-airways-1',1.5,-10,10); fit('air-dolomiti-1',1,-40,0); fit('bearskin-airlines-1',1.2); fit('aeroitalia-1',1)
