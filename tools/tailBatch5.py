from tailLib import *
import random
def A(k,bg,logo,lx,label,keep=False): add(k,bg,logo,lx,'JetFrame own tail artwork: '+label,keep)
def blobs(cols,bgc,seed,n=26,rmin=30,rmax=90,ring_=False):
    random.seed(seed); o=rect(bgc)
    for _ in range(n):
        x,y,r=random.randint(0,514),random.randint(0,462),random.randint(rmin,rmax); c=random.choice(cols)
        o+=f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>' if not ring_ or random.random()<.5 else f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{c}" stroke-width="8"/>'
    return o
A('jetblue-11',blobs(['#0083D4','#00B2E3','#8DC6E8','#0033A1'],'#0033A1',11),'',205,'JetBlue blobs')
A('jetblue-12',blobs(['#0083D4','#00B2E3','#8DC6E8','#fff'],'#0033A1',12,ring_=True),'',205,'JetBlue rings')
waves=''.join(f'<path d="M0 {y} C100 {y-60} 200 {y+60} 300 {y} S 450 {y-40} 560 {y-20} L560 {y+40} C450 {y+20} 380 {y+70} 300 {y+60} S100 {y+110} 0 {y+60}Z" fill="{c}"/>' for y,c in [(40,'#00B2E3'),(120,'#0083D4'),(200,'#8DC6E8'),(280,'#00B2E3'),(360,'#0083D4')])
A('jetblue-13',rect('#0033A1')+waves,'',205,'JetBlue waves')
plaid=''.join(f'<path d="M{x} 0 L{x-150} 462" stroke="{c}" stroke-width="{w}"/>' for x,c,w in [(100,'#00B2E3',10),(190,'#6ABF4B',5),(280,'#0083D4',12),(380,'#00B2E3',6),(470,'#6ABF4B',9)])+''.join(f'<path d="M0 {y} L514 {y+170}" stroke="{c}" stroke-width="{w}"/>' for y,c,w in [(60,'#00B2E3',9),(150,'#6ABF4B',5),(240,'#0083D4',11),(330,'#00B2E3',6)])
A('jetblue-14',rect('#00205C'),plaid,205,'JetBlue plaid')
st=''.join(f'<path d="M0 {y} L514 {y-150}" stroke="{c}" stroke-width="{w}"/>' for y,c,w in [(110,'#0083D4',26),(170,'#fff',5),(210,'#3A8DDE',22),(270,'#0033A1',30),(330,'#E65300',4),(360,'#0083D4',24),(420,'#fff',5)])
A('jetblue-2',rect('#00205C'),st,205,'JetBlue stripes')
random.seed(3); px=''.join(f'<rect x="{x}" y="{y}" width="6" height="6" fill="#3A8DDE" opacity="{random.choice([.9,.6,.3,.15])}"/>' for x in range(70,420,16) for y in range(10,440,16) if random.random()<.85)
A('jetblue-3',rect('#00205C'),px,205,'JetBlue pixels')
A('jetblue-4',blobs(['#0033A1','#3A8DDE','#00205C','#0083D4'],'#fff',4,n=14,rmin=40,rmax=95),'<circle cx="150" cy="120" r="28" fill="#0083D4"/>',205,'JetBlue discs')
A('jetblue-5',rect('#0083D4'),'<g fill="none" stroke="#fff" stroke-width="3" opacity=".8"><path d="M120 20 L240 462"/><path d="M180 20 L420 340 L514 330"/><path d="M80 400 L220 380 L330 400"/></g>',205,'JetBlue lines')
tiles=''.join(f'<rect x="{i*86}" y="{j*77}" width="86" height="77" fill="{random.choice(["#0033A1","#0083D4","#8DC6E8","#00205C","#fff"])}"/>' for i in range(7) for j in range(6))
random.seed(6)
A('jetblue-6',tiles,'<circle cx="190" cy="290" r="50" fill="#FFB400"/><path d="M120 400 L200 330 L280 400Z" fill="#E65300"/><circle cx="300" cy="170" r="30" fill="#6ABF4B"/>',205,'JetBlue tiles')
win=''.join(f'<rect x="{x}" y="{y}" width="14" height="30" fill="{random.choice(["#0083D4","#6ABF4B","#3A8DDE","#0033A1"])}"/>' for x in range(60,480,34) for y in range(30,440,48))
A('jetblue-7',rect('#00205C'),win,205,'JetBlue skyline')
sw=''.join(f'<path d="M0 {y} C140 {y-90} 260 {y+90} 520 {y-40}" fill="none" stroke="{c}" stroke-width="{w}"/>' for y,c,w in [(100,'#00B2E3',20),(170,'#0033A1',26),(250,'#00205C',24),(320,'#00B2E3',22),(400,'#0033A1',26)])
A('jetblue-8',rect('#0083D4'),sw,205,'JetBlue swooshes')
random.seed(9); mo=''.join(f'<rect x="{i*64}" y="{j*58}" width="{random.choice([64,128])}" height="58" fill="{random.choice(["#0083D4","#3A8DDE","#0033A1","#8DC6E8","#00205C"])}" stroke="#00205C" stroke-width="2"/>' for i in range(8) for j in range(8) if random.random()<.8)
A('jetblue-9',rect('#0033A1'),mo,205,'JetBlue mosaic')
# jetsgo smiley
A('jetsgo-1',rect('#fff'),'<circle cx="150" cy="320" r="100" fill="#6DB538"/><circle cx="120" cy="290" r="10" fill="#fff"/><path d="M90 340 C130 390 190 390 220 340" fill="none" stroke="#1E1E1E" stroke-width="10" stroke-linecap="round"/>',190,'Jetsgo smile')
# jetstar
jet=lambda bgc:rect(bgc)+'<path d="M40 150 L514 380 L514 462 L40 462Z" fill="#1E1E1E" opacity="0"/>'
A('jetstar-1',rect('#C0C0C0'),'<path d="M70 190 L360 400" stroke="#1E1E1E" stroke-width="46"/>'+star(300,230,58,24,5,-90,'#FE5815'),205,'Jetstar grey')
A('jetstar-2',rect('#FE5815'),'<path d="M70 190 L360 400" stroke="#1E1E1E" stroke-width="46"/>'+star(300,230,58,24,5,-90,'#fff'),205,'Jetstar orange')
# kenya airways
A('kenya-airways-1',rect('#FF1022')+'<path d="M80 462 C160 360 330 360 460 440 L460 462Z" fill="#04925F"/><path d="M60 40 C120 0 180 0 230 30 L100 60Z" fill="#2A2A2A"/>',ring(215,270,84,12,'#fff')+'<path d="M170 320 C190 270 220 230 270 220 C250 250 236 280 240 320Z" fill="#fff"/>',215,'Kenya Airways ring')
# km malta: red with a white Maltese cross
arm='M0 0 L-34 -46 L-20 -86 L0 -68 L20 -86 L34 -46Z'
cross=lambda cx,cy,k,col: ''.join(f'<path transform="translate({cx} {cy}) rotate({a}) scale({k})" d="{arm}" fill="{col}"/>' for a in (0,90,180,270))
A('km-malta-airlines-1',rect('#E72631'),cross(210,290,1.25,'#fff'),210,'KM Malta cross')
# lauda
A('lauda-1',rect('#fff')+dband(-110,-40,'#E61842')+'<path d="M0 462 L0 360 C160 350 300 380 440 462Z" fill="#E61842"/>','',205,'Lauda band')
# level
A('level-1',rect('#00B5E9')+'<path d="M0 330 L514 330 L514 462 L0 462Z" fill="#27AC39"/>','<path d="M110 250 L260 290 L110 330Z" fill="#fff"/><circle cx="310" cy="290" r="40" fill="none" stroke="#fff" stroke-width="12"/>',205,'Level bands')
# lion air: red lion mane
mane=''.join(f'<ellipse transform="translate(200 290) rotate({a}) translate(0 -88)" rx="20" ry="46" fill="#FF0000"/>' for a in range(0,360,26))
A('lion-air-1',rect('#fff'),mane+'<circle cx="200" cy="290" r="68" fill="#FF0000"/><circle cx="200" cy="290" r="44" fill="#fff"/><circle cx="184" cy="280" r="6" fill="#FF0000"/><circle cx="216" cy="280" r="6" fill="#FF0000"/>',200,'Lion Air mane')
# luxair
A('luxair-1',rect('#0198CA'),ring(200,290,96,10,'#fff')+'<path d="M104 290 L200 190 L200 290Z" fill="#fff"/><rect x="104" y="284" width="192" height="12" fill="#fff"/>',200,'Luxair ring')
# malta air: grey facets and a red cross
random.seed(21); fc=''.join(f'<path d="M{x*60} {y*60} L{x*60+60} {y*60} L{x*60+30} {y*60+52}Z" fill="{random.choice(["#AEB8BC","#D8DCDF","#A2A7B1","#C8CDD1"])}"/><path d="M{x*60+30} {y*60+52} L{x*60+90} {y*60+52} L{x*60+60} {y*60}Z" fill="{random.choice(["#AEB8BC","#D8DCDF","#A2A7B1","#C8CDD1"])}"/>' for x in range(-1,9) for y in range(0,8))
A('malta-air-1',rect('#D8DCDF')+fc,cross(205,290,1.2,'#D8232A'),205,'Malta Air cross')
# martinair
A('martinair-1',rect('#D92C3E')+dband(-150,-130,'#fff')+dband(-100,-60,'#fff')+dband(-30,-14,'#fff'),'',205,'Martinair stripes')
# mexicana
A('mexicana-1',rect('#08A53C'),'<path d="M110 390 L160 290 L240 290 L290 390 L250 390 L224 330 L176 330 L150 390Z" fill="#FFBB00"/><path d="M160 290 L180 220 L220 220 L240 290Z" fill="#FFBB00"/><circle cx="200" cy="190" r="16" fill="#FFBB00"/><path d="M170 245 L230 245" stroke="#08A53C" stroke-width="8"/>',200,'Mexicana figure')
# nok air
A('nok-air-1',rect('#fff'),ring(200,290,86,8,'#1E1E1E')+'<path d="M130 300 C130 240 200 220 250 250 L330 270 L250 300 C230 330 170 340 130 300Z" fill="#F3CD02"/><circle cx="200" cy="262" r="8" fill="#1E1E1E"/><path d="M250 300 L330 270" stroke="#D80000" stroke-width="10"/>',200,'Nok Air bird')
# norse atlantic
A('norse-atlantic-1',rect('#20417C'),'<path d="M90 190 C150 150 220 180 230 240 C238 290 160 300 170 350 C176 392 250 396 330 392" fill="none" stroke="#BDF2F8" stroke-width="30" stroke-linecap="round"/>',210,'Norse Atlantic curl')
# norwegian
A('norwegian-air-shuttle-1',rect('#fff')+'<path d="M0 0 L300 0 L350 60 L0 60Z" fill="#D80000"/><rect y="60" width="514" height="12" fill="#033187"/>',ring(200,290,74,8,'#D80000')+'<circle cx="200" cy="270" r="26" fill="#033187"/><path d="M150 340 C160 305 240 305 250 340 C230 354 170 354 150 340Z" fill="#033187"/>',200,'Norwegian medallion')
# pacific coastal
A('pacific-coastal-1',rect('#fff'),leaf(190,300,2.0,'#DC4040'),190,'Pacific Coastal leaf')
# pascan
bl=''.join(f'<path transform="rotate({a} 200 300)" d="M200 300 C240 250 320 230 380 250 C320 260 260 290 200 300Z" fill="#45CFF6"/>' for a in range(0,360,40))
A('pascan-aviation-1',rect('#1F2225'),bl,200,'Pascan burst')
# peach
A('peach-aviation-1',rect('#D177AF'),'<circle cx="200" cy="300" r="90" fill="#fff"/><path d="M200 210 C200 270 200 330 200 390" stroke="#D177AF" stroke-width="5" fill="none"/><path d="M200 214 C230 160 280 170 290 190 C260 214 232 214 200 214Z" fill="#54B149"/>',200,'Peach fruit')
# porter
A('porter-1',rect('#042552'),''.join(f'<path d="M{-120+i*36} 0 L{-120+i*36+390} 462" stroke="#A0B7D4" stroke-width="6" opacity=".7"/>' for i in range(0,18)),205,'Porter lines')
# qanot sharq
A('qanot-sharq-1',rect('#253567'),ring(215,280,100,18,'#fff')+'<path d="M80 340 C160 360 260 340 330 270" fill="none" stroke="#DA281B" stroke-width="10"/><path d="M90 372 C170 390 270 370 340 300" fill="none" stroke="#43B53B" stroke-width="10"/><path d="M130 280 C170 240 240 250 280 220 C250 270 200 290 130 280Z" fill="#fff"/>',215,'Qanot Sharq ring')
# qantas: white leaping silhouette on red
A('qantas-1',rect('#EB151C'),'<path d="M250 190 C272 180 296 190 298 210 L324 226 L296 230 C288 262 266 292 262 320 C262 346 286 362 326 372 L292 384 C244 382 204 366 172 340 L120 372 C116 352 140 332 158 318 C196 290 216 258 228 220Z" fill="#fff"/>',210,'Qantas leaping silhouette')
# royal air maroc
A('royal-air-maroc-1',rect('#fff'),'<path d="M290 190 A110 110 0 1 0 250 380" fill="none" stroke="#C1272D" stroke-width="18" stroke-linecap="round"/><path d="M215 250 L238 322 L176 276 L254 276 L192 322Z" fill="none" stroke="#006233" stroke-width="10" stroke-linejoin="round"/>',200,'Royal Air Maroc star')
# rwandair
sun=''.join(f'<path transform="rotate({a} 200 290)" d="M200 290 L192 196 L208 196Z" fill="#F9E20E"/>' for a in range(0,360,15))
A('rwandair-1',rect('#1C4E9D'),sun+'<circle cx="200" cy="290" r="50" fill="#F9E20E"/><path d="M80 340 C130 400 250 420 340 360" fill="none" stroke="#4BA3E0" stroke-width="14"/>',200,'RwandAir sun')
