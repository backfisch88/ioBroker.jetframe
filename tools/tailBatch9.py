from tailLib import *
import math
def A(k,bg,logo,lx,label,keep=False): add(k,bg,logo,lx,'JetFrame own tail artwork: '+label,keep)
def G(fill,*b): return f'<g fill="{fill}">'+''.join(b)+'</g>'
# Croatia: red/white check, own grid (tilted, uneven) instead of the national pattern
chk=''.join(f'<rect x="{x}" y="{y}" width="64" height="64" fill="#D8232A"/>' for r,y in enumerate(range(-40,520,64)) for c,x in enumerate(range(-30,560,64)) if (r+c)%2==0)
A('croatia-1',rect('#fff')+f'<g transform="rotate(-9 257 231)">{chk}</g>','',205,'Croatia check fin')
# EgyptAir: deep blue fin, own geometric falcon head
A('egyptair-1',rect('#14377D')+'<path d="M0 462 L0 380 C120 350 260 380 420 462Z" fill="#0E2A63"/>','<path d="M130 330 L186 250 L226 232 L262 246 L290 282 L262 276 L246 300 L214 296 L200 340Z" fill="#fff"/><circle cx="238" cy="262" r="7" fill="#14377D"/><path d="M150 372 L300 332 L262 388Z" fill="#E0B14E"/>',210,'EgyptAir blue fin, falcon head')
# Icelandair: midnight blue fin, boreal arcs
A('icelandair-1',rect('#0B1B3D'),''.join(f'<path d="M80 {y} C170 {y-60} 250 {y+30} 380 {y-40}" fill="none" stroke="{c}" stroke-width="16" stroke-linecap="round"/>' for y,c in ((300,'#00B2A9'),(335,'#5FD3C0'),(370,'#9BE8D2'))),210,'Icelandair boreal arcs')
# Air Serbia: blue fin, red foot, own twin-headed bird from chevrons
A('air-serbia-1',rect('#1B3F8F')+'<path d="M0 462 L0 400 L460 462Z" fill="#C6363C"/>','<path d="M205 330 L205 250 M205 270 L150 236 M205 270 L260 236 M205 296 L140 280 M205 296 L270 280" fill="none" stroke="#fff" stroke-width="13" stroke-linecap="round"/><circle cx="172" cy="226" r="14" fill="#fff"/><circle cx="238" cy="226" r="14" fill="#fff"/>',205,'Air Serbia bird')
# Gulf Air: white fin, gold falcon wing blades
# MEA: white fin, own cedar from stacked chevrons, red base
A('mea-1',rect('#fff')+'<path d="M0 462 L0 400 L460 462Z" fill="#C8102E"/>','<g fill="#0B7D3B"><path d="M205 200 L240 262 L170 262Z"/><path d="M205 236 L256 308 L154 308Z"/><path d="M205 276 L272 352 L138 352Z"/></g><rect x="199" y="352" width="12" height="36" fill="#6B4A2B"/>',205,'MEA cedar')
# Oman Air: teal fin, gold dagger-crescent
A('oman-air-1',rect('#0F6B73'),'<path d="M130 340 C140 270 200 226 290 232 C240 252 210 290 208 340Z" fill="#CBA24B"/><path d="M150 372 L300 372" stroke="#CBA24B" stroke-width="10" stroke-linecap="round"/>',215,'Oman Air gold crescent')
# Royal Jordanian: charcoal fin, own crown
A('royal-jordanian-1',rect('#3A3D42')+'<path d="M0 462 L0 410 L440 462Z" fill="#B3262E"/>','<path d="M140 340 L150 262 L180 304 L205 250 L230 304 L260 262 L270 340Z" fill="#D8B35A"/><rect x="140" y="346" width="130" height="16" fill="#D8B35A"/>',205,'Royal Jordanian crown')
# Asiana: pale fin with soft colour bands
# China Airlines: blue fin, own five-petal blossom
# LATAM: coral fin, own sweep
# SriLankan: navy fin, own feather fan red/orange/green
A('srilankan-1',rect('#1B2D6B'),G('#D8232A',blade((150,420),(330,180),20,24))+G('#F08A1D',blade((180,420),(380,230),18,22))+G('#2E9B4F',blade((215,420),(420,290),16,20)),215,'SriLankan feather fan')
# plain-colour fins with simple mark for the rest
A('bulgaria-air-1',rect('#fff')+'<rect y="140" width="514" height="90" fill="#00966E"/><rect y="230" width="514" height="90" fill="#D62612"/>','',205,'Bulgaria Air tricolour')
A('air-algerie-1',rect('#fff')+'<path d="M0 462 L0 300 C120 290 260 350 420 462Z" fill="#D21034"/><path d="M0 462 L0 360 C120 350 230 400 340 462Z" fill="#00763C"/>','<path d="M160 300 L180 220 L205 280 L230 220 L250 300 C250 330 230 345 205 345 C180 345 160 330 160 300Z" fill="#D21034"/>',205,'Air Algerie fox')
A('air-cairo-1',rect('#F4C20D'),'<circle cx="215" cy="290" r="64" fill="#1B3F8F"/><path d="M180 300 C196 260 232 260 250 300" fill="none" stroke="#F4C20D" stroke-width="12"/>',215,'Air Cairo sun')
A('tarom-1',rect('#1B3F8F')+'<path d="M0 462 L0 410 L440 462Z" fill="#E3B04A"/>','<path d="M140 340 L205 250 L270 340 M160 360 L205 300 L250 360" fill="none" stroke="#fff" stroke-width="13" stroke-linejoin="round" stroke-linecap="round"/>',205,'TAROM bird chevron')
A('uzbekistan-1',rect('#1B4F9C')+'<path d="M0 462 L0 400 L460 462Z" fill="#fff"/>','<circle cx="205" cy="290" r="54" fill="none" stroke="#E3B04A" stroke-width="12"/>',205,'Uzbekistan ring')
A('turkmenistan-1',rect('#0F5B46')+'<path d="M0 462 L0 400 L460 462Z" fill="#E3B04A"/>','',205,'Turkmenistan green fin')
A('skyup-1',rect('#F4C20D')+'<path d="M0 462 L0 400 L460 462Z" fill="#1B3F8F"/>','',205,'SkyUp yellow fin')
A('sky-express-1',rect('#F36F21')+'<path d="M0 462 L0 400 L460 462Z" fill="#1B3F8F"/>','',205,'SKY express orange fin')
A('sata-1',rect('#1B3F8F')+'<path d="M0 462 L0 400 L460 462Z" fill="#C8102E"/>','<circle cx="205" cy="290" r="48" fill="#fff"/>',205,'SATA fin')
A('nile-air-1',rect('#12508C'),'<path d="M130 340 C170 260 250 240 320 250 C260 270 220 300 210 340Z" fill="#F4C20D"/>',215,'Nile Air fin')
A('freebird-1',rect('#E5112A'),'<path d="M130 330 C170 260 240 240 300 252" fill="none" stroke="#fff" stroke-width="16" stroke-linecap="round"/>',215,'Freebird fin')
A('corendon-1',rect('#D81E28'),'<circle cx="215" cy="290" r="50" fill="#fff"/>',215,'Corendon fin')
A('miat-1',rect('#12508C')+'<path d="M0 462 L0 410 L440 462Z" fill="#E3B04A"/>','<path d="M205 330 L205 240 M170 270 L205 240 L240 270" fill="none" stroke="#E3B04A" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/>',205,'MIAT fin')
A('plain-navy-1',rect('#12306B'),'',205,'generic navy fin')
A('plain-teal-1',rect('#0F7A8A'),'',205,'generic teal fin')
A('plain-red-1',rect('#C8102E'),'',205,'generic red fin')


stripe=lambda a,th,col,s=0.4: f'<path d="M-20 {a} L540 {a+s*560:.0f} L540 {a+s*560+th:.0f} L-20 {a+th}Z" fill="{col}"/>'
# Asiana: own colour bands parallel to the leading edge (taupe / yellow / red) over a violet root
A('asiana-1',rect('#B8A99A')+dband(-120,0,'#F3B52E')+dband(0,140,'#D8344A')+'<path d="M0 462 L0 396 C140 380 300 410 470 462Z" fill="#43408F"/>','',205,'Asiana colour bands')
# LATAM: indigo fin with two coral diagonal stripes (own angle)
A('latam-1',rect('#2B0E8C')+stripe(28,44,'#E7336B')+stripe(150,46,'#E7336B')+stripe(24,6,'#C9CDD8')+stripe(146,6,'#C9CDD8'),'',210,'LATAM indigo fin, coral stripes')
# China Airlines: lavender fin, own plum blossom (rounder petals, ring of dots)
A('china-airlines-1','<defs><linearGradient id="calg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#B9B2DE"/></linearGradient></defs><rect width="514" height="462" fill="url(#calg)"/>',''.join(f'<ellipse cx="228" cy="262" rx="30" ry="40" fill="#E4487F" transform="rotate({a} 228 300)"/>' for a in (0,72,144,216,288))+'<circle cx="228" cy="300" r="22" fill="#B02D5C"/>'+''.join(f'<circle cx="{228+34*math.cos(math.radians(a)):.0f}" cy="{300+34*math.sin(math.radians(a)):.0f}" r="4" fill="#fff"/>' for a in range(0,360,45)),228,'China Airlines blossom fin')
# Gulf Air: white fin with a large gold falcon wing (fan of feathers)
A('gulf-air-1',rect('#fff'),G('#C2A25F',blade((130,440),(300,40),30,34),blade((160,440),(372,90),28,32))+G('#D9BE85',blade((195,440),(430,150),26,30),blade((235,440),(476,235),24,26))+G('#8E6F34',blade((275,440),(496,320),22,22),blade((100,440),(260,70),22,26)),215,'Gulf Air gold falcon')

# ---- wave 7: corrections from PlaneSlate side views (own artwork, no copied logos) ----
import random
A('air-arabia-1',rect('#fff'),G('#D9242C',blade((150,440),(420,40),34,40),blade((235,440),(480,170),20,30)),215,'Air Arabia red swoosh')
A('kuwait-airways-1',rect('#fff')+dband(70,125,'#10296B')+dband(30,70,'#2B7BD0')+dband(5,30,'#9CC8F0'),'',205,'Kuwait Airways blue bands')
sq=''
for r in range(8):
    for c in range(9):
        x,y=40+c*52,20+r*52
        if (r*7+c*3)%5 in (0,1): sq+=f'<rect x="{x}" y="{y}" width="40" height="40" fill="#D8232A"/>'
        elif (r*5+c*2)%7==0: sq+=f'<rect x="{x+8}" y="{y+8}" width="26" height="26" fill="#1F4FA0"/>'
A('croatia-1',rect('#fff')+sq,'',205,'Croatia scattered squares')
A('icelandair-1',rect('#fff'),''.join(f'<path d="M90 {y} C170 {y-60} 260 {y+30} 390 {y-40}" fill="none" stroke="#12296B" stroke-width="15" stroke-linecap="round"/>' for y in (300,336,372)),210,'Icelandair navy waves')
A('mea-1',rect('#fff')+'<path d="M0 0 H514 V70 H0Z" fill="#C8102E"/><path d="M0 462 L0 400 L460 462Z" fill="#C8102E"/>','<g fill="#0B7D3B"><path d="M205 200 L240 262 L170 262Z"/><path d="M205 236 L256 308 L154 308Z"/><path d="M205 276 L272 352 L138 352Z"/></g><rect x="199" y="352" width="12" height="36" fill="#6B4A2B"/>',205,'MEA cedar')
A('royal-jordanian-1',rect('#3B4044')+'<path d="M0 0 H514 V26 H0Z" fill="#B3262E"/><path d="M0 440 C140 400 300 400 470 430" fill="none" stroke="#D8B35A" stroke-width="4"/>','<path d="M140 340 L150 262 L180 304 L205 250 L230 304 L260 262 L270 340Z" fill="#D8B35A"/><rect x="140" y="346" width="130" height="16" fill="#D8B35A"/>',205,'Royal Jordanian crown')
A('srilankan-1',rect('#fff'),G('#C8102E',blade((110,440),(330,90),26,30))+G('#F08A1D',blade((170,440),(400,170),24,28))+G('#2E9B4F',blade((230,440),(450,260),22,26)),215,'SriLankan swoosh')
A('bulgaria-air-1',rect('#fff')+stripe(120,70,'#00966E',0.12)+stripe(190,70,'#D62612',0.12),'',205,'Bulgaria Air swept tricolour')
A('air-algerie-1',rect('#fff')+'<path d="M0 462 L0 420 L430 462Z" fill="#D21034"/>','<circle cx="215" cy="290" r="62" fill="#D21034"/><path d="M175 290 L255 290 M235 268 L255 290 L235 312" stroke="#fff" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',215,'Air Algerie red disc')
A('tarom-1',rect('#142C5E'),'<path d="M110 390 C160 310 250 258 350 256" fill="none" stroke="#fff" stroke-width="15" stroke-linecap="round"/><path d="M140 420 C190 350 270 306 360 306" fill="none" stroke="#fff" stroke-width="12" stroke-linecap="round"/>',215,'TAROM navy fin with arcs')
A('uzbekistan-1',rect('#52B8EA'),'<circle cx="215" cy="290" r="58" fill="#F2D12E"/><circle cx="215" cy="290" r="58" fill="none" stroke="#2E9B3E" stroke-width="8"/><path d="M190 305 C200 268 238 262 250 292" fill="none" stroke="#2E9B3E" stroke-width="14" stroke-linecap="round"/>',215,'Uzbekistan blue fin')
A('turkmenistan-1',rect('#0F7A3C'),G('#fff',blade((170,390),(330,230),17,14),blade((200,410),(360,290),15,12)),215,'Turkmenistan green fin')
A('skyup-1',rect('#F26B21'),'<text transform="translate(150 432) rotate(-70)" font-family="Arial Black,Arial,sans-serif" font-weight="900" font-style="italic" font-size="54" fill="#fff">SkyUp</text>',205,'SkyUp orange fin',True)
A('sky-express-1',rect('#fff')+''.join(dband(-330+i*44,-330+i*44+21,'#D81B7C' if i%2==0 else '#2438B8') for i in range(10)),'',205,'SKY express stripes')
A('sata-1',rect('#142C5E'),'<path d="M120 330 L230 250 L260 330Z" fill="#6FB7E8"/><path d="M200 390 L300 280 L335 390Z" fill="#A9D7F2"/>',215,'SATA navy fin')
A('freebird-1',rect('#F9C80E'),'<path d="M150 340 C170 270 240 240 300 262 C250 262 210 290 200 340Z" fill="#fff" opacity=".92"/>',215,'Freebird yellow fin')
A('corendon-1',rect('#fff'),'<text transform="translate(170 440) rotate(-70)" font-family="Arial Black,Arial,sans-serif" font-weight="900" font-size="50" fill="#D81E28">corendon</text>'+star(235,320,34,14,5,-90,'#D81E28'),205,'Corendon white fin',True)
A('miat-1',rect('#1F3C94'),'<circle cx="215" cy="285" r="58" fill="#E8B13A"/><path d="M190 300 C200 255 245 250 262 276 C240 270 222 284 214 308Z" fill="#1F3C94"/>',215,'MIAT blue fin')
A('egyptair-1',rect('#14377D')+''.join(f'<path d="M{50+i*20} 400 C{140+i*10} {260+i*12} 300 {200+i*10} 470 {220+i*14}" fill="none" stroke="{c}" stroke-width="15"/>' for i,c in ((0,'#2F7FD0'),(1,'#4C97DE'),(2,'#7DB6EA'))),'<path d="M130 330 L186 250 L226 232 L262 246 L290 282 L262 276 L246 300 L214 296 L200 340Z" fill="#fff"/><circle cx="238" cy="262" r="7" fill="#14377D"/>',210,'EgyptAir blue fin, falcon head')
A('air-serbia-1',rect('#122A66')+'<path d="M0 0 H514 V160 L0 90Z" fill="#D5232F"/>','<path d="M205 245 L235 285 L205 325 L175 285Z M150 262 L172 285 L150 308 L128 285Z M260 262 L282 285 L260 308 L238 285Z" fill="#fff"/>',205,'Air Serbia ornament')
A('vietnam-airlines-1',rect('#0F6FA3'),''.join(f'<ellipse cx="205" cy="248" rx="22" ry="58" fill="#E3B04A" transform="rotate({a} 205 300)"/>' for a in (0,60,120,180,240,300))+'<circle cx="205" cy="300" r="20" fill="#E3B04A"/>',205,'Vietnam Airlines lotus')
A('air-europa-1',rect('#2E90E0'),'<text x="125" y="345" font-size="130" font-family="Arial,Helvetica,sans-serif" font-style="italic" font-weight="700" fill="#fff">ae</text>',205,'Air Europa fin',True)
