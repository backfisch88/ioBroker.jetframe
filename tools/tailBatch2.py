from tailLib import *
# ---- KLM: crown only (no letters), light blue ----
K='#00A1DE'
klm=f'''<g fill="{K}" transform="translate(178 270) scale(1.7) translate(-175 -222)"><path d="M118 244 L118 222 C126 226 132 222 140 214 C146 224 156 228 165 224 L174 214 L184 224 C193 228 203 224 209 214 C217 222 223 226 231 222 L231 244Z"/>
<circle cx="125" cy="212" r="7"/><circle cx="150" cy="204" r="7"/><circle cx="175" cy="198" r="7"/><circle cx="200" cy="204" r="7"/><circle cx="225" cy="212" r="7"/>
<rect x="170" y="170" width="10" height="26"/><rect x="162" y="178" width="26" height="9"/><rect x="118" y="246" width="113" height="8" rx="2"/></g>'''
add('klm-1', rect('#fff'), klm, 178, 'JetFrame own tail artwork: crown in KLM blue')
# ---- easyJet: orange with a white rounded badge and a swoosh ----
ez='''<rect x="118" y="190" width="170" height="160" rx="46" fill="#fff"/><path d="M146 318 C190 300 232 262 262 214" fill="none" stroke="#FF6600" stroke-width="18" stroke-linecap="round"/><circle cx="262" cy="214" r="12" fill="#FF6600"/>'''
add('easyjet-1', rect('#FF6600'), ez, 203, 'JetFrame own tail artwork: orange badge')
# ---- AirAsia / AirAsia X: red with a white smile swoosh ----
aa='''<path d="M96 262 C150 330 240 336 312 262" fill="none" stroke="#fff" stroke-width="22" stroke-linecap="round"/><circle cx="130" cy="218" r="13" fill="#fff"/><circle cx="278" cy="218" r="13" fill="#fff"/>'''
add('air-asia-1', rect('#DF1D25'), aa, 204, 'JetFrame own tail artwork: AirAsia smile')
aax=aa+'<path d="M150 392 L204 352 L258 392" fill="none" stroke="#fff" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/>'
add('air-asia-x-1', rect('#DF1D25'), aax, 204, 'JetFrame own tail artwork: AirAsia X smile and chevron')
