[Juan Díaz](README.md) · [#153](https://github.com/Rolilink/open-pty/issues/153)

# Juan Díaz · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Calle 4a · w179989929 · CURB01

[w179989929](https://www.openstreetmap.org/way/179989929) · 9.044201, -79.439409 · **hold**

**Observación**

CURB01 frame 138 supports a grassy fenced edge in its immediate view. CURB01 frame 139 shows a different curb and building-edge treatment in the vicinity. Their relative positions at the selected station remain unresolved.

**Contraste**

On 2024-01-08 CURB01 frame 138, near the selected line to the southwest, looks across an asphalt edge with a white marking toward grass, mesh fencing and a low masonry base. CURB01 frame 139, farther northwest, looks along a painted bend past shaded masonry frontages and overhead wires. Its sightline approaches from the side of the northeast–southwest target and may follow adjacent Calle 5a. The matching date and paved edges do not establish a shared corner or frontage. OSM v8 tags a paved residential way and maps Calle 5a separately.

**Decisión de modelado**

Use the tagged alignment and paved residential surface. Hold frontage, eaves, gate line, poles and sidewalk details. Take a walk-level view from the selected bend in each direction and a side-on view tying the fence and corner to the way.

- curb01:138 · [Mapillary 412001625006211](https://www.mapillary.com/app/?pKey=412001625006211) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.044081, -79.439475 · 15.2 m
- curb01:139 · [Mapillary 2376633385875327](https://www.mapillary.com/app/?pKey=2376633385875327) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.044722, -79.439678 · 64.8 m

~~~sh
python3 field.py feature w179989929
~~~

## Avenida José Agustín Arango · w1257544913 · CURB01

[w1257544913](https://www.openstreetmap.org/way/1257544913) · 9.045350, -79.450386 · **limited**

**Observación**

Use the directional difference between the span approach in CURB01 frame 140 and the signal approach in CURB01 frame 141. Treat the visible pavement change, poles and planting as local cues. Crossing paint, curb transitions, cycle separation and stop shelter shade are unresolved.

**Contraste**

CURB01 frame 140 (2024-01-05) looks roughly east toward a pedestrian span, with palms on the left and a broad changed surface and traffic on the right. CURB01 frame 141 (2024-01-06) looks roughly west toward signals, with palm planting on the right and traffic to the left. This reversal fits the east span and west junction in the diagram. OSM v3 gives two one-way asphalt lanes on the selected way, with a separately mapped two-lane carriageway, nearby links, a crossing node and the layer-1 footbridge with steps. The roadway visible in either frame can include adjoining lanes or approaches.

**Decisión de modelado**

Keep the mapped carriageways, links, signal and pedestrian routes separate. Verify the surface break and lane assignment across the road with a curb-to-curb view. Check both bridge landings, the signal corner and any stop from sidewalk level before detailing.

- curb01:140 · [Mapillary 1726666724409195](https://www.mapillary.com/app/?pKey=1726666724409195) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.045341, -79.450505 · 13.1 m
- curb01:141 · [Mapillary 1089771768712360](https://www.mapillary.com/app/?pKey=1089771768712360) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.045367, -79.450256 · 14.5 m

~~~sh
python3 field.py feature w1257544913
~~~

## Avenida Costanera · w386419803 · CURB01

[w386419803](https://www.openstreetmap.org/way/386419803) · 9.041420, -79.421812 · **limited**

**Observación**

Use a curb-bounded planted median with spaced palms on the depicted approach. CURB01 frame 142 shows the rounded tip and a light pole, while CURB01 frame 143 shows the driveway-side curb return. Neither angle establishes the bridge edges, runoff outlets or shelter at the mapped stop.

**Contraste**

Both frames are from 2024-01-05. CURB01 frame 142 looks from the south across a rounded yellow curb, dry ground and palms toward a forecourt. CURB01 frame 143 looks along the southwest-bound carriageway with the palm divider on the left and the forecourt and curb interruption on the right. The shared frontage and swapped viewing geometry fit the divided approach. OSM v8 tags a one-way asphalt tertiary way, with the paired carriageway and separate layer-1 bridge reach near mapped water.

**Decisión de modelado**

Limit the median and curb treatment to the observed approach. Keep the tagged bridge and water alignments distinct. Check both curb lines at the roundabout and driveway, then take a side view from each bank and a stop-level view before adding drainage, deck or pedestrian access details.

- curb01:142 · [Mapillary 1641380239728969](https://www.mapillary.com/app/?pKey=1641380239728969) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.041293, -79.421842 · 14.4 m
- curb01:143 · [Mapillary 1063944158058633](https://www.mapillary.com/app/?pKey=1063944158058633) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.041458, -79.421704 · 12.7 m

~~~sh
python3 field.py feature w386419803
~~~

## Ciudad Deportiva Irving Saladino · w317524067 · EAST01

[w317524067](https://www.openstreetmap.org/way/317524067) · 9.032487, -79.466478 · **hold**

**Observación**

OSM v16 maps Ciudad Deportiva Irving Saladino as a sports centre. The sample lists nearby sports, vegetation and water records but leaves their boundaries and relationship to the site unresolved.

**Contraste**

The leisure=sports_centre polygon fills the crop. The nearby water listing for r9527264 supplies no descriptive tags, and this row has no matched frame.

**Decisión de modelado**

Preserve the site extent and use. Check full outlines before assigning facilities or water edges. Hold building forms, entrances and internal paths for perimeter and overview evidence.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w317524067
~~~

## Atrio Mall · w1286840093 · EAST01

[w1286840093](https://www.openstreetmap.org/way/1286840093) · 9.022019, -79.462592 · **limited**

**Observación**

OSM v3 records six levels at Atrio Mall. January 2024 frames 1–2 from the northwest show a pale wall and a projecting upper volume above a shaded opening. Frame 0 from the southwest shows blue glazing whose connection to the mall is uncertain.

**Contraste**

Trees screen the lower bays in frames 1–2. The blue glazing in frame 0 is closest to the camera on the southern approach, where the plan shows another building.

**Decisión de modelado**

Retain the footprint, level count and one-way service way w1316546239. Match the west wall return from both approaches before assigning glazing, recess depth or entrances. Hold roof and east elevation details.

- east01:0 · [Mapillary 962919778636791](https://www.mapillary.com/app/?pKey=962919778636791) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.021165, -79.462889 · 99.9 m
- east01:1 · [Mapillary 1871892823303838](https://www.mapillary.com/app/?pKey=1871892823303838) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.022467, -79.463207 · 83.8 m
- east01:2 · [Mapillary 2739925029494195](https://www.mapillary.com/app/?pKey=2739925029494195) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.022677, -79.463148 · 95.0 m

~~~sh
python3 field.py feature w1286840093
~~~

## El Crisol · w684868248 · EAST01

[w684868248](https://www.openstreetmap.org/way/684868248) · 9.043723, -79.471660 · **limited**

**Observación**

Frames 3–5 support a curved canopy with exposed ribs, crosswise station volume, piers and open pavement below. Frame 3 is from 2025 and frames 4–5 from 2024. The plan separates Avenida Domingo Díaz, rail bridge w618627370, platform w684887084 and nearby steps w1259213333.

**Contraste**

Frame 3 from the southwest in 2025 and frames 4–5 from the northeast in 2024 distinguish the ribbed canopy and transverse volume from the longitudinal rail deck.

**Decisión de modelado**

Keep the layer 2 station and rail bridge w618627370 clear of road w81947016. Trace steps w1259213333 to their endpoints before linking platform w684887084. Hold landing heights and measured clearance.

- east01:3 · [Mapillary 683390911010413](https://www.mapillary.com/app/?pKey=683390911010413) · [edward](https://www.mapillary.com/app/user/edward) · 2025-04-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.043380, -79.472324 · 82.3 m
- east01:4 · [Mapillary 1361281978014005](https://www.mapillary.com/app/?pKey=1361281978014005) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.044221, -79.471090 · 83.5 m
- east01:5 · [Mapillary 1833362573743660](https://www.mapillary.com/app/?pKey=1833362573743660) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.044361, -79.471273 · 82.4 m

~~~sh
python3 field.py feature w684868248
~~~

## Plaza Conquistador · w415671903 · EAST01

[w415671903](https://www.openstreetmap.org/way/415671903) · 9.040115, -79.475015 · **limited**

**Observación**

OSM v2 maps three levels and two large frontage recesses. January 2024 frames 6 and 8 show a low retail frontage with a projecting peaked canopy across the road. Frame 7 shows parking and a grass verge along the corridor. The visible roofline cannot resolve the level count.

**Contraste**

Frame 7 shows marked bays from the west but does not locate parking in both footprint recesses. Piers interrupt the more distant views in frames 6 and 8.

**Decisión de modelado**

Preserve both recesses. Trace service way w747879042 separately from layer 1 footbridge w1260637092 and check the steps w387188450. Hold parking extents, canopy depth and entrances until the frontage corners match.

- east01:6 · [Mapillary 3710722692500045](https://www.mapillary.com/app/?pKey=3710722692500045) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.041129, -79.475913 · 149.5 m
- east01:7 · [Mapillary 1150118083031823](https://www.mapillary.com/app/?pKey=1150118083031823) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.040105, -79.476403 · 152.7 m
- east01:8 · [Mapillary 1208614960122388](https://www.mapillary.com/app/?pKey=1208614960122388) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.041704, -79.474849 · 176.6 m

~~~sh
python3 field.py feature w415671903
~~~

## Ciudad Deportiva Irving Saladino · w317524067 · EDGE01

[w317524067](https://www.openstreetmap.org/way/317524067) · 9.034593, -79.472789 · **hold**

**Observación**

On 2024-01-07, EDGE01 53 shows vertical bars between pale posts beside a grassy verge. EDGE01 54 shows crossing stripes near the fence. The side junction in EDGE01 55 does not establish entry to Ciudad Deportiva Irving Saladino.

**Contraste**

EDGE01 53 and EDGE01 54 show fencing from opposite approaches. Trees screen the grounds and a vehicle obscures the near corner in EDGE01 55. No view identifies a public gate.

**Decisión de modelado**

Keep the OSM v16 sports-centre area separate from mapped paths and surface crossings. Seek a continuous curb-to-gate view and a full plan before linking paths, facilities or water features.

- edge01:53 · [Mapillary 3199726310172285](https://www.mapillary.com/app/?pKey=3199726310172285) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.034499, -79.472969 · 22.3 m
- edge01:54 · [Mapillary 1472592076800747](https://www.mapillary.com/app/?pKey=1472592076800747) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.034822, -79.472803 · 25.5 m
- edge01:55 · [Mapillary 1352897615358899](https://www.mapillary.com/app/?pKey=1352897615358899) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.034674, -79.472956 · 20.5 m

~~~sh
python3 field.py feature w317524067
~~~

## Calle 5a · w561660707 · LOCAL01

[w561660707](https://www.openstreetmap.org/way/561660707) · 9.044057, -79.433470 · **limited**

**Observación**

362 shows white pavement edge lines beside grass and paved driveway cuts. 363 shows a rounded junction edge beside a grassy corner.

**Contraste**

LOCAL01 362 looks south-southeast along the residential way. The northwesterly opening in 363 is consistent with the mapped southern junction, though the fixed view is oblique.

**Decisión de modelado**

Add edge lines on the visible approach and curve the pavement edge around the grassy corner. Stop at the junction and check the opposite curb and pedestrian continuity from a view across the mouth.

- local01:362 · [Mapillary 4102974289930188](https://www.mapillary.com/app/?pKey=4102974289930188) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.044277, -79.433557 · 26.1 m
- local01:363 · [Mapillary 990631772069728](https://www.mapillary.com/app/?pKey=990631772069728) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.043884, -79.433374 · 21.9 m

~~~sh
python3 field.py feature w561660707
~~~

##  · w179997638 · LOCAL01

[w179997638](https://www.openstreetmap.org/way/179997638) · 9.040862, -79.446372 · **limited**

**Observación**

364 shows short concrete frontage strips and a rough verge. 365 shows an unmarked paved reach with driveway slabs and grass at the edge.

**Contraste**

LOCAL01 364 looks nearly south and 365 nearly north along the mapped straight paved residential way. The mapped side openings are less clear than the through alignment.

**Decisión de modelado**

Keep the visible pavement unmarked and break the concrete edging at the visible driveway cuts. Stop before the side openings and check whether any strip continues as a public walk or crosses a drain.

- local01:364 · [Mapillary 230131600170292](https://www.mapillary.com/app/?pKey=230131600170292) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.041042, -79.446398 · 20.1 m
- local01:365 · [Mapillary 1124419751886417](https://www.mapillary.com/app/?pKey=1124419751886417) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.040607, -79.446324 · 28.7 m

~~~sh
python3 field.py feature w179997638
~~~

## Avenida Domingo Díaz · w81816510 · LOCAL01

[w81816510](https://www.openstreetmap.org/way/81816510) · 9.055605, -79.437120 · **limited**

**Observación**

366 and 367 show a concrete deck on piers beside marked asphalt lanes. 367 also shows a crossing structure ahead, outside the immediate road sample.

**Contraste**

LOCAL01 366 looks northeast with the viaduct on the left. 367 looks southwest with it on the right. The reverse-facing view may be on the opposite carriageway of this mapped three-lane one-way road.

**Decisión de modelado**

Keep three lanes on the pinned carriageway. Place the visible viaduct and piers along the median alignment and keep the space below open. Verify the carriageway match, deck clearance and crossing connections before extending.

- local01:366 · [Mapillary 257740477419275](https://www.mapillary.com/app/?pKey=257740477419275) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.055499, -79.437336 · 26.5 m
- local01:367 · [Mapillary 742020568057424](https://www.mapillary.com/app/?pKey=742020568057424) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.055674, -79.437001 · 15.1 m

~~~sh
python3 field.py feature w81816510
~~~

## Calle 129 Este · w1238115697 · LOCAL01

[w1238115697](https://www.openstreetmap.org/way/1238115697) · 9.043256, -79.443615 · **hold**

**Observación**

368 shows a curb and paved walk in the fixed view. 369 shows a curved verge. Neither detail has a confirmed position on the target.

**Contraste**

LOCAL01 368 faces across a frontage with little road axis visible. 369 looks around a bend that cannot be tied to the orange reach or the mapped southern junction.

**Decisión de modelado**

Keep the pinned road geometry. Defer the walk and corner treatment until an along-way view shows the mapped junction and both curb returns.

- local01:368 · [Mapillary 402055469484730](https://www.mapillary.com/app/?pKey=402055469484730) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.043452, -79.443660 · 22.2 m
- local01:369 · [Mapillary 3245019825635569](https://www.mapillary.com/app/?pKey=3245019825635569) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.042992, -79.443555 · 30.0 m

~~~sh
python3 field.py feature w1238115697
~~~

## Avenida A · w619191255 · LOCAL01

[w619191255](https://www.openstreetmap.org/way/619191255) · 9.036509, -79.476331 · **limited**

**Observación**

370 shows paved frontage cuts and verge patches. 371 shows an open gutter beside the left curb and a paved frontage strip behind it.

**Contraste**

LOCAL01 370 looks southeast and 371 northwest along the diagonal tertiary way. Both show asphalt and a yellow center marking consistent with the mapped avenue.

**Decisión de modelado**

Add the yellow center marking where visible. Keep the gutter visible beside the raised frontage strip in 371, ending at the last clear edge. Check its treatment at the next side street.

- local01:370 · [Mapillary 1050688643089937](https://www.mapillary.com/app/?pKey=1050688643089937) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.036683, -79.476438 · 22.5 m
- local01:371 · [Mapillary 355758940844535](https://www.mapillary.com/app/?pKey=355758940844535) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.036312, -79.476185 · 27.1 m

~~~sh
python3 field.py feature w619191255
~~~

##  · w180575181 · LOCAL01

[w180575181](https://www.openstreetmap.org/way/180575181) · 9.029131, -79.443343 · **limited**

**Observación**

372 and 373 show yellow center dashes and white edge lines. 373 shows a curb-separated paved strip beside the fence on the green side.

**Contraste**

LOCAL01 372 looks northwest with the parking podium on the left. 373 looks southeast with it on the right. The reversed sides fit the mapped bend and the green strip toward the water.

**Decisión de modelado**

Add the lane markings and the visible curb and paved strip on the green side. End the strip where its edge becomes unclear. Check its connection to the mapped paths and leave the podium geometry for landmark review.

- local01:372 · [Mapillary 1451567298900874](https://www.mapillary.com/app/?pKey=1451567298900874) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.028883, -79.443187 · 32.4 m
- local01:373 · [Mapillary 405026129060362](https://www.mapillary.com/app/?pKey=405026129060362) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.029399, -79.443474 · 33.0 m

~~~sh
python3 field.py feature w180575181
~~~

## Balmoral · w619207125 · LOCAL01

[w619207125](https://www.openstreetmap.org/way/619207125) · 9.013498, -79.459098 · **limited**

**Observación**

374 shows a rounded curb beside a low planted island. 375 shows open pavement at the approach with planting set back along its edges.

**Contraste**

LOCAL01 374 looks west along the short one-way spur. 375 looks southwest across the junction and shows more of the approach than of the orange segment. The visible pavement is consistent with tagged concrete.

**Decisión de modelado**

Shape the curved curb and low island at the visible entrance. Stop at the junction mouth and check how the island relates to the mapped footpath and the one-way spur before joining the paving.

- local01:374 · [Mapillary 1454093945227473](https://www.mapillary.com/app/?pKey=1454093945227473) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.013456, -79.458864 · 26.1 m
- local01:375 · [Mapillary 706954981546266](https://www.mapillary.com/app/?pKey=706954981546266) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.013694, -79.458815 · 37.9 m

~~~sh
python3 field.py feature w619207125
~~~

## Puerta Del Mar · w81107463 · LOCAL01

[w81107463](https://www.openstreetmap.org/way/81107463) · 9.010979, -79.459836 · **limited**

**Observación**

376 shows a rounded curb around a raised lawn with palms. 377 shows the concrete approach toward a set-back roofed entrance.

**Contraste**

LOCAL01 376 looks north-northwest obliquely across the mouth. 377 looks north-northeast into the approach. Both show the same palm-lined corner, with the inland segment screened by the entrance.

**Decisión de modelado**

Form the curved curb and lawn at the visible junction. Stop the entrance treatment at the roofed structure and check the curb transition and pedestrian route past it before extending inland.

- local01:376 · [Mapillary 1940128263074888](https://www.mapillary.com/app/?pKey=1940128263074888) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.010779, -79.459741 · 24.5 m
- local01:377 · [Mapillary 299679776534339](https://www.mapillary.com/app/?pKey=299679776534339) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.010748, -79.459907 · 26.6 m

~~~sh
python3 field.py feature w81107463
~~~

## Avenida Centenario · w619207128 · LOCAL01

[w619207128](https://www.openstreetmap.org/way/619207128) · 9.014143, -79.458873 · **limited**

**Observación**

LOCAL01 378 shows a pale paved apron at the side connection. 379 shows a raised grassy strip with trimmed shrubs and a shaded wall-side verge.

**Contraste**

The north and south rays follow the straight OSM way. The palm-lined wall and planted strip trade sides between 378 and 379, supporting the match. The pale apron in 378 leaves the exact surface change unclear despite the asphalt tag.

**Decisión de modelado**

Model the planted curb and its shade along the straight reach. Stop at the apron and verify the curb return and pedestrian crossing treatment before joining the side connection.

- local01:378 · [Mapillary 320718057570405](https://www.mapillary.com/app/?pKey=320718057570405) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.013942, -79.458851 · 22.3 m
- local01:379 · [Mapillary 1248807036053464](https://www.mapillary.com/app/?pKey=1248807036053464) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.014294, -79.458906 · 17.0 m

~~~sh
python3 field.py feature w619207128
~~~

## Avenida José Agustín Arango · w561543519 · LOCAL01

[w561543519](https://www.openstreetmap.org/way/561543519) · 9.047778, -79.440233 · **limited**

**Observación**

LOCAL01 380 shows a paved frontage opening by a fenced setback. 381 shows a curbside grass strip and paved walk, plus overhead utility lines.

**Contraste**

The northeast and southwest rays follow the mapped Arango corridor. Frame 380 looks obliquely across a broad paved access, while 381 looks along the lanes past a low divider. The one-way tag describes the selected way and the views do not fix both curb ties.

**Decisión de modelado**

Break the frontage curb at the visible paved opening and place the walk behind the grass strip where 381 shows it. Stop at the obscured access edges and verify the walk tie-in and divider ends from a direct curbside view.

- local01:380 · [Mapillary 1132447911323818](https://www.mapillary.com/app/?pKey=1132447911323818) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.047647, -79.440392 · 22.7 m
- local01:381 · [Mapillary 1615402359259766](https://www.mapillary.com/app/?pKey=1615402359259766) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.047897, -79.440081 · 21.3 m

~~~sh
python3 field.py feature w561543519
~~~

## Avenida San Agustín · w42185800 · LOCAL01

[w42185800](https://www.openstreetmap.org/way/42185800) · 9.018825, -79.460437 · **limited**

**Observación**

LOCAL01 382 shows a rounded curb beside a grass verge and fenced setback at the opening. 383 shows a shaded wall-side verge and a painted road centerline.

**Contraste**

The fixed views follow the mapped residential axis in opposite directions. The corner opening on the right in northbound 382 is consistent with the east-side connection. Southbound 383 confirms a different edge with a palm-lined wall. Neither fixes the crossing at the station.

**Decisión de modelado**

Shape the visible corner return beside the opening and set the fence behind the verge. Stop the return at the hidden far corner and verify the mapped footpath tie-in and any curb ramps from pedestrian height.

- local01:382 · [Mapillary 366910904756042](https://www.mapillary.com/app/?pKey=366910904756042) · [youthmappersup](https://www.mapillary.com/app/user/youthmappersup) · 2018-01-21 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.018632, -79.460500 · 22.4 m
- local01:383 · [Mapillary 134281708726797](https://www.mapillary.com/app/?pKey=134281708726797) · [youthmappersup](https://www.mapillary.com/app/user/youthmappersup) · 2018-01-21 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.019099, -79.460355 · 31.6 m

~~~sh
python3 field.py feature w42185800
~~~

## Calle Costa Dorada · w29408199 · LOCAL01

[w29408199](https://www.openstreetmap.org/way/29408199) · 9.024405, -79.464896 · **limited**

**Observación**

LOCAL01 384 and 385 show low road divider blocks, with individual blocks clearest in 385. 385 also shows an outer paved walk beside dense vegetation.

**Contraste**

The westward and east-southeast rays broadly follow the mapped bend. Road barriers swap sides between 384 and 385, consistent with a divider. Glare in 384 obscures the edge and the one-way drawing does not establish where the barrier run ends.

**Decisión de modelado**

Place individual divider blocks only along the visible run and retain the outer curb and walk visible in 385. Stop before the blind bend and verify the barrier ends and any pedestrian opening.

- local01:384 · [Mapillary 1097816817962281](https://www.mapillary.com/app/?pKey=1097816817962281) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.024462, -79.464685 · 24.0 m
- local01:385 · [Mapillary 2654879508014741](https://www.mapillary.com/app/?pKey=2654879508014741) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.024506, -79.465098 · 24.8 m

~~~sh
python3 field.py feature w29408199
~~~

## Avenida las Costas · w619207109 · LOCAL01

[w619207109](https://www.openstreetmap.org/way/619207109) · 9.017927, -79.466280 · **limited**

**Observación**

LOCAL01 386 shows a driveway apron interrupting a wall frontage. 387 shows a curbed grass margin with palms and shade trees along the bend.

**Contraste**

The fixed views are consistent with looking back south and ahead north along the OSM bend. Frame 386 looks across the curve toward a gated opening, while 387 looks along the road between walls. The entrance tie and present-day layout remain uncertain in this 2015 pair.

**Decisión de modelado**

Model the visible verge on the bend as a short strip and leave the apron tie provisional. Stop at the wall opening and verify the current curb and gate alignment from a newer view along the same edge.

- local01:386 · [Mapillary 830597380867087](https://www.mapillary.com/app/?pKey=830597380867087) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-15 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.018130, -79.466176 · 25.1 m
- local01:387 · [Mapillary 676975560375895](https://www.mapillary.com/app/?pKey=676975560375895) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-15 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.017662, -79.466243 · 29.6 m

~~~sh
python3 field.py feature w619207109
~~~

## Avenida Centenario · w619207124 · LOCAL01

[w619207124](https://www.openstreetmap.org/way/619207124) · 9.017029, -79.460147 · **limited**

**Observación**

LOCAL01 388 shows the raised planted divider with shrubs and a lamp on a pedestal. 389 shows a pale jointed lane surface and a curb-separated walk on the wall side.

**Contraste**

The eastward and northwestward rays broadly follow the bend. Frame 388 looks obliquely across a planted divider and 389 looks along a lane with the divider at left. The paving in 389 looks jointed, so the asphalt tag alone cannot resolve the finish at this station.

**Decisión de modelado**

Follow the visible divider curve and place the pedestal inside the planted edge. Stop both curb runs at the obscured junction and verify the pavement material and the mapped footpath connection there.

- local01:388 · [Mapillary 1205880343738572](https://www.mapillary.com/app/?pKey=1205880343738572) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.017045, -79.460327 · 19.9 m
- local01:389 · [Mapillary 1549792559152955](https://www.mapillary.com/app/?pKey=1549792559152955) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.016924, -79.460031 · 17.2 m

~~~sh
python3 field.py feature w619207124
~~~

## Calle 124 Este · w29408331 · LOCAL01

[w29408331](https://www.openstreetmap.org/way/29408331) · 9.037194, -79.462999 · **limited**

**Observación**

LOCAL01 390 shows the paved apron at the multistory frontage. 391 shows a curb, grass buffer and walk along the same frontage, plus overhead lines.

**Contraste**

The southeast and northwest rays follow the OSM diagonal. The multistory frontage swaps from right in 390 to left in 391, consistent with the mapped southwest block. The opposite strip is partly hidden by fence and poles.

**Decisión de modelado**

Join the frontage walk to the visible apron and retain the grass buffer outside the opening. Stop where fences obscure the pedestrian edge and verify the driveway curb transition before adding ramps or extending the walk.

- local01:390 · [Mapillary 1418091195482468](https://www.mapillary.com/app/?pKey=1418091195482468) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.037302, -79.463152 · 20.6 m
- local01:391 · [Mapillary 448823841157206](https://www.mapillary.com/app/?pKey=448823841157206) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.037015, -79.462775 · 31.6 m

~~~sh
python3 field.py feature w29408331
~~~

## Calle Teheran · w180571495 · LOCAL01

[w180571495](https://www.openstreetmap.org/way/180571495) · 9.026130, -79.472533 · **hold**

**Observación**

LOCAL01 392 shows a raised planted divider. 393 shows yellow hatching at its nose. These details support the cross-street approach only.

**Contraste**

Both frames are dominated by the tree and median on the cross street. The southwest and east-southeast rays approach the mapped southern mouth obliquely, and neither establishes both curb returns or the alignment into the residential branch.

**Decisión de modelado**

Hold Calle Teheran geometry changes at the junction. Check a view looking directly south into the branch and one looking out from it to verify both curb returns and the pedestrian connection.

- local01:392 · [Mapillary 812381333730266](https://www.mapillary.com/app/?pKey=812381333730266) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.026266, -79.472410 · 20.3 m
- local01:393 · [Mapillary 1900279087075718](https://www.mapillary.com/app/?pKey=1900279087075718) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.026177, -79.472639 · 12.8 m

~~~sh
python3 field.py feature w180571495
~~~

## Calle Principal Los Jemelos · w620934169 · LOCAL01

[w620934169](https://www.openstreetmap.org/way/620934169) · 9.026558, -79.471499 · **limited**

**Observación**

LOCAL01 394–395 show a raised grassy median with trees along the visible bend and a paved frontage apron in 394.

**Contraste**

LOCAL01 394 and 395 show asphalt beside a planted divider on opposite sides of the view, consistent with the parallel road lines and opposing rays. OSM v6 tags the selected way as one-way.

**Decisión de modelado**

Follow the pinned carriageway lines and add the raised planted median through the visible bend only. Verify carriageway assignment and the median opening at the junction before forming its end.

- local01:394 · [Mapillary 276753482097722](https://www.mapillary.com/app/?pKey=276753482097722) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.026515, -79.471703 · 22.9 m
- local01:395 · [Mapillary 1136253070786231](https://www.mapillary.com/app/?pKey=1136253070786231) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.026565, -79.471291 · 22.9 m

~~~sh
python3 field.py feature w620934169
~~~

## Avenida 8 G Sur · w561660653 · LOCAL01

[w561660653](https://www.openstreetmap.org/way/561660653) · 9.038559, -79.445726 · **limited**

**Observación**

LOCAL01 396 shows sloped concrete access aprons. LOCAL01 397 shows a grassy edge and exposed drainage openings beside the pavement and driveway slabs.

**Contraste**

LOCAL01 396 looks across the asphalt toward frontage despite the along-way ray. LOCAL01 397 looks along the OSM v7 axis with a marked edge. Their different angles and dates leave any change in walkway continuity unresolved.

**Decisión de modelado**

Model the visible grass verge, drainage openings and driveway crossings from 397. Stop at screened frontages and verify the corner curb and pedestrian connection at the mapped side street.

- local01:396 · [Mapillary 700233282239117](https://www.mapillary.com/app/?pKey=700233282239117) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.038506, -79.445923 · 22.5 m
- local01:397 · [Mapillary 2514959852269405](https://www.mapillary.com/app/?pKey=2514959852269405) · [edward](https://www.mapillary.com/app/user/edward) · 2026-06-30 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.038628, -79.445567 · 19.1 m

~~~sh
python3 field.py feature w561660653
~~~

## Calle Principal · w561660725 · LOCAL01

[w561660725](https://www.openstreetmap.org/way/561660725) · 9.048329, -79.436185 · **limited**

**Observación**

LOCAL01 398 shows an open-sided canopy against a wall beside a rough road margin. LOCAL01 399 shows a grassy margin and a concrete access slab.

**Contraste**

LOCAL01 398 and 399 look along the straight OSM v10 asphalt axis in opposite directions. Tall slender trees switch sides between views, supporting the alignment. The side-street corners are unclear.

**Decisión de modelado**

Set the small open canopy against the wall on the visible frontage and preserve the rough margin beside it. Check the canopy footprint and public access before extending a paved walking strip to either corner.

- local01:398 · [Mapillary 2179828602837768](https://www.mapillary.com/app/?pKey=2179828602837768) · [edward](https://www.mapillary.com/app/user/edward) · 2026-06-30 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.048488, -79.436312 · 22.4 m
- local01:399 · [Mapillary 999024932766357](https://www.mapillary.com/app/?pKey=999024932766357) · [edward](https://www.mapillary.com/app/user/edward) · 2026-06-30 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.048140, -79.436023 · 27.5 m

~~~sh
python3 field.py feature w561660725
~~~

## Calle Turquia · w180571548 · LOCAL01

[w180571548](https://www.openstreetmap.org/way/180571548) · 9.030649, -79.470231 · **limited**

**Observación**

LOCAL01 400 shows a raised curb wrapping the palm-shaded corner. LOCAL01 401 shows gated frontages with shallow verges and overhead lines.

**Contraste**

LOCAL01 400 shows a curving curb and 401 looks along an asphalt street with frontage on both sides. The views are consistent with the OSM v6 bend, but darkness and capture age leave the side-street tie uncertain.

**Decisión de modelado**

Use the curb return only at the visible bend once the corner is matched. Stop the return where the edge falls into shadow and check today's side-street mouth and any ramp before joining the curb across it.

- local01:400 · [Mapillary 1165176097244670](https://www.mapillary.com/app/?pKey=1165176097244670) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-15 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.030781, -79.470389 · 22.7 m
- local01:401 · [Mapillary 244982987421126](https://www.mapillary.com/app/?pKey=244982987421126) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-15 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.030577, -79.470046 · 21.9 m

~~~sh
python3 field.py feature w180571548
~~~

## Calle Arcadio Aguilera Ocaña · w179989955 · LOCAL01

[w179989955](https://www.openstreetmap.org/way/179989955) · 9.050831, -79.431264 · **limited**

**Observación**

LOCAL01 403 shows a low transverse speed hump across the visible road. LOCAL01 402 shows a painted edge beside paved frontage access.

**Contraste**

LOCAL01 402 and 403 show opposing axial views with yellow center marks, consistent with the straight OSM v8 asphalt way. Parked vehicles obscure several edges and the mapped footpath approach.

**Decisión de modelado**

Model one low transverse hump at the visible location after matching it to the mapped junction. Stop at the visible pavement and verify the hump ends and footpath landing before adding a crossing.

- local01:402 · [Mapillary 278240535080799](https://www.mapillary.com/app/?pKey=278240535080799) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.050752, -79.431053 · 24.9 m
- local01:403 · [Mapillary 220487094402855](https://www.mapillary.com/app/?pKey=220487094402855) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.050958, -79.431495 · 29.0 m

~~~sh
python3 field.py feature w179989955
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
