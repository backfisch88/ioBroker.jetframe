# Airline-Signaturen im Detail

WICHTIG: keine Schriftzüge oder Airline-Namen **auf dem Flugzeug**. Die Bezeichnungen hier dienen nur der Zuordnung.

## Lufthansa (DLH) — P0
**Zielbild:** Vorwiegend weiß, hinten satter nach unten verlängerter navyblauer Leitwerkskeil.

**Zeichenanweisungen:**
- `retain_white` · `full_fuselage` · `#FFFFFF` – 
- `curved_wedge` · `aft_lower_fuselage` · `#042552` – anchor: vertical_tail_root, reachPercentOfFuselage: 9-17, edge: slightly-curved, tip: taper-toward-nose, clip: fuselage, strength: medium
- `preserve_brightness` · `main_fuselage` · `#FFFFFF` – allowLightGrayShadows: True
- `restore_detail` · `surface` · `original` – layers: ['windows', 'doors', 'panels', 'lights', 'shading']
**Geometrie / Korrekturen:** Die tiefblaue Heckfarbe setzt die Leitwerkfläche optisch nach unten fort und läuft auf dem Rumpf sauber spitz aus; keine dicke waagerechte Linie. Heckkeil als Akzent; mindestens 80 % des Rumpfes weiß lassen. Höhenleitwerk als separate Maske belassen und nur nach Referenzbild dunkelblau einfärben; niemals automatisch komplett dunkelblau machen.
**Prüfhilfe:** Im Nutzer-Screenshot aktuell zu kantiger Keil: Form harmonischer führen. Keinen neuen gelben Streifen oder Lufthansa-Schriftzug ergänzen.

## KLM (KLM) — P0
**Zielbild:** Hellblaue obere Rumpfzone, eine geschwungene blau-weiße Trennkante mit dünner dunkler Linie, je nach Ausführung blaue Nase.

**Zeichenanweisungen:**
- `fill` · `upper_fuselage` · `#009FD9` – upperBoundary: skin_top, lowerBoundary: swoop_centerline, coverage: top-third-to-half
- `curve_divider` · `blue_white_boundary` · `#174A7D` – weight: thin, shape: shallow-wave, thickenAt: none
- `fill` · `lower_fuselage` · `#FFFFFF` – 
- `type_override` · `nose_blue` · `#009FD9` – when: {'icaoAircraft': ['A21N']}, mask: radome+nose_body, edge: smooth_downward_swoop
- `restore_detail` · `surface` · `original` – layers: ['windows', 'doors', 'panels', 'shading']
**Geometrie / Korrekturen:** Zwischen Heck und Tragfläche relativ flach; im vorderen Bereich stärker zum Bauch hin nach unten ziehen. Keine horizontal gerade Mittellinie. Beim A321neo geht die blaue Farbfläche bis über die vollständige Nasenkappe. Weißer Tailgrund mit blauem KLM-Tail-Logo aus SVG, nicht KLM-Rumpffarbe einfach auf Heck fortsetzen.
**Prüfhilfe:** KLM A321neo blaue Nase offiziell von KLM bestätigt.

## Ryanair (RYR) — P0
**Zielbild:** Weißer oberer Rumpf, tiefer dunkelblauer Bauch, hauchdünne gelbe Linie an leicht gebogener Oberkante.

**Zeichenanweisungen:**
- `fill` · `lower_belly` · `#16389C` – boundary: belly_sweep, height: roughly_lower_quarter_to_third
- `narrow_band` · `belly_top_edge` · `#F1C931` – width: very-thin, path: follow-belly-sweep
- `soft_rear_taper` · `aft_belly` · `#16389C` – toward: tail_base
- `restore_detail` · `surface` · `original` – layers: ['doors', 'windows', 'panels', 'shadows']
**Geometrie / Korrekturen:** Bauchlinie muss zum Bug und Heck natürlich ansteigen; nicht wie rechteckige Unterkante. Gelb nur als schmale Akzentlinie, nicht breite gelbe Bauchfläche.
**Prüfhilfe:** Keine riesige blaue Oberrumpf-Fläche.

## easyJet (EZY) — P0
**Zielbild:** Weißer Rumpf mit kräftigem orangem Heckansatz und schmaler dynamischer oranger Diagonale über oberen Rumpf.

**Zeichenanweisungen:**
- `curved_wedge` · `aft_fuselage` · `#FF6600` – anchor: tail_base, reachPercentOfFuselage: 15-25, shape: angled_sweep, keepWindowsClear: True
- `diagonal_ribbon` · `upper_forward_fuselage` · `#FF6600` – start: above_cockpit, end: upper-mid-fuselage, width: slender-to-medium, edge: smooth
- `preserve` · `main_mid_lower_fuselage` · `#FFFFFF` – 
- `paint_nacelle` · `engine_outer` · `#FF6600` – preserve: ['intake_lip', 'fan', 'pylon', 'highlights']
**Geometrie / Korrekturen:** Nicht den gesamten oberen Rumpf gleichförmig orange einfärben, wie im bisherigen Testbild. Orange Fläche vom Seitenleitwerk ein Stück auf den hinteren Rumpf führen; geometrisch an Heckwurzel ausrichten. Orange dynamische Diagonale im vorderen oberen Rumpfbereich, keine durchgehende flächige Decke.
**Prüfhilfe:** Kein Wortlogo „easyJet“ auf den Rumpf; Tail-SVG darf gemäß Benutzerwunsch bestehen bleiben.

## Discover Airlines (OCN) — P0
**Zielbild:** Weißer Haupt-Rumpf mit gestaffelten dunklen, mittelblauen und türkisfarbenen Bändern, die aus der Heckfläche in den Rumpf laufen.

**Zeichenanweisungen:**
- `rear_wedge` · `aft_fuselage` · `#103E72` – width: 20-35%, anchor: tail_root
- `curved_ribbons` · `aft_mid_fuselage` · `['#103E72', '#357DB7', '#6BB2CE']` – count: 3, orientation: diagonal-from-rear, width: unequal, roundedEnds: True
- `fine_accent` · `rear_upper_area` · `#E8BB49` – maxWidth: very_small, optional: True
- `thin_separator` · `tail_leading_extension` · `#FFFFFF` – shape: slanted-to-lower-fuselage
**Geometrie / Korrekturen:** Bänder nicht als drei gleichförmige gerade Streifen über den ganzen Rumpf ziehen; ungleiche Längen und weiche schräge Enden. Die weiße leading-edge-Linie führt den Tail optisch nach unten.
**Prüfhilfe:** Official Discover design notes blue skies and the straight white leading edge.

## Condor (CFG) — P0
**Zielbild:** Große regelmäßige, vertikale Rumpfstreifen in Weiß und einer einzigen registrierungsabhängigen Akzentfarbe.

**Zeichenanweisungen:**
- `pattern` · `full_fuselage` · `registration-resolved` – type: even_vertical_stripes, axis: fuselage_x, colors: ['#FFFFFF', 'selectedVariant'], stripeWidth: approx-6-to-10%-of-fuselage-length, phase: aligned-per-airframe
- `preserve` · `windows_cockpit_doors` · `original` – 
- `map_variant` · `tail_and_fuselage` · `registrationLookup` – onUnknown: neutral-white-plus-unresolved-tail
**Geometrie / Korrekturen:** Keine beliebige zufällige Farbe und kein gleichzeitiger Farbmix; fünf Hauptfarben aus Condor-Registrierungsdatenbank. Flügel verdecken Streifen, nicht umgekehrt; Engine-Farbe falls vorhanden separat maskieren.
**Prüfhilfe:** Optional „FlyPink“ oder Eintracht nur mit gesicherter Registrierungs-Sonderregel.

## Eurowings (EWG) — P1
**Zielbild:** Großflächig weiß; hinten zwei gebogene magenta- und türkisfarbene Akzente, die aus dem Tail-Bereich kommen.

**Zeichenanweisungen:**
- `curved_ribbons` · `aft_fuselage` · `['#B32265', '#39A6B4']` – count: 2, fromAnchor: tail_root, reach: short, shape: overlapping-swoosh
- `preserve` · `front_and_middle_fuselage` · `#FFFFFF` – 
**Geometrie / Korrekturen:** Nicht den gesamten Rumpf magenta/türkis machen; Wiedererkennung über Heck und Tail.

## Turkish Airlines (THY) — P1
**Zielbild:** Überwiegend weiß; rotes Heck mit weißem Tail-Symbol, Rumpf nur sehr dezente Tail-Anbindung.

**Zeichenanweisungen:**
- `preserve` · `full_fuselage` · `#FFFFFF` – 
- `subtle_rear_accent` · `tail_root` · `#C90019` – reach: tiny, optional: True
**Geometrie / Korrekturen:** Keine unbelegte große rote Wellenlinie auf den Rumpf malen.

## Wizz Air (WZZ) — P1
**Zielbild:** Weißer Rumpf, nach hinten zunehmende breite magenta-violette Keile und Schwünge.

**Zeichenanweisungen:**
- `overlap_curved_blocks` · `aft_fuselage` · `['#C91B80', '#263981']` – order: ['violet-under', 'magenta-over'], reach: approximately-25-35%
- `fade_to_white` · `mid_fuselage` · `#FFFFFF` – edge: sharp_curved_not_gradient
- `preserve` · `forebody` · `#FFFFFF` – 
**Geometrie / Korrekturen:** Dynamischer zweifarbiger Heckübergang, keine gleichförmige Halbierung.

## British Airways (BAW) — P1
**Zielbild:** Weißer Oberrumpf, dunkler unterer Bauch mit geschwungener Trennlinie.

**Zeichenanweisungen:**
- `fill` · `belly` · `#17304D` – height: lower-third, upperEdge: shallow_swoop
- `taper` · `nose_and_aft_belly` · `#17304D` – toward: natural_body_end
**Geometrie / Korrekturen:** Keine dicken roten Streifen frei erfinden; Tail Union-Flag-Design als SVG.

## Air France (AFR) — P1
**Zielbild:** Hauptsächlich reines Weiß, sehr dezente Blau/Rot-Akzente nur soweit am echten Vorbild erkennbar.

**Zeichenanweisungen:**
- `preserve` · `fuselage` · `#FFFFFF` – 
- `subtle_accent` · `aft_detail` · `#0E3F75` – optional: True, size: tiny
**Prüfhilfe:** Ohne Air-France-Wortlogo ist das Tail der wichtigste Marker.

## Swiss Air (SWR) — P1
**Zielbild:** Klassisch weiß, Tail sattrot; sehr zurückhaltender roter Tail-Ansatz nur soweit Referenz.

**Zeichenanweisungen:**
- `preserve` · `fuselage` · `#FFFFFF` – 
- `subtle_rear_accent` · `tail_root` · `#DD162D` – optional: True, maxReach: very-small
**Prüfhilfe:** Keine rote Fläche im vorderen Rumpf erfinden.

## Austrian Airlines (AUA) — P1
**Zielbild:** Weißer Rumpf, rote dynamische Hinterrumpf-Kurve vom Leitwerk zum Unterrumpf.

**Zeichenanweisungen:**
- `curved_wedge` · `aft_fuselage` · `#CE1C32` – reach: approx-16-24%, edge: swept_forward
**Prüfhilfe:** Rest bleibt vorwiegend weiß.

## ITA Airways (ITY) — P1
**Zielbild:** Perlendes tiefblau über Rumpf und Leitwerk, Triebwerksgondeln weiß; feine Kontrastdetails erhalten.

**Zeichenanweisungen:**
- `fill` · `full_fuselage` · `#164BB6` – preserveLighting: True
- `restore_detail` · `surface` · `original` – layers: ['window', 'doors', 'panels', 'shadows']
**Prüfhilfe:** Tatsächliche ITA-Wortmarke wird wie gewünscht ausgelassen.

## TUI fly (TUI) — P1
**Zielbild:** Weißer Grund mit hellblauem Hinterrumpf-Übergang, roter geschwungener Akzent nur wenn geometrisch glaubhaft.

**Zeichenanweisungen:**
- `rear_wedge` · `aft_fuselage` · `#1B9BDA` – reach: medium, edge: diagonal
- `thin_curved_accent` · `rear_mid_fuselage` · `#DA283A` – optional: True, width: subtle
**Prüfhilfe:** Tail-Smile über SVG nicht doppelt auf den Rumpf malen.

## SunExpress (SXS) — P1
**Zielbild:** Weiß mit tiefblauem Unterrumpf und warmgelber, entlang der Farbgrenze geführter Akzentlinie.

**Zeichenanweisungen:**
- `fill` · `belly` · `#164879` – height: lower-third, upperEdge: smooth_curve
- `narrow_band` · `belly_top_edge` · `#ECA537` – width: slim

## Pegasus Airlines (PGT) — P1
**Zielbild:** Weiß, kräftige rot-gelbe Hecksignatur, auf Rumpf nur wenig zusätzliche Fläche.

**Zeichenanweisungen:**
- `curved_wedge` · `aft_fuselage` · `#D52E42` – reach: short, optional: True
- `small_accent` · `rear` · `#F5BE25` – optional: True

## Emirates (UAE) — P1
**Zielbild:** Weißer Rumpf, UAE-Flaggenmotiv am Tail; mit höchstens zartem goldenen Dekorakzent ohne Wortmarke.

**Zeichenanweisungen:**
- `preserve` · `fuselage` · `#FFFFFF` – 
- `fine_accent` · `fuselage_upper` · `#C69C5A` – optional: True, avoidIfNotVerified: True
**Prüfhilfe:** Goldene Emirates-Schriftzüge nicht durch frei erfundene Goldbänder ersetzen.

## Qatar Airways (QTR) — P1
**Zielbild:** Sehr heller grau-weißer Rumpf, tief bordeauxrotes Tail-Symbol, nur dezente Heckanbindung.

**Zeichenanweisungen:**
- `fill` · `fuselage` · `#F5F3F4` – 
- `subtle_accent` · `aft` · `#772E50` – optional: True, maxReach: tiny

## Aer Lingus (EIN) — P1
**Zielbild:** Weißer Rumpf mit grünem Heckübergang und gegebenenfalls grünem Bauchdetail.

**Zeichenanweisungen:**
- `rear_wedge` · `aft_fuselage` · `#007B62` – reach: medium, edge: soft_curve, optional: True

## Air Canada (ACA) — P1
**Zielbild:** Weißer Hauptkörper mit dunklem Bauch und rotem Tail-Motiv.

**Zeichenanweisungen:**
- `fill` · `lower_belly` · `#111111` – upperEdge: tapered_curve, height: lower-quarter
- `restore_detail` · `surface` · `original` – layers: ['doors', 'windows', 'panel']
**Prüfhilfe:** Die Bauchfläche ist in der aktuellen Flotte und Lackierungsgeneration zu prüfen; bei Unsicherheit weglassen.

## United (UAL) — P1
**Zielbild:** Weißer Rumpf mit blauem Heck und eher kurzen, übereinander liegenden Blautönen am Hinterrumpf.

**Zeichenanweisungen:**
- `curved_ribbons` · `aft_fuselage` · `['#0C4D92', '#5DA7D5']` – count: 2, reach: short, softEdges: True, optional: True
**Prüfhilfe:** Bei United überwiegt häufig der weiße Rumpf; keine riesigen blauen Flächen hinzuerfinden.

## Delta (DAL) — P1
**Zielbild:** Oberrumpf weiß und unterer Bauch dunkelblau, rotes Heck-Element über Tail-SVG.

**Zeichenanweisungen:**
- `fill` · `lower_belly` · `#152C56` – height: lower-quarter-to-third, edge: tapered
- `preserve` · `top_fuselage` · `#FFFFFF` – 

## Finnair (FIN) — P2
**Zielbild:** Weiße Maschine, dunkles Tail-Symbol, allenfalls sehr kleine blaue Akzente.

**Zeichenanweisungen:**
- `preserve` · `full_fuselage` · `#FFFFFF` – 
- `subtle_accent` · `small_rear` · `#123B71` – optional: True

## Iberia (IBE) — P2
**Zielbild:** Weißes Flugzeug mit rot-gelbem Tail-Design und zurückhaltendem Heckansatz.

**Zeichenanweisungen:**
- `preserve` · `full_fuselage` · `#FFFFFF` – 
- `curved_wedge` · `aft_fuselage` · `#C42132` – optional: True, reach: short
- `narrow_band` · `aft_accent` · `#F4B53A` – optional: True

## TAP Air Portugal (TAP) — P2
**Zielbild:** Weißer Rumpf, wenige dynamische rot-grüne Heckakzente.

**Zeichenanweisungen:**
- `curved_ribbons` · `aft_fuselage` · `['#148E57', '#EE3E43']` – count: 2, reach: short, optional: True

## airBaltic (BTI) — P2
**Zielbild:** Überwiegend weiß mit sattgrünem Tail und grüner, über den unteren Hinterrumpf reichender Fläche.

**Zeichenanweisungen:**
- `rear_wedge` · `aft_lower_fuselage` · `#B9D532` – reach: medium, edge: smooth
- `preserve` · `upper_and_nose` · `#FFFFFF` – 

## Etihad Airways (ETD) — P2
**Zielbild:** Heller sandfarbener Rumpf, geometrische Gold-/Beige-Pattern nur hinten, markantes Tail.

**Zeichenanweisungen:**
- `fill` · `fuselage` · `#FAF8F2` – 
- `angled_polygons` · `aft_fuselage` · `['#C4AF8D', '#E0D2BB']` – count: 3, coverage: moderate

## Singapore Airlines (SIA) — P2
**Zielbild:** Cremeweißer Rumpf mit dünnem, horizontal leicht gebogenem dunkelblau-goldenem Zierband.

**Zeichenanweisungen:**
- `narrow_band` · `upper_mid_fuselage` · `#142B5C` – width: thin
- `narrow_band` · `under_navy` · `#BC9A45` – width: very-thin

## Air India (AIC) — P2
**Zielbild:** Heller Rumpf mit dekorativ roter/bordeauxroter Heckgeometrie, grob vereinfacht.

**Zeichenanweisungen:**
- `angled_polygons` · `aft_fuselage` · `['#9E143E', '#442656']` – count: 2, coverage: moderate
**Prüfhilfe:** Bei Air India 2023+ Entwurf und ältere Flugzeuge unterscheiden; nicht sämtliche Registrierungen gleichsetzen.

## SAS (SAS) — P2
**Zielbild:** Heller Rumpf mit großem, aber kurzem dunkelblauem Tail-Ansatz.

**Zeichenanweisungen:**
- `curved_wedge` · `aft_fuselage` · `#153B9C` – reach: medium, edge: smooth
