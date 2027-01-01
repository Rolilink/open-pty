[Caimitillo](README.md) · [#175](https://github.com/Rolilink/open-pty/issues/175)

# Caimitillo · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

##  · w1257919933 · CURB01

[w1257919933](https://www.openstreetmap.org/way/1257919933) · 9.163756, -79.549402 · **hold**

**Observación**

CURB01 frame 210 shows a narrow access mouth and CURB01 frame 211 shows drainage at a corner of the wider approach. The pair leaves their attachment to the selected link unresolved.

**Contraste**

CURB01 frame 210 (2024-01-07) looks west-southwest across a junction toward a narrow opening between a frontage and a low walled corner. CURB01 frame 211 (2024-01-07) looks south-southwest across a wider junction with a raised corner and an open drainage inlet. Both positions are well northeast of the station, and the rays cross a junction with a nearby mapped service line. OSM v1 tags the selected east-west link as residential. The opening cannot be followed to its west tie-in in either view.

**Decisión de modelado**

Retain the residential link and the distinct service line from OSM. Check east along the link from its west tie-in and reverse from the east end. Trace the corner drain only after matching its approach.

- curb01:210 · [Mapillary 1160375558326234](https://www.mapillary.com/app/?pKey=1160375558326234) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.163952, -79.548994 · 49.9 m
- curb01:211 · [Mapillary 1535377917311866](https://www.mapillary.com/app/?pKey=1535377917311866) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.164272, -79.549083 · 67.0 m

~~~sh
python3 field.py feature w1257919933
~~~

## Calle del Manantial · w54175364 · CURB01

[w54175364](https://www.openstreetmap.org/way/54175364) · 9.137649, -79.551493 · **limited**

**Observación**

CURB01 frames 212 and 213 support local curb faces, grassy setbacks and paved driveway interruptions. The pair leaves through-sidewalk continuity and any change between capture dates unresolved.

**Contraste**

CURB01 frame 212 (2026-12-23) faces southeast along the residential alignment and shows a concrete apron and a grassy setback by masonry and metal fencing. CURB01 frame 213 (2022-06-17) faces northwest and shows a more defined curb and gutter with ponding by a driveway break. The opposed directions and similar house setbacks fit the sample, but they cover different edges and years. OSM v6 tags a residential line, with the nearby track and stream mapped separately.

**Decisión de modelado**

Vary the edge only at the visible frontages and retain the separate track and stream. Walk both sides in a current pass to check curb and gutter breaks, footpath gaps and the ponding outlet.

- curb01:212 · [Mapillary 1186635990781978](https://www.mapillary.com/app/?pKey=1186635990781978) · [EHtmp2033](https://www.mapillary.com/app/user/EHtmp2033) · 2026-12-23 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.137726, -79.551561 · 11.3 m
- curb01:213 · [Mapillary 5171502222957001](https://www.mapillary.com/app/?pKey=5171502222957001) · [gondola](https://www.mapillary.com/app/user/gondola) · 2022-06-17 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.137511, -79.551397 · 18.6 m

~~~sh
python3 field.py feature w54175364
~~~

##  · w1258425831 · CURB01

[w1258425831](https://www.openstreetmap.org/way/1258425831) · 9.135934, -79.532824 · **hold**

**Observación**

CURB01 frames 214 and 215 support physical separation between the paved foreground road and unsealed roadside space at the sample. The pair leaves the track's surface continuity and pedestrian function unresolved.

**Contraste**

CURB01 frame 214 (2024-01-07) looks west across paved roadway and a grassy strip toward an unsealed parallel strip at the wooded edge. CURB01 frame 215 (2024-09-12) looks south-southwest along marked pavement with grass and an unsealed area on its right, consistent with the west side of the paved corridor. OSM v1 tags the west line as a track and maps the adjacent asphalt tertiary separately. Both views leave the track's full alignment and tie-ins unresolved, and the unsealed area could include an adjoining pull-off.

**Decisión de modelado**

Retain the tagged track and the distinct asphalt tertiary. Leave track surfacing and path details open until a view down the track and reverse views at both tie-ins distinguish it from the roadside pull-off.

- curb01:214 · [Mapillary 252830194553289](https://www.mapillary.com/app/?pKey=252830194553289) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.135955, -79.532702 · 13.6 m
- curb01:215 · [Mapillary 26994134946866783](https://www.mapillary.com/app/?pKey=26994134946866783) · [edward](https://www.mapillary.com/app/user/edward) · 2024-09-12 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.136136, -79.532748 · 23.9 m

~~~sh
python3 field.py feature w1258425831
~~~

## Cantera Norte · w891303513 · EDGE01

[w891303513](https://www.openstreetmap.org/way/891303513) · 9.181830, -79.536374 · **hold**

**Observación**

On 2024-01-07, EDGE01 22 and EDGE01 23 show a paved bend with a yellow centerline and white edge lines west of the mapped Cantera Norte quarry (OSM v2). EDGE01 24 shows exposed soil and trees on the quarry side. Glare and foliage obscure the interior. No deck, quarry entrance or haul route is identifiable.

**Contraste**

EDGE01 22 and EDGE01 23 show opposite approaches. EDGE01 24 looks across the verge without identifying the quarry. The earlier hold stands because neither the road surface nor the display grades establish a flat pad or pit depth.

**Decisión de modelado**

Retain the quarry polygon and road w1257894615 separately. Hold cuts, benches, floor levels and road links. Check a dated full-site overview, a rim-to-floor oblique and a public roadside view of any signed entrance.

- edge01:22 · [Mapillary 1541950513052615](https://www.mapillary.com/app/?pKey=1541950513052615) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.182019, -79.536461 · 23.0 m
- edge01:23 · [Mapillary 1463613987855718](https://www.mapillary.com/app/?pKey=1463613987855718) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.181627, -79.536491 · 25.9 m
- edge01:24 · [Mapillary 1050213356063230](https://www.mapillary.com/app/?pKey=1050213356063230) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.181897, -79.536471 · 13.0 m

~~~sh
python3 field.py feature w891303513
~~~

## Vía Nuevo México - Nuevo Caimitillo · w1257885953 · LOCAL01

[w1257885953](https://www.openstreetmap.org/way/1257885953) · 9.205832, -79.537622 · **limited**

**Observación**

LOCAL01 300 shows a narrow raised paved strip on the southwest side, with curb openings and a fence behind it. LOCAL01 301 shows a narrow paved margin on that side from the reverse view.

**Contraste**

LOCAL01 300 looks northwest and 301 southeast along the mapped tertiary axis. The yellow center stripe and white edge lines agree in both views. The truck in 301 conceals part of the northeast roadside.

**Decisión de modelado**

Model the visible southwest pedestrian edge and the interruptions seen in 300. Stop at the obscured transition near the side street and verify the curb return, ramp and opposite edge before joining paths.

- local01:300 · [Mapillary 1391491248224017](https://www.mapillary.com/app/?pKey=1391491248224017) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.205709, -79.537471 · 21.4 m
- local01:301 · [Mapillary 1026506725560866](https://www.mapillary.com/app/?pKey=1026506725560866) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.205953, -79.537827 · 26.3 m

~~~sh
python3 field.py feature w1257885953
~~~

##  · w365764309 · LOCAL01

[w365764309](https://www.openstreetmap.org/way/365764309) · 9.161197, -79.543652 · **limited**

**Observación**

LOCAL01 302 and 303 show white edge lines, a low wall close to the east edge and a planted west verge interrupted by driveway paving.

**Contraste**

LOCAL01 302 faces north-northeast into a left bend and the fixed LOCAL01 303 faces south into the reverse right bend. The low wall and tall narrow trees swap sides in line with the mapped curve.

**Decisión de modelado**

Follow the visible bend and keep the east wall and west driveway breaks distinct. End at the blind curve and verify the wall openings and edge treatment beyond it.

- local01:302 · [Mapillary 1187111422417153](https://www.mapillary.com/app/?pKey=1187111422417153) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.161036, -79.543703 · 18.7 m
- local01:303 · [Mapillary 7394556043991635](https://www.mapillary.com/app/?pKey=7394556043991635) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.161406, -79.543668 · 23.2 m

~~~sh
python3 field.py feature w365764309
~~~

## Calle Calzada Larga · w622468068 · LOCAL01

[w622468068](https://www.openstreetmap.org/way/622468068) · 9.165160, -79.549190 · **limited**

**Observación**

LOCAL01 304 shows a shallow reddish drainage cut along the west edge. LOCAL01 305 shows a dusty shoulder and a utility pole beside the west verge on the opposite approach.

**Contraste**

LOCAL01 304 looks south and 305 north along the orange tertiary axis. Both show a pale, worn carriageway despite the asphalt tag. Glare and surface wear leave its material uncertain.

**Decisión de modelado**

Shape the west drainage cut only where 304 shows it and keep the dusty shoulder distinct. Verify the pavement material and ditch continuity at the east-side junctions before assigning a finish or drainage connection.

- local01:304 · [Mapillary 1059108015131909](https://www.mapillary.com/app/?pKey=1059108015131909) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.165353, -79.549154 · 21.7 m
- local01:305 · [Mapillary 433621046203187](https://www.mapillary.com/app/?pKey=433621046203187) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.164924, -79.549190 · 26.1 m

~~~sh
python3 field.py feature w622468068
~~~

##  · w834824158 · LOCAL01

[w834824158](https://www.openstreetmap.org/way/834824158) · 9.174634, -79.561751 · **limited**

**Observación**

LOCAL01 307 shows a splayed paved mouth separated from the foreground utility pole by a grassy corner. LOCAL01 306 shows a narrow paved roadside strip whose connection across the junction is unclear.

**Contraste**

LOCAL01 307 looks east-southeast with a right-hand opening consistent with the mapped south branch. LOCAL01 306 looks southwest across the junction approach, with grass and palms obscuring the far edge. The photos mainly show the through road.

**Decisión de modelado**

Use the pinned south branch axis and shape only the visible apron and grassy corner. Stop at the mouth and verify the branch pavement and pedestrian continuity with a view facing back toward the junction.

- local01:306 · [Mapillary 1110446583366547](https://www.mapillary.com/app/?pKey=1110446583366547) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.174828, -79.561630 · 25.2 m
- local01:307 · [Mapillary 1148381996367280](https://www.mapillary.com/app/?pKey=1148381996367280) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.174716, -79.561967 · 25.5 m

~~~sh
python3 field.py feature w834824158
~~~

##  · w592536698 · LOCAL01

[w592536698](https://www.openstreetmap.org/way/592536698) · 9.163006, -79.548144 · **hold**

**Observación**

LOCAL01 308 and 309 show a pale paved through road, a broad rough apron by the low roof overhangs, and overhead wires. The branch mouth and its curb or crossing treatment are unresolved.

**Contraste**

LOCAL01 308 puts the low roadside frontage on the right and 309 puts it on the left. That supports opposing views along the through road, where the diagram places both cameras. Neither view clearly resolves the orange residential branch turning northeast.

**Decisión de modelado**

Keep the pinned branch axis and hold photo-derived detail there. Check a view looking into the branch from the junction before carrying the apron, curb transition, crossing or wires past the through-road edge.

- local01:308 · [Mapillary 1204603720526166](https://www.mapillary.com/app/?pKey=1204603720526166) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.162871, -79.548109 · 15.4 m
- local01:309 · [Mapillary 1350401825662282](https://www.mapillary.com/app/?pKey=1350401825662282) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.163061, -79.548260 · 14.2 m

~~~sh
python3 field.py feature w592536698
~~~

## Calle del Manantial · w622471857 · LOCAL01

[w622471857](https://www.openstreetmap.org/way/622471857) · 9.138971, -79.552683 · **limited**

**Observación**

LOCAL01 310 shows short curb segments beside grass and fences set back from the pavement. LOCAL01 311 shows a rounded yellow curb beside a paved forecourt. The station's pedestrian connection and the purple crossing detail remain unconfirmed.

**Contraste**

LOCAL01 310 looks southeast along the mapped residential approach. LOCAL01 311 looks back from near the southern bend and shows a paved corner, but the bend obscures continuity to the orange station. The December and August views cover different edges and do not establish a change over time.

**Decisión de modelado**

Model the short curb and verge on the approach visible in 310. Stop before the bend and keep the rounded corner in 311 as a separate detail pending location confirmation. Verify the curb ends, pedestrian connection and crossing grade from the bend.

- local01:310 · [Mapillary 1502653672053549](https://www.mapillary.com/app/?pKey=1502653672053549) · [EHtmp2033](https://www.mapillary.com/app/user/EHtmp2033) · 2026-12-23 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.139126, -79.552799 · 21.4 m
- local01:311 · [Mapillary 1767346744451602](https://www.mapillary.com/app/?pKey=1767346744451602) · [edward](https://www.mapillary.com/app/user/edward) · 2026-08-04 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.138445, -79.552492 · 61.9 m

~~~sh
python3 field.py feature w622471857
~~~

## Vía Nuevo México - Nuevo Caimitillo · w720573290 · LOCAL01

[w720573290](https://www.openstreetmap.org/way/720573290) · 9.217569, -79.543568 · **limited**

**Observación**

LOCAL01 312 shows tree shade and an open roadside drain at the near right edge. LOCAL01 313 shows a mown verge by a low setback frontage and tall grass opposite. No separated walking or cycling facility is confirmed in the visible reach.

**Contraste**

LOCAL01 312 and 313 look in opposite directions along the mapped tertiary axis. Both show a straight paved reach with a broken yellow centerline and white edge lines, consistent with the diagram and paved tag.

**Decisión de modelado**

Add the painted lines and contrasting verges along the visible straight reach. Limit the open drain to the edge visible in 312 and verify its continuation and any driveway culvert before extending it.

- local01:312 · [Mapillary 1135908051023684](https://www.mapillary.com/app/?pKey=1135908051023684) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.217596, -79.543774 · 22.8 m
- local01:313 · [Mapillary 767207555212891](https://www.mapillary.com/app/?pKey=767207555212891) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.217534, -79.543287 · 31.1 m

~~~sh
python3 field.py feature w720573290
~~~

## Casa del Lago · w1428171939 · NORTH01

[w1428171939](https://www.openstreetmap.org/way/1428171939) · 9.224211, -79.412541 · **hold**

**Observación**

OSM v1 tags Casa del Lago as a park. The plan places it beside Lago Alcázar w670723811 and near access line w1428171940.

**Contraste**

OSM records leisure=park beside Lago Alcázar w670723811. Proximity to w1428171940 gives no evidence of public entry or a building.

**Decisión de modelado**

Preserve the park, lake and nearby line separately. Hold paths, structures and bank grading until entrance and shoreline views resolve access and relief. Keep the 810.3 m display estimate separate from lake level.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w1428171939
~~~

## Cantera Norte · w891303513 · NORTH01

[w891303513](https://www.openstreetmap.org/way/891303513) · 9.177730, -79.533886 · **hold**

**Observación**

OSM v2 maps Cantera Norte as quarry land use. The panel clips the polygon, and the local sample identifies no access line.

**Contraste**

The landuse=quarry polygon extends beyond the panel. The 132.1–138.4 m display range samples a local area and cannot resolve pit depth or benches.

**Decisión de modelado**

Keep the mapped quarry boundary. Hold excavation, haul roads and current working limits pending a dated overview and a rim-to-floor profile.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w891303513
~~~

## Puente Sobre Rio Nuevo Caimitillo · w1257894613 · NORTH01

[w1257894613](https://www.openstreetmap.org/way/1257894613) · 9.188522, -79.539458 · **limited**

**Observación**

On 2024-01-07, 26 shows the wooded approach from the south, 27 a reverse approach with metal guardrails, and 28 post-and-rail edges and transverse markings. The bridge outline pairs with tertiary way w1257894614 (layer 1).

**Contraste**

Frames 26 and 27 cover opposite approaches. The transverse paint in 28 cannot place highway=crossing node n11694498561 on the layer 1 deck or at ground level.

**Decisión de modelado**

Pair the outline with w1257894614 once. Locate the crossing against both deck ends before linking footways. Hold channel identity, banks, supports and clearance. Nearby culvert w1081974577 alone cannot locate the flow beneath the span.

- north01:26 · [Mapillary 3628973134029197](https://www.mapillary.com/app/?pKey=3628973134029197) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.188342, -79.539352 · 23.1 m
- north01:27 · [Mapillary 1141048367203600](https://www.mapillary.com/app/?pKey=1141048367203600) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.188750, -79.539492 · 25.5 m
- north01:28 · [Mapillary 3568001666771717](https://www.mapillary.com/app/?pKey=3568001666771717) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.188647, -79.539420 · 14.5 m

~~~sh
python3 field.py feature w1257894613
~~~

## Puerto Corotu · n5151892124 · NORTH01

[n5151892124](https://www.openstreetmap.org/node/5151892124) · 9.222603, -79.546419 · **limited**

**Observación**

On 2024-01-07, frames 29 and 30 show narrow boats along the shore and wooded slopes across the water. Frame 31 shows a curbed bend, trees and small roofs. OSM marks Puerto Corotu as a mooring and attraction near track w810065774. The track-to-water connection is unresolved.

**Contraste**

Frame 30 shows boats along the water, while trees obscure part of 29 and 31 looks across a bend. These angles do not establish a landing grade or the track endpoint.

**Decisión de modelado**

Retain the node, track and mapped water edge separately. Check the last track segment from landward. Hold a fixed dock, roof assignments, accessible route, bank gradient and permanent waterline.

- north01:29 · [Mapillary 771676985049690](https://www.mapillary.com/app/?pKey=771676985049690) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.222562, -79.546572 · 17.5 m
- north01:30 · [Mapillary 1450790299198741](https://www.mapillary.com/app/?pKey=1450790299198741) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.222410, -79.546435 · 21.4 m
- north01:31 · [Mapillary 323617673944801](https://www.mapillary.com/app/?pKey=323617673944801) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.222361, -79.546680 · 39.2 m

~~~sh
python3 field.py feature n5151892124
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
