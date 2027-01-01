[Alcalde Díaz](README.md) · [#173](https://github.com/Rolilink/open-pty/issues/173)

# Alcalde Díaz · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Calle Séptima · w1256700673 · CURB01

[w1256700673](https://www.openstreetmap.org/way/1256700673) · 9.123673, -79.544630 · **limited**

**Observación**

CURB01 frame 198 supports a curved paved edge and a low stone base with a fence line on the visible corner. CURB01 frame 199 leaves the connection around the junction unresolved.

**Contraste**

CURB01 frame 198 (2026-02-25) looks roughly east from the west side of the bend and shows a concrete strip following a stone base with a wall and fence above it. CURB01 frame 199 (2024-01-08) looks back from the east-northeast side and shows a raised paved corner and a lane mouth, with no clear match to that wall. The directions fit opposite approaches, but the older view could show adjoining frontage. OSM v2 tags the bend as one-way residential and maps a nearby same-name one-way way separately.

**Decisión de modelado**

Preserve the tagged one-way geometry and limit the edge detail to the photographed bend. Check a reverse view from the curve and an oblique view across the lane mouth for curb breaks, ramps and the wall endpoint.

- curb01:198 · [Mapillary 928300976281803](https://www.mapillary.com/app/?pKey=928300976281803) · [edward](https://www.mapillary.com/app/user/edward) · 2026-02-25 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.123692, -79.544743 · 12.6 m
- curb01:199 · [Mapillary 923562649350306](https://www.mapillary.com/app/?pKey=923562649350306) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.123714, -79.544521 · 12.8 m

~~~sh
python3 field.py feature w1256700673
~~~

## Calle Central Alcalde Díaz · w722302924 · CURB01

[w722302924](https://www.openstreetmap.org/way/722302924) · 9.109501, -79.554757 · **limited**

**Observación**

CURB01 frame 200 supports a right-side walk on the visible connector approach. CURB01 frame 201 shows a different road-edge view and leaves the opposite side and walk continuity on the connector unresolved.

**Contraste**

CURB01 frame 200 (2026-02-25) faces roughly west-northwest toward the footbridge and shows the connector rising to the right, with a concrete path along its vegetated edge. CURB01 frame 201 (2024-01-08) looks east along a wider marked carriageway with a path on the image left. The adjacent Transístmica is almost on top of the target in plan, and the wider view could be on it. OSM v9 tags the one-way asphalt connector with sidewalk=right and maps the footbridge and steps separately.

**Decisión de modelado**

Keep the connector, primary road and elevated footway separate. Use the tagged right-side walk with local detail at the visible approach. Check the split from both carriageways and follow the walk to the bridge stairs to locate any gaps or ramps.

- curb01:200 · [Mapillary 1635214707527969](https://www.mapillary.com/app/?pKey=1635214707527969) · [edward](https://www.mapillary.com/app/user/edward) · 2026-02-25 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.109453, -79.554630 · 14.9 m
- curb01:201 · [Mapillary 1432569704362813](https://www.mapillary.com/app/?pKey=1432569704362813) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.109511, -79.554884 · 14.0 m

~~~sh
python3 field.py feature w722302924
~~~

## Calle Santa Gertrudis · w622741989 · CURB01

[w622741989](https://www.openstreetmap.org/way/622741989) · 9.129342, -79.555352 · **limited**

**Observación**

CURB01 frame 202 supports a soft planted shoulder on the visible stretch. CURB01 frame 203 supports a localized paved entrance and possible drain opening. The pair leaves through-walk and drainage continuity unresolved.

**Contraste**

CURB01 frame 202 (2026-02-25) looks north-northeast along patched paving and a densely planted edge. CURB01 frame 203 (2026-02-25) looks roughly south-southwest along paving with a driveway apron and a dark drainage opening. The opposed bearings fit the selected bend, though foliage obscures a common corner and exact edge endpoints. OSM v5 gives a residential line with no sidewalk or drainage tag on it.

**Decisión de modelado**

Use irregular planted edges on the visible reach and limit paved interruptions to confirmed entrances. Check the fork from both directions and inspect the apron from the side for the drain opening and its outlet.

- curb01:202 · [Mapillary 947946477573103](https://www.mapillary.com/app/?pKey=947946477573103) · [edward](https://www.mapillary.com/app/user/edward) · 2026-02-25 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.129235, -79.555402 · 13.0 m
- curb01:203 · [Mapillary 1645062233521947](https://www.mapillary.com/app/?pKey=1645062233521947) · [edward](https://www.mapillary.com/app/user/edward) · 2026-02-25 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.129443, -79.555317 · 11.9 m

~~~sh
python3 field.py feature w622741989
~~~

## Escuela La Cabima · w834445663 · EDGE01

[w834445663](https://www.openstreetmap.org/way/834445663) · 9.114208, -79.537133 · **hold**

**Observación**

OSM v1 maps Escuela La Cabima beside tertiary road w83282325. EDGE01 18 (2024-01-07) shows a paved road, grassy verge, fence posts and low roofs partly screened by trees and traffic. The road surface gives no evidence of a deck, threshold height or continuous public route into the grounds.

**Contraste**

The EDGE01 18 ray runs west-northwest to the southeast corner. The school lies north of the road, but the nearer right-hand frontage could belong to a neighbor. No readable name ties it to the school.

**Decisión de modelado**

Keep the school area and road alignments. Hold buildings, gates and path links until a current head-on view identifies the school and a second angle traces the curb to the entrance across any grade change.

- edge01:18 · [Mapillary 762292829443395](https://www.mapillary.com/app/?pKey=762292829443395) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.114033, -79.536271 · 96.8 m

~~~sh
python3 field.py feature w834445663
~~~

## Carretera Transístmica · w180424137 · LOCAL01

[w180424137](https://www.openstreetmap.org/way/180424137) · 9.109114, -79.546448 · **limited**

**Observación**

LOCAL01 260 and 261 support a raised grassy median and a wooded roadside. The guardrail seen across the divider in 260 does not locate a barrier on the target outer edge.

**Contraste**

The east-northeast view in 260 and west-southwest view in 261 put the grass median on the left in both directions, consistent with opposite carriageways on the v16 diagram. Only one carriageway is the target.

**Decisión de modelado**

Model the visible raised median as shared geometry. Stop at the sample limits and verify which carriageway carries the guardrail and where its ends sit before adding it.

- local01:260 · [Mapillary 1088371792235202](https://www.mapillary.com/app/?pKey=1088371792235202) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.109024, -79.546646 · 24.0 m
- local01:261 · [Mapillary 294269706984906](https://www.mapillary.com/app/?pKey=294269706984906) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.109158, -79.546229 · 24.6 m

~~~sh
python3 field.py feature w180424137
~~~

##  · w622459188 · LOCAL01

[w622459188](https://www.openstreetmap.org/way/622459188) · 9.113079, -79.525164 · **limited**

**Observación**

LOCAL01 262 and 263 show slab seams, driveway aprons and short raised curb edges by close-set frontages. The pair leaves pedestrian continuity behind parked vehicles unresolved.

**Contraste**

The east-southeast and west-facing views follow the straight v3 tertiary segment. The white van and yellow frontage switch sides consistently. Parked vehicles hide parts of the pavement edge.

**Decisión de modelado**

Model the slab joints and visible driveway interruptions on this block. Stop at parked-vehicle occlusions and verify the near junction and pedestrian edge from curb level before joining the strips.

- local01:262 · [Mapillary 1427765924536514](https://www.mapillary.com/app/?pKey=1427765924536514) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.113162, -79.525346 · 22.0 m
- local01:263 · [Mapillary 3622147424690291](https://www.mapillary.com/app/?pKey=3622147424690291) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.113090, -79.524913 · 27.7 m

~~~sh
python3 field.py feature w622459188
~~~

## Vía Panamá Norte · w180061041 · LOCAL01

[w180061041](https://www.openstreetmap.org/way/180061041) · 9.103761, -79.531247 · **limited**

**Observación**

LOCAL01 264 and 265 show a curbed divider, a dashed carriageway marking in 264 and a rising vegetated bank along the outside. Observed bank texture varies by viewpoint and year.

**Contraste**

Southwest-looking 264 follows the curve of the v16 divided road with vegetation along its outer edge. Northwest-facing 265 looks across the divider toward a cut bank in the same setting. The eastward bridge markings lie beyond the sampled view.

**Decisión de modelado**

Add an irregular vegetated cut-bank edge beside the visible curve and retain the narrow roadside margin. Stop before the mapped bridge approaches. Verify bank drainage and deck transitions with approach and side views.

- local01:264 · [Mapillary 1295865782712357](https://www.mapillary.com/app/?pKey=1295865782712357) · [edward](https://www.mapillary.com/app/user/edward) · 2026-06-02 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.103912, -79.531083 · 24.5 m
- local01:265 · [Mapillary 1231671454910859](https://www.mapillary.com/app/?pKey=1231671454910859) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.103642, -79.531193 · 14.5 m

~~~sh
python3 field.py feature w180061041
~~~

## Avenida Bolivariana · w1256700676 · LOCAL01

[w1256700676](https://www.openstreetmap.org/way/1256700676) · 9.131998, -79.548469 · **limited**

**Observación**

LOCAL01 266 shows driveway breaks and mixed edge finishes. LOCAL01 267 shows a planted separator and tree shade. The different years and viewing directions leave the junction openings unresolved.

**Contraste**

The northwest view in 266 gives frontage context. Southeast-facing 267 shows a tree in the grass strip separating parallel pavements, consistent with the paired alignment. The v3 two-lane one-way tag does not resolve how both lanes are marked or used here.

**Decisión de modelado**

Retain the grass separator and its visible tree in the sampled reach. End the treatment before the unclear openings and verify the median ends, lane markings and pedestrian crossing at the nearest junction.

- local01:266 · [Mapillary 2115431582456813](https://www.mapillary.com/app/?pKey=2115431582456813) · [EHtmp2033](https://www.mapillary.com/app/user/EHtmp2033) · 2026-12-23 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.131843, -79.548355 · 21.2 m
- local01:267 · [Mapillary 978129240451118](https://www.mapillary.com/app/?pKey=978129240451118) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.132144, -79.548607 · 22.2 m

~~~sh
python3 field.py feature w1256700676
~~~

## Avenida Bolivariana · w622471844 · LOCAL01

[w622471844](https://www.openstreetmap.org/way/622471844) · 9.135623, -79.551815 · **limited**

**Observación**

LOCAL01 268 shows a dry grass verge opposite a low planted edge. Frame 269 shows the fenced, planted edge from the reverse approach.

**Contraste**

LOCAL01 268 looks west and 269 east along the two-lane OSM v7 alignment. The tall conifer switches sides as expected. The centerline is unmarked in the visible stretch.

**Decisión de modelado**

Use unmarked pavement and vary the verge at the visible drive openings. End the treatment at the last visible entrance and verify both edges past the bend.

- local01:268 · [Mapillary 1170136042664611](https://www.mapillary.com/app/?pKey=1170136042664611) · [EHtmp2033](https://www.mapillary.com/app/user/EHtmp2033) · 2026-12-23 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.135590, -79.551590 · 25.0 m
- local01:269 · [Mapillary 1863917564895063](https://www.mapillary.com/app/?pKey=1863917564895063) · [EHtmp2033](https://www.mapillary.com/app/user/EHtmp2033) · 2026-12-23 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.135702, -79.552048 · 27.0 m

~~~sh
python3 field.py feature w622471844
~~~

## Calle La Esperanza · w54173851 · LOCAL01

[w54173851](https://www.openstreetmap.org/way/54173851) · 9.122359, -79.572349 · **hold**

**Observación**

LOCAL01 270 shows a sloped grassy bank below a wall and a rough pull-off opposite it. The station's far edge remains unconfirmed.

**Contraste**

LOCAL01 270 looks northeast on a paved approach compatible with OSM v12 residential geometry. The 2019 reverse view in 271 is filled by foliage and a facade and cannot corroborate the junction or establish a change since then.

**Decisión de modelado**

Keep the pinned axis and leave the verge and wall as approach observations. Check a southwest-facing view through the mapped junction before placing the bank or shaping the roadside drainage.

- local01:270 · [Mapillary 1278100104190233](https://www.mapillary.com/app/?pKey=1278100104190233) · [edward](https://www.mapillary.com/app/user/edward) · 2026-02-25 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.122193, -79.572510 · 25.5 m
- local01:271 · [Mapillary 2032970900185556](https://www.mapillary.com/app/?pKey=2032970900185556) · [gondola](https://www.mapillary.com/app/user/gondola) · 2019-04-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.122491, -79.572208 · 21.3 m

~~~sh
python3 field.py feature w54173851
~~~

## Calle Central Alcalde Díaz · w554038273 · LOCAL01

[w554038273](https://www.openstreetmap.org/way/554038273) · 9.112177, -79.555681 · **limited**

**Observación**

LOCAL01 272 and 273 show an open canopy along the west edge. Frame 272 shows the step down to the paved area beneath it. Its pedestrian connection is unresolved.

**Contraste**

The open-sided canopy swaps from left in north-looking LOCAL01 272 to right in south-looking 273, consistent with the mapped alignment. OSM v12 tags asphalt and sidewalk=no, but the canopy borders a paved area set below the road.

**Decisión de modelado**

Model the visible roof on posts and the local drop beside the road as separate geometry. Stop at the visible canopy limits and verify the access point and level difference before joining any walking surface.

- local01:272 · [Mapillary 1460842221526122](https://www.mapillary.com/app/?pKey=1460842221526122) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.111955, -79.555665 · 24.6 m
- local01:273 · [Mapillary 1102118960853315](https://www.mapillary.com/app/?pKey=1102118960853315) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.112422, -79.555699 · 27.2 m

~~~sh
python3 field.py feature w554038273
~~~

## Avenida Francisco Arias Paredes · w619260399 · LOCAL01

[w619260399](https://www.openstreetmap.org/way/619260399) · 9.113245, -79.543442 · **limited**

**Observación**

LOCAL01 275 shows a short paved walking strip behind the grass near yellow pole bases. Frame 274 shows a broad side-street mouth with the curb transition unclear.

**Contraste**

LOCAL01 274 faces northwest across a side opening consistent with OSM v11. The older reverse view in 275 shows a grass-separated path segment on the right. Different years and framing leave its connection across the opening unresolved.

**Decisión de modelado**

Add the visible path segment behind its grass buffer and stop at the junction approach. Verify current continuity, the curb transition and any markings with a view across the mouth.

- local01:274 · [Mapillary 1708567637654698](https://www.mapillary.com/app/?pKey=1708567637654698) · [EHtmp2033](https://www.mapillary.com/app/user/EHtmp2033) · 2026-12-23 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.113054, -79.543348 · 23.5 m
- local01:275 · [Mapillary 1528800784360053](https://www.mapillary.com/app/?pKey=1528800784360053) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.113416, -79.543523 · 20.9 m

~~~sh
python3 field.py feature w619260399
~~~

##  · w83285797 · LOCAL01

[w83285797](https://www.openstreetmap.org/way/83285797) · 9.109944, -79.528724 · **limited**

**Observación**

LOCAL01 276 shows an uphill asphalt edge with a low raised border on the left of the view. Frame 277 shows zebra bars meeting a paved corner, with ramp details unresolved.

**Contraste**

The LOCAL01 276 uphill approach and 277 reverse view fit the opposing bearings on OSM v8. Frame 277 clearly shows zebra bars near a junction. The two views give only partial coverage of the tagged right-side sidewalk.

**Decisión de modelado**

Place the zebra bars only after tying the marked mouth to the correct mapped junction. Limit edge treatment to the visible approach and verify the curb ramps, sidewalk side and extent.

- local01:276 · [Mapillary 1199533991070836](https://www.mapillary.com/app/?pKey=1199533991070836) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.109864, -79.528941 · 25.5 m
- local01:277 · [Mapillary 1130284938142249](https://www.mapillary.com/app/?pKey=1130284938142249) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.110049, -79.528511 · 26.1 m

~~~sh
python3 field.py feature w83285797
~~~

## Terminal de transporte de MetroBus · n5885440678 · NORTH01

[n5885440678](https://www.openstreetmap.org/node/5885440678) · 9.111032, -79.538155 · **hold**

**Observación**

OSM v1 marks a MetroBus station point. The plan shows nearby footprints, service road w628894286 and access candidate w1264576995. No matched street-level photo.

**Contraste**

The public_transport=station node and nearby highway=service way w628894286 identify neither the large adjacent footprint nor a public boarding route.

**Decisión de modelado**

Keep the point and service roads. Trace shared pedestrian nodes toward the steps and crossing, stopping at the first gap. Hold entrance, building and platform levels.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature n5885440678
~~~

## Escuela La Cabima · w834445663 · NORTH01

[w834445663](https://www.openstreetmap.org/way/834445663) · 9.114596, -79.537748 · **hold**

**Observación**

OSM v1 maps the Escuela La Cabima parcel near tertiary road w83282325 and road w622435826. No matched street-level photo.

**Contraste**

The amenity=school area lies beside roads, but highway=tertiary on w83282325 supplies no gate location.

**Decisión de modelado**

Keep the school area and adjacent road alignments. Hold buildings, gates and pedestrian links until a frontage view and an oblique show the route into the grounds and any grade break.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w834445663
~~~

## Parque de Barriada Montserrat · w867574579 · NORTH01

[w867574579](https://www.openstreetmap.org/way/867574579) · 9.106888, -79.533424 · **hold**

**Observación**

OSM v1 maps a recreation-ground polygon near Calle Monserrat w622435814 and sidewalk candidates w622435819 and w622435821. No matched street-level photo.

**Contraste**

The landuse=recreation_ground polygon is distinct from same-named w867574580. The sidewalk candidates near Calle Monserrat do not establish an entrance.

**Decisión de modelado**

Preserve both boundaries separately. Check where a path meets the frontage before connecting it. Hold fixtures, planting and grading because the sample range gives no slope direction.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w867574579
~~~

## Calle La Esperanza · w1250494574 · NORTH01

[w1250494574](https://www.openstreetmap.org/way/1250494574) · 9.123382, -79.571214 · **limited**

**Observación**

OSM v1 maps Calle La Esperanza as a residential bridge at layer 1 across Quebrada Ancha w834720570. Frames 14 and 16 from the southwest on 2026-02-25 show a paved bend, a rise beyond it and a short roadside rail. Frame 15 does not resolve the span.

**Contraste**

Frame 15 is a blurred 2019 side view. Its bearing to the target does not establish a reverse road view or a change since 2019.

**Decisión de modelado**

Keep the approaches continuous above the separate stream. Hold rail limits, pedestrian space, abutments, deck grade and clearance until a side view locates the channel and both ends.

- north01:14 · [Mapillary 1646305283460590](https://www.mapillary.com/app/?pKey=1646305283460590) · [edward](https://www.mapillary.com/app/user/edward) · 2026-02-25 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.123340, -79.571312 · 11.7 m
- north01:15 · [Mapillary 513482913158686](https://www.mapillary.com/app/?pKey=513482913158686) · [gondola](https://www.mapillary.com/app/user/gondola) · 2019-04-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.123450, -79.571064 · 18.2 m
- north01:16 · [Mapillary 752061637732142](https://www.mapillary.com/app/?pKey=752061637732142) · [edward](https://www.mapillary.com/app/user/edward) · 2026-02-25 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.123230, -79.571417 · 27.9 m

~~~sh
python3 field.py feature w1250494574
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
