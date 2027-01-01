[Parque Lefevre](README.md) · [#146](https://github.com/Rolilink/open-pty/issues/146)

# Parque Lefevre · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Parque Industrial Costa del Este · w1274439792 · CENTRO01

[w1274439792](https://www.openstreetmap.org/way/1274439792) · 9.012002, -79.480975 · **hold**

**Observación**

Parque Industrial Costa del Este is a mapped industrial area. The panel clips its extent and has no matched photograph. Nearby Calle 2 is an asphalt service road. The supplied records leave individual buildings, yard surfaces, perimeter treatment and access unresolved.

**Contraste**

The crop fills the panel with v9 landuse=industrial. The highway=service and surface=asphalt tags on w42073548 describe Calle 2 alone.

**Decisión de modelado**

Retain the full mapped land-use boundary and road topology. Check separate footprints and both sides of the site before assigning façades, yards, gates or public pedestrian links.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w1274439792
~~~

## Conjunto Monumental de Panama Viejo · w317525706 · CENTRO01

[w317525706](https://www.openstreetmap.org/way/317525706) · 9.008409, -79.485572 · **limited**

**Observación**

OSM v16 maps the Conjunto Monumental de Panama Viejo as a historic park. Frames 70–72 from the west show roadside guardrail, vegetation, palms and broad tree crowns. The views do not locate a passable opening, establish the park boundary on the ground or resolve interior structures. The brief lists w114668966 nearby without access tags.

**Contraste**

70 and 72 show dense hedge behind a guardrail. Glare and shade in 71 make an apparent break unreliable as evidence of a physical gap.

**Decisión de modelado**

Keep the mapped outline and open grounds. Separate roadside barriers from the heritage boundary. Hold entrance links, hedge breaks, ruin relief and shelter details until the verge and interior can be matched.

- centro01:70 · [Mapillary 1196116868420274](https://www.mapillary.com/app/?pKey=1196116868420274) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.008586, -79.486508 · 104.7 m
- centro01:71 · [Mapillary 1157474848553314](https://www.mapillary.com/app/?pKey=1157474848553314) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.008238, -79.486392 · 92.1 m
- centro01:72 · [Mapillary 1045041550385101](https://www.mapillary.com/app/?pKey=1045041550385101) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.008854, -79.486551 · 118.3 m

~~~sh
python3 field.py feature w317525706
~~~

## Avenida Santa Elena · w1116395872 · CENTRO01

[w1116395872](https://www.openstreetmap.org/way/1116395872) · 9.003633, -79.499200 · **limited**

**Observación**

v6 tags a two-way tertiary bridge at layer 1 over mapped stream w833940137. Opposing views 73–74 show a centerline, curbside paving and canopy shade, with the channel and deck profile unresolved. Frame 75 shows a walled driveway away from the crossing.

**Contraste**

73 and 74 face along the street from opposite sides of the mapped stream crossing. Camera 75 was 124.7 m from the selected center and shows a gate, leaving the bridge profile unresolved.

**Decisión de modelado**

Check both ends against w176092850 and w619180342. Preserve the two-way layer 1 road above stream w833940137 without a shared junction. Check the low wall visible at right in 73 before extending it. Hold deck grade, clearance and walkable curb links pending side views.

- centro01:73 · [Mapillary 1091715321877297](https://www.mapillary.com/app/?pKey=1091715321877297) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.003511, -79.499259 · 14.9 m
- centro01:74 · [Mapillary 1173219184104286](https://www.mapillary.com/app/?pKey=1173219184104286) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.003795, -79.499176 · 18.2 m
- centro01:75 · [Mapillary 1096261914767189](https://www.mapillary.com/app/?pKey=1096261914767189) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.002506, -79.499247 · 124.7 m

~~~sh
python3 field.py feature w1116395872
~~~

## Plaza Cristal · w386067569 · CENTRO01

[w386067569](https://www.openstreetmap.org/way/386067569) · 9.015612, -79.476899 · **hold**

**Observación**

OSM v4 records Plaza Cristal on Avenida Centenario as a one-level retail building with a tagged height of 6 m and a recess on the street side. Frame 76 shows an overhang with bays set back below it, 77 shows a partly obscured base and 78 shows a tower near low storefronts. Their relationship to Plaza Cristal remains unresolved.

**Contraste**

The south view in 77 is screened by trees. Neither the oblique white overhang in 76 nor the tower and shops in 78 can be matched securely to both returns of the mapped notch.

**Decisión de modelado**

Retain the footprint, notch and tagged dimensions. Match a clear frontal view and an oblique corner to service way w1274439790 and distinguish two-level Rada Plaza w510258506 and nearby tower footprints. Hold overhang depth, façade, signage and entry connections.

- centro01:76 · [Mapillary 355817370409437](https://www.mapillary.com/app/?pKey=355817370409437) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.015400, -79.475940 · 108.0 m
- centro01:77 · [Mapillary 2798645123627942](https://www.mapillary.com/app/?pKey=2798645123627942) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.015133, -79.476906 · 53.0 m
- centro01:78 · [Mapillary 478414464570335](https://www.mapillary.com/app/?pKey=478414464570335) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.015197, -79.476508 · 62.9 m

~~~sh
python3 field.py feature w386067569
~~~

## Vía España · w1263011216 · CURB01

[w1263011216](https://www.openstreetmap.org/way/1263011216) · 9.018198, -79.493306 · **limited**

**Observación**

Use the open fenced margin and rough gutter cue from CURB01 frame 100 and the paved frontage cue from CURB01 frame 101 only on their matched edges. The views support local variation in the verge and leave sidewalk continuity, runoff connections and culvert openings unresolved.

**Contraste**

The northeast target ray in CURB01 frame 100 fits the avenue axis and shows a broken curb or gutter edge next to a fenced open lot, with a planted edge across the road. The southward target ray in CURB01 frame 101 is closer to a cross-road view and shows a gated built frontage and edge paving. These January 2024 views fit different sightlines near the primary four-lane two-way segment. Fence and access gaps leave the exact frontage limits uncertain. The nearby layer-minus-one culvert w1478718820 v2 and the layer-one footway w1262336719 v1 are mapped separately. Street-edge views leave their physical details unresolved.

**Decisión de modelado**

Keep the mapped lane and direction tags and preserve the service line w1578784935 v1 separately. Check both curbs on foot through the drainage alignment and toward the footbridge to place frontage transitions, verify drainage outlets and identify any genuine sidewalk gaps.

- curb01:100 · [Mapillary 324407560498503](https://www.mapillary.com/app/?pKey=324407560498503) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.018119, -79.493427 · 16.0 m
- curb01:101 · [Mapillary 3662778240703596](https://www.mapillary.com/app/?pKey=3662778240703596) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.018268, -79.493306 · 7.7 m

~~~sh
python3 field.py feature w1263011216
~~~

## Calle Carrara · w180571558 · CURB01

[w180571558](https://www.openstreetmap.org/way/180571558) · 9.018739, -79.481656 · **hold**

**Observación**

Treat the apron in CURB01 frame 96 and the pole and verge breaks in CURB01 frame 97 as nearby evidence with uncertain street assignment. Hold all photo-derived frontage and curb details at the Carrara station.

**Contraste**

Both January 2024 camera positions lie north of mapped stream w1432162298 v1, with southeastward target rays crossing it to the residential way. CURB01 frame 96 is a close view of a solid wall, metal gate and paved apron. CURB01 frame 97 looks obliquely along a street with a textured masonry wall, gates, intermittent grass and poles. The shared frontage cues fit a nearby built edge, but neither image shows the intervening stream or a corner tying it to the far-bank Carrara alignment. The nearby residential Calle 49 B Oeste w180571482 v3 is an alternative lead.

**Decisión de modelado**

Use the mapped residential centerline and retain the separate stream geometry. Check Carrara from both directions on its own bank, with a view back across the stream that ties the camera position to a mapped corner.

- curb01:96 · [Mapillary 1454119538821396](https://www.mapillary.com/app/?pKey=1454119538821396) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.019363, -79.481852 · 72.3 m
- curb01:97 · [Mapillary 814386666790929](https://www.mapillary.com/app/?pKey=814386666790929) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.019084, -79.482466 · 97.0 m

~~~sh
python3 field.py feature w180571558
~~~

## Calle 102 Este · w42064488 · CURB01

[w42064488](https://www.openstreetmap.org/way/42064488) · 9.009229, -79.487343 · **limited**

**Observación**

Use the wall-backed curbside walk and localized shade behind the fence from CURB01 frame 98 only at the visible stretch. Keep the shelter shade and pad edge in CURB01 frame 99 as a separate approach observation pending an exact stop match.

**Contraste**

The northwest target ray of CURB01 frame 98 follows the selected residential way from near its southeast approach. The long solid wall with fence above, palms behind it and curbside walk on the right fit the park-side boundary direction. Its light-looking road surface leaves the asphalt tag unchallenged by a reliable material check. CURB01 frame 99 from January 2024 shows a roofed seating pad with railings and a short level change. Its north-northeast ray starts on the adjoining approach west of the bend, consistent with the separate Avenida 7 1/2 A Sur platform lead n5851480242 v5. The 2020 axial view gives historical evidence for the wall and curb, with current continuity unresolved.

**Decisión de modelado**

Retain tagged asphalt and mapped paths and crossing positions, then check where the walk meets driveways and the bend. Get current reverse and side-on views of both verges, the stop approach and its curb transitions before assigning shelter, ramp or planting details.

- curb01:98 · [Mapillary 470749160816613](https://www.mapillary.com/app/?pKey=470749160816613) · [trackerit2020](https://www.mapillary.com/app/user/trackerit2020) · 2020-10-27 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.009134, -79.487248 · 14.8 m
- curb01:99 · [Mapillary 669850008626163](https://www.mapillary.com/app/?pKey=669850008626163) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.008782, -79.487536 · 53.8 m

~~~sh
python3 field.py feature w42064488
~~~

## Parque Industrial Costa del Este · w1274439792 · EDGE01

[w1274439792](https://www.openstreetmap.org/way/1274439792) · 9.013784, -79.483915 · **hold**

**Observación**

Parque Industrial Costa del Este v9 is a land-use area. On 2024-01-07, EDGE01 37 shows a low frontage and small canopies across a median. EDGE01 38 looks along the street past a rounded façade on the right. In EDGE01 39 trees and glare obscure the junction beyond the island. No view identifies a park gate, yard surface or public route through the lot.

**Contraste**

CENTRO01 had no matched photo. EDGE01 37 cannot verify the earlier Calle 2 frontage question. EDGE01 38 and EDGE01 39 show a rounded building consistent with separate nearby footprints. Its association with the site remains unverified.

**Decisión de modelado**

Retain Calle 3 w1261873110 as a one-way asphalt service road and Calle 2 w42073548 separately. Keep estimated ground distinct from any deck. Require a full boundary and footprint overlay, a Calle 2 view and a reverse Calle 3 view before assigning buildings or connections.

- edge01:37 · [Mapillary 383943751311629](https://www.mapillary.com/app/?pKey=383943751311629) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.014009, -79.483900 · 25.0 m
- edge01:38 · [Mapillary 951182633683844](https://www.mapillary.com/app/?pKey=951182633683844) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.013923, -79.484173 · 32.4 m
- edge01:39 · [Mapillary 2026793671050488](https://www.mapillary.com/app/?pKey=2026793671050488) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.013979, -79.483622 · 38.8 m

~~~sh
python3 field.py feature w1274439792
~~~

## Avenida 6 Sur · w621297138 · LOCAL01

[w621297138](https://www.openstreetmap.org/way/621297138) · 9.024758, -79.476599 · **limited**

**Observación**

LOCAL01 186 and 187 show a planted splitter with a rounded yellow curb nose and adjoining paved passages.

**Contraste**

LOCAL01 186 looks SW along the bend. LOCAL01 187 looks back toward the corner, with the same white building and yellow-edged planting visible from the other side. The views support a local island but do not resolve the extent of the OSM one-way section.

**Decisión de modelado**

Give the visible island nose a raised curb and planted interior. End the island treatment where its continuation disappears from view. Check the far end, any pedestrian cut-through and the signed travel direction at the next junction.

- local01:186 · [Mapillary 826916132727642](https://www.mapillary.com/app/?pKey=826916132727642) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.024848, -79.476396 · 24.4 m
- local01:187 · [Mapillary 1502893256932271](https://www.mapillary.com/app/?pKey=1502893256932271) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.024603, -79.476666 · 18.6 m

~~~sh
python3 field.py feature w621297138
~~~

## Calle 3 · w749970390 · LOCAL01

[w749970390](https://www.openstreetmap.org/way/749970390) · 9.015916, -79.486236 · **hold**

**Observación**

The lanes in LOCAL01 188 and the fenced edge in LOCAL01 189 are unplaced context for the OSM one-way Calle 3 sample.

**Contraste**

LOCAL01 188 from 2021 looks SE at a broad traffic approach near the mapped junction. LOCAL01 189 from 2018 looks back through a fence beside a barrier and a higher-looking roadway. The parallel lines on the diagram and lack of a shared curb anchor prevent a reliable way match or a claim of change.

**Decisión de modelado**

Hold lane, sidewalk and grade edits. Check the approach from inside Calle 3 and obtain a side view that separates its pavement from adjoining ramps and identifies a common junction corner.

- local01:188 · [Mapillary 430582298681603](https://www.mapillary.com/app/?pKey=430582298681603) · [edward](https://www.mapillary.com/app/user/edward) · 2021-10-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.016106, -79.486339 · 23.8 m
- local01:189 · [Mapillary 301097104904573](https://www.mapillary.com/app/?pKey=301097104904573) · [edward](https://www.mapillary.com/app/user/edward) · 2018-10-12 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.015722, -79.486132 · 24.4 m

~~~sh
python3 field.py feature w749970390
~~~

## Avenida Santa Elena · w179837872 · LOCAL01

[w179837872](https://www.openstreetmap.org/way/179837872) · 9.012034, -79.493453 · **limited**

**Observación**

LOCAL01 190 shows a wet gutter beside the paved industrial frontage and a grassy verge across the road. LOCAL01 191 corroborates the tree belt and overhead utilities.

**Contraste**

LOCAL01 190 looks NE with industrial aprons on the left and trees on the right, consistent with the mapped NW footprints. LOCAL01 191 reverses that arrangement looking SW, though glare hides much of its curb detail. The pair fits the OSM two-way axis.

**Decisión de modelado**

Keep the NW gutter and driveway surfaces distinct from the shaded SE grass verge. Stop the edge treatment at the nearest obscured junction. Check drainage outlets and pedestrian continuity in a lower-glare view.

- local01:190 · [Mapillary 1062431511632153](https://www.mapillary.com/app/?pKey=1062431511632153) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.011914, -79.493691 · 29.4 m
- local01:191 · [Mapillary 356901457233210](https://www.mapillary.com/app/?pKey=356901457233210) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.012223, -79.493253 · 30.4 m

~~~sh
python3 field.py feature w179837872
~~~

## Calle Puente Del Rey · w619180334 · LOCAL01

[w619180334](https://www.openstreetmap.org/way/619180334) · 9.010306, -79.484984 · **hold**

**Observación**

LOCAL01 192 and 193 give historical frontage context only. The OSM asphalt tag does not establish current curb or walking conditions.

**Contraste**

LOCAL01 192 from 2015 faces east along a residential street consistent with the mapped axis, but shadows obscure the curb and junction. Same-day LOCAL01 193 is oblique to a fenced frontage and does not securely tie its roadside edge to the station.

**Decisión de modelado**

Keep the pinned asphalt alignment and defer frontage, drainage and curb additions. Verify the mapped north-side junction in current paired views and follow its curb return into the visible reach.

- local01:192 · [Mapillary 351743419707981](https://www.mapillary.com/app/?pKey=351743419707981) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-15 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.010309, -79.485173 · 20.8 m
- local01:193 · [Mapillary 183686820287970](https://www.mapillary.com/app/?pKey=183686820287970) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-15 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.010377, -79.484866 · 15.1 m

~~~sh
python3 field.py feature w619180334
~~~

## Avenida 6 Sur · w621300790 · LOCAL01

[w621300790](https://www.openstreetmap.org/way/621300790) · 9.019308, -79.481998 · **limited**

**Observación**

LOCAL01 194 shows a yellow curb returning at the junction, a tree in the divider and a concrete frontage apron. LOCAL01 195 shows a shaded planted curb and overhead utilities. Neither view resolves a ramp or dedicated bicycle separation.

**Contraste**

LOCAL01 194 looks northeast near a break in the divider, while 195 looks back southwest. Both show a planted curb on the image left. The OSM v3 diagram shows parallel ways by the junction and tags the target secondary and one-way. The virtual headings and curb positions leave the carriageway match open.

**Decisión de modelado**

Use a local curb return and tree shade after confirming the carriageway against the mapped junction and divider break. End the detail at the visible curb limits. Verify the apron-to-sidewalk transition and ramp positions before extending the treatment or setting dimensions.

- local01:194 · [Mapillary 2533147216865140](https://www.mapillary.com/app/?pKey=2533147216865140) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.019226, -79.482169 · 20.9 m
- local01:195 · [Mapillary 814240753971867](https://www.mapillary.com/app/?pKey=814240753971867) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.019493, -79.481825 · 27.9 m

~~~sh
python3 field.py feature w621300790
~~~

## Calle 93 C Este · w619171818 · LOCAL01

[w619171818](https://www.openstreetmap.org/way/619171818) · 9.007199, -79.492144 · **hold**

**Observación**

LOCAL01 196 shows a white edge line beside a rough concrete apron and yellow transverse markings ahead. LOCAL01 197 shows a hedge behind a narrow paved edge and only part of a yellow marking. The marking type, curb transition and grade are unverified.

**Contraste**

LOCAL01 196 looks roughly north along asphalt, consistent with the approach from the angled junction in the OSM v3 diagram. The roughly south-facing fixed frame 197 looks across a frontage and gives no clear view along the target or of the mapped junction. The two views do not establish that the yellow markings are at the same spot.

**Decisión de modelado**

Retain the mapped asphalt. Hold added geometry until an along-street-level photo ties the apron to the mapped corner. If confirmed, end the apron at the visible frontage break and check both approaches for a ramp, drainage edge and any raised profile before modeling the markings.

- local01:196 · [Mapillary 1066949461222632](https://www.mapillary.com/app/?pKey=1066949461222632) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.007021, -79.492169 · 19.9 m
- local01:197 · [Mapillary 892817095815208](https://www.mapillary.com/app/?pKey=892817095815208) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.007411, -79.492139 · 23.4 m

~~~sh
python3 field.py feature w619171818
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
