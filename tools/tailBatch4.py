from tailLib import *
def A(k,bg,logo,lx,label,keep=False): add(k,bg,logo,lx,'JetFrame own tail artwork: '+label,keep)
# cathay: teal with a white brush wing
A('cathay-pacific-1',rect('#005D63'),'<path d="M80 150 C170 200 280 260 370 392 C300 360 240 366 160 392 C210 350 260 330 300 326 C220 290 140 220 80 150Z" fill="#fff"/>',215,'Cathay Pacific brush wing')
# cebu: yellow with a white swoosh
A('cebu-pacific-1',rect('#FFD600'),'<path d="M70 200 C180 240 320 300 400 440 C300 340 190 290 70 262Z" fill="#fff"/><path d="M110 200 C230 250 330 330 380 440 L330 440 C290 360 210 290 110 250Z" fill="#E0A800" opacity=".6"/>',215,'Cebu Pacific swoosh')
# china eastern: white, red swallow with a blue tail
A('china-eastern-1',rect('#fff'),'<path d="M90 300 C140 250 240 232 330 256 C280 262 232 290 216 340 C190 300 140 290 90 300Z" fill="#DF0011"/><path d="M80 292 C110 262 170 252 220 262 C160 268 120 282 80 292Z" fill="#1B1D80"/>',210,'China Eastern swallow')
# citilink: green with lime and light-green diagonal leaves
A('citilink-1',rect('#0C803D')+dband(-100,-40,'#54B149')+dband(-30,10,'#CDD745')+dband(30,66,'#54B149'),'',205,'Citilink leaves')
# condor: four vertical bands
for i,c in enumerate(['#0D70B1','#CDAE81','#3AB788','#F7515B','#EEA932'],1):
    A(f'condor-{i}',rect('#fff')+f'<rect x="0" width="128" height="462" fill="{c}"/><rect x="256" width="128" height="462" fill="{c}"/>','',205,f'Condor stripes {i}')
# contour: blue with a pale blue fin and a ring
A('contour-1',rect('#082C88')+'<path d="M80 462 C120 300 200 200 300 150 C330 250 360 380 440 462Z" fill="#8BC9EC"/>',ring(220,330,52,16,'#005EB8')+'<circle cx="220" cy="330" r="18" fill="#fff"/><path d="M110 332 L330 332" stroke="#fff" stroke-width="8"/>',220,'Contour rings')
# cp air: orange with a white and red arrow
A('cp-air-1',rect('#FF5F15'),'<path d="M110 190 L320 300 L110 410Z" fill="#fff"/><path d="M110 240 L230 300 L110 360Z" fill="#F81D00"/>',210,'CP Air arrow')
# delta: red and dark red facets over navy
A('delta-1',rect('#2B356F'),'<path d="M60 150 L190 160 L300 300 L180 462 L60 462Z" fill="#E31837"/><path d="M190 160 L300 300 L180 462 L170 300Z" fill="#9A0F2E"/>',210,'Delta facets')
# discover: horizon bands
A('discover-1',rect('#8BB6E3')+'<rect y="250" width="514" height="212" fill="#3B80B9"/><rect y="370" width="514" height="92" fill="#104C88"/>','<circle cx="190" cy="290" r="96" fill="#fff" opacity=".35"/>',200,'Discover horizon')
# drukair: yellow over orange with a white serpent
A('drukair-1',rect('#FFC400')+'<path d="M0 300 L514 200 L514 462 L0 462Z" fill="#F4621D"/>','<path d="M110 340 C150 250 230 330 260 270 C280 230 240 214 232 244" fill="none" stroke="#fff" stroke-width="16" stroke-linecap="round"/><circle cx="226" cy="232" r="14" fill="#fff"/>',200,'Drukair serpent')
# edelweiss
pet=''.join(f'<ellipse transform="translate(200 290) rotate({a}) translate(0 -52)" rx="15" ry="38" fill="#fff"/>' for a in range(0,360,30))
A('edelweiss-1',rect('#EB0028'),pet+'<circle cx="200" cy="290" r="26" fill="#FFC500"/>',200,'Edelweiss flower')
# el al: white with blue bands and a six-pointed star
A('el-al-airways-1',rect('#fff'),'<path d="M0 120 L514 200 L514 232 L0 160Z" fill="#2B5FBF"/><path d="M0 380 L514 440 L514 462 L0 462Z" fill="#2B5FBF"/>'+star(200,290,70,40,6,-90,'#2B5FBF')+star(200,290,56,32,6,-90,'#fff'),200,'El Al star')
# ethiopian: curved green, yellow, red blades
A('ethiopian-airlines-1',rect('#fff'),'<path d="M90 100 C160 180 300 300 440 340 C340 330 200 290 90 160Z" fill="#5F8F3C"/><path d="M80 200 C160 260 280 340 400 380 C300 380 180 330 80 260Z" fill="#FFC92D"/><path d="M100 320 C180 350 280 380 360 420 C270 420 170 390 100 360Z" fill="#C52528"/>',205,'Ethiopian curves')
# eurowings: white, light blue, plum and magenta bands
A('eurowings-1',rect('#fff')+'<path d="M60 0 L300 0 L420 160 C300 130 160 100 60 120Z" fill="#77D3F0"/><path d="M60 210 C190 220 300 280 400 430 L120 462 L90 330Z" fill="#7A1048"/><path d="M150 462 L330 462 C300 420 250 380 190 350Z" fill="#CF2A8B"/>','',205,'Eurowings bands')
# fiji: brown with a cream wheel and a pattern strip
sp=''.join(f'<path d="M200 300 L{200+66*math.cos(math.radians(a)):.1f} {300+66*math.sin(math.radians(a)):.1f}" />' for a in range(0,360,15))
A('fiji-airways-1',rect('#944721')+''.join(f'<rect x="{x}" y="{y}" width="26" height="26" fill="#2C1C14"/>' for x in range(0,520,52) for y in (0,))+''.join(f'<rect x="{x+26}" y="26" width="26" height="26" fill="#2C1C14"/>' for x in range(0,520,52)),f'<g stroke="#F5E6D3" stroke-width="8" stroke-linecap="round">{sp}</g>'+ring(200,300,80,10,'#F5E6D3')+'<circle cx="200" cy="300" r="22" fill="#F5E6D3"/>',200,'Fiji wheel and pattern')
# finnair: white with two navy swoosh bars
A('finnair-1',rect('#fff'),'<path d="M90 280 C170 250 280 270 340 340 L250 338 C200 300 150 292 90 310Z" fill="#00083E"/><path d="M130 330 C190 320 250 350 290 400 L240 400 C200 366 170 352 130 352Z" fill="#00083E"/>',215,'Finnair swooshes')
# firefly: orange with swirling lines
A('firefly-1',rect('#F79515'),'<g fill="none" stroke="#F06519" stroke-width="16" stroke-linecap="round"><path d="M70 150 C200 220 280 300 330 440"/><path d="M110 120 C260 220 340 320 400 430"/><path d="M60 330 C140 300 230 330 300 400"/></g>',205,'Firefly swirls')
# flair: black with a light green half disc
A('flair-1',rect('#1C1C1C'),'<path d="M80 462 A130 130 0 0 1 340 462Z" fill="#A8FB96"/>',205,'Flair half disc')
# flyone
A('flyone-1',rect('#fff'),'<path d="M100 420 C90 330 130 250 220 190 L215 240 L330 250 C240 280 190 330 190 420Z" fill="#224099"/>',210,'Flyone arrow')
A('flyone-2',rect('#224099')+'<path d="M0 462 L0 330 L260 462Z" fill="#0094D9"/>','<path d="M70 220 L360 440" stroke="#fff" stroke-width="40"/>',205,'Flyone band')
# french bee: sky blue with four petals
pt=''.join(f'<ellipse transform="translate(200 290) rotate({a}) translate(0 -46)" rx="26" ry="50" fill="{c}"/>' for a,c in [(-20,'#fff'),(70,'#0C51A0'),(160,'#fff'),(250,'#0C51A0')])
A('french-bee-1',rect('#00ADE9'),pt,200,'French bee petals')
# frontier: green with three white parallelogram bars
A('frontier-1',rect('#288067'),''.join(f'<path d="M{x} {y} L{x+150} {y} L{x+130} {y+34} L{x-20} {y+34}Z" fill="#fff"/>' for x,y in [(140,230),(120,278),(100,326)]),210,'Frontier bars')
# grupo taca: indigo with gold lines
A('grupo-taca-1',rect('#2D346F'),''.join(f'<path d="M{110-i*2} {260+i*14} L{330-i*6} {250+i*14}" stroke="#DAA30C" stroke-width="5"/>' for i in range(6)),215,'Grupo TACA lines')
# harbour air
hb=lambda c:f'<path d="M110 360 L170 230 L200 230 L170 296 L240 296 L270 230 L300 230 L240 360 L210 360 L226 326 L156 326 L140 360Z" fill="{c}"/>'
A('harbour-air-1',rect('#002E66'),'<path d="M100 370 L168 220 L204 220 L148 346Z" fill="#FFDB00"/><path d="M180 370 L248 220 L284 220 L228 346Z" fill="#FFDB00"/><rect x="140" y="278" width="150" height="26" fill="#FFDB00" transform="skewX(-20) translate(100 0)"/>',205,'Harbour Air bars')
A('harbour-air-2',rect('#EA0F04'),'<path d="M100 370 L168 220 L204 220 L148 346Z" fill="#fff"/><path d="M180 370 L248 220 L284 220 L228 346Z" fill="#fff"/><rect x="140" y="278" width="150" height="26" fill="#fff" transform="skewX(-20) translate(100 0)"/>',205,'Harbour Air bars red')
# harmony airways: grey with yellow curved stripes
A('harmony-airways-1',rect('#A4B0BF'),'<g fill="none" stroke="#F5D33F" stroke-width="22" stroke-linecap="round"><path d="M60 230 C180 240 300 280 420 360"/><path d="M60 300 C180 310 290 350 400 430"/></g>',205,'Harmony Airways stripes')
# hawaiian: purple gradient with a hibiscus
hib=''.join(f'<path transform="translate(190 300) rotate({a})" d="M0 0 C-30 -20 -34 -68 0 -78 C34 -68 30 -20 0 0Z" fill="#EF3138"/>' for a in range(0,360,72))+'<g stroke="#FFD34D" stroke-width="3" stroke-linecap="round"><path d="M190 300 L230 250"/><circle cx="232" cy="246" r="4" fill="#FFD34D"/></g>'
A('hawaiian-airlines-1','<defs><linearGradient id="hg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#C4157E"/><stop offset="1" stop-color="#413691"/></linearGradient></defs><rect width="514" height="462" fill="url(#hg)"/>',hib,200,'Hawaiian hibiscus')
# helijet: white with crossed rotor blades and a navy body
A('helijet-1',rect('#fff'),'<g stroke="#1F3FA0" stroke-width="12" stroke-linecap="round"><path d="M110 170 L300 320"/><path d="M130 330 L330 190"/></g><path d="M150 380 L200 300 L290 310 L250 390Z" fill="#1F3FA0"/><circle cx="215" cy="250" r="10" fill="#1F3FA0"/>',215,'Helijet rotor')
# hisky: white, orange arc and a navy disc
A('hisky-1',rect('#fff'),'<path d="M60 130 C160 150 250 220 300 300 L300 140Z" fill="#F89923" opacity="0"/><path d="M40 160 C150 170 240 230 280 330 C230 290 140 250 40 250Z" fill="#F89923"/><circle cx="200" cy="400" r="90" fill="#133E67"/><circle cx="270" cy="330" r="9" fill="#F89923"/>',200,'Hisky disc')
# iberia: yellow, red and a white sweep
A('iberia-1',rect('#F6AF03'),'<path d="M60 220 C220 250 360 340 460 462 L60 462Z" fill="#DA162A"/><path d="M60 190 C230 230 380 330 480 462 L440 462 C340 350 200 270 60 232Z" fill="#fff"/>',200,'Iberia sweep')
# interjet: periwinkle with four white strokes and a navy bar
A('interjet-1',rect('#7D98CF'),'<g stroke="#fff" stroke-width="20" stroke-linecap="round"><path d="M200 230 L200 360"/><path d="M146 250 L254 340"/><path d="M146 340 L254 250"/></g><rect x="120" y="283" width="160" height="22" rx="11" fill="#121586"/>',200,'Interjet asterisk')
# ita airways: left tricolour bands and a blue field
ita=lambda c: rect(c)+lband(0,28,'#B70202')+lband(28,56,'#fff')+lband(56,84,'#00801A')
A('ita-airways-1',ita('#1AA4E4'),'<g fill="#fff" opacity=".45">'+''.join(f'<circle cx="{x}" cy="{y}" r="6"/>' for x in range(160,420,34) for y in range(120,440,34))+'</g>',200,'ITA tricolour band')
A('ita-airways-2',ita('#0F78E0'),'',200,'ITA tricolour band 2')
# japan airlines: white with a red disc and a white arc bird
A('japan-airlines-1',rect('#fff'),'<circle cx="205" cy="290" r="86" fill="#FF012B"/><path d="M150 330 C160 270 200 232 250 238 C230 252 220 270 222 290 C240 270 262 262 280 266 C250 290 230 330 200 346 C190 330 170 326 150 330Z" fill="#fff"/>',205,'Japan Airlines disc')
# jetblue
import random
def scales(cols,r=44,seed=1,bgc='#00205C'):
    random.seed(seed); o=rect(bgc)
    for j in range(0,12):
        for i in range(-1,8):
            x=i*2*r+(r if j%2 else 0); y=60+j*r*.9
            o+=f'<circle cx="{x}" cy="{y}" r="{r}" fill="{random.choice(cols)}"/>'
    return o
A('jetblue-1',scales(['#0033A1','#0083D4','#00B2E3','#8DC6E8','#00205C']),'',205,'JetBlue scales')
def facets(cols,seed=3,n=7,bgc='#0033A1'):
    random.seed(seed); pts=[(x*(514/n)+random.randint(-30,30),y*(462/n)+random.randint(-30,30)) for y in range(n+1) for x in range(n+1)]
    o=rect(bgc)
    for y in range(n):
        for x in range(n):
            a,b,c,d=pts[y*(n+1)+x],pts[y*(n+1)+x+1],pts[(y+1)*(n+1)+x],pts[(y+1)*(n+1)+x+1]
            for t in ((a,b,c),(b,d,c)):
                o+=f'<path d="M{" L".join(f"{p[0]:.0f} {p[1]:.0f}" for p in t)}Z" fill="{random.choice(cols)}"/>'
    return o
A('jetblue-10',facets(['#00205B','#0032A0','#0072CE','#6ABF4B','#0032A0']),'',205,'JetBlue facets')
