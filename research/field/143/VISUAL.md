[Betania](README.md) · [#143](https://github.com/Rolilink/open-pty/issues/143)

# Betania · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Supercentro El Dorado · w152179816 · CENTRO01

[w152179816](https://www.openstreetmap.org/way/152179816) · 9.008809, -79.535284 · **hold**

**Observación**

OSM v6 maps a stepped retail mall with two tagged levels. In January 2024, frame 42 from the west shows blue glazing and a projecting edge partly hidden by trees. Frame 43 from the east shows open horizontal bays beside a red vertical volume. Frame 44 from the south shows a branded frontage beside a paved opening. Ownership of these frontage elements remains uncertain.

**Contraste**

Frame 44 is nearly 198 m south of the selected center. The Taco Bell sign identifies the foreground business, but the intervening building outline leaves the mall connection and driveway use unresolved.

**Decisión de modelado**

Maintain the asset hold. Match returns and roof breaks to the main footprint before assigning a canopy, parking structure or tenant. Trace crossing n12195578381 and any public door separately from service access.

- centro01:42 · [Mapillary 1230971657874227](https://www.mapillary.com/app/?pKey=1230971657874227) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.009094, -79.536789 · 168.6 m
- centro01:43 · [Mapillary 765674978973595](https://www.mapillary.com/app/?pKey=765674978973595) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.008611, -79.533843 · 159.9 m
- centro01:44 · [Mapillary 475762818161597](https://www.mapillary.com/app/?pKey=475762818161597) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.007064, -79.534886 · 197.9 m

~~~sh
python3 field.py feature w152179816
~~~

## Edison Plaza · r18102307 · CENTRO01

[r18102307](https://www.openstreetmap.org/relation/18102307) · 8.994345, -79.533423 · **limited**

**Observación**

OSM v1 maps an L-shaped commercial complex with six tagged levels. Frames 45–47 show blue glazing between pale projecting piers and a stepped upper edge. 45 shows recessed ground glazing, a sidewalk and an overhead deck. The roadside wall in 47 hides the base.

**Contraste**

Frames 45 and 46 show glazing behind pale vertical frames and a projecting band over the base. The wall in 47 blocks the lower façade, and all three positions favor the long western arm.

**Decisión de modelado**

Check pier returns, the soffit and recessed glazing on the visible arm of the quick model. Hold the inner corner, eastern return and tower joins. Keep w607788709 separate and avoid assigning the overhead structure in 45 to footbridge w1257914396 without tracing its landings.

- centro01:45 · [Mapillary 1109740200103713](https://www.mapillary.com/app/?pKey=1109740200103713) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.995481, -79.533483 · 125.8 m
- centro01:46 · [Mapillary 3679631875639303](https://www.mapillary.com/app/?pKey=3679631875639303) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.993880, -79.534089 · 89.5 m
- centro01:47 · [Mapillary 337484929239910](https://www.mapillary.com/app/?pKey=337484929239910) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.994589, -79.533925 · 61.4 m

~~~sh
python3 field.py feature r18102307
~~~

## Calle 74 O · w1170403772 · CENTRO01

[w1170403772](https://www.openstreetmap.org/way/1170403772) · 9.012635, -79.522285 · **hold**

**Observación**

OSM v1 tags a two-way concrete residential bridge at layer 1 across stream w553615309 v7. Frames 48–50 show approaches from the east, with a marked crossing in 49 and a curb and grassy wedge in 50. The span and water are obscured.

**Contraste**

The layer=1 and bridge=yes tags and the plan overlap with w553615309 support vertical separation. Frame 49 places stripes at the approach junction, with no clear sightline to the deck ends in 48–50.

**Decisión de modelado**

Keep the two-way road continuous over the stream with independent networks. Verify both end nodes against w1170403771 and w556841052. Hold crosswalk placement on the span, bank levels, barriers and clearance pending a side profile. The 26.4–32.1 m samples describe estimated terrain.

- centro01:48 · [Mapillary 1120162863218934](https://www.mapillary.com/app/?pKey=1120162863218934) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.012709, -79.521855 · 48.0 m
- centro01:49 · [Mapillary 1427152584555376](https://www.mapillary.com/app/?pKey=1427152584555376) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.012903, -79.521847 · 56.5 m
- centro01:50 · [Mapillary 696628129351764](https://www.mapillary.com/app/?pKey=696628129351764) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.012553, -79.521820 · 51.9 m

~~~sh
python3 field.py feature w1170403772
~~~

## Parque Forestal Los Guayacanes · r12620474 · CENTRO01

[r12620474](https://www.openstreetmap.org/relation/12620474) · 9.020733, -79.520351 · **limited**

**Observación**

OSM v3 tags a wooded park. Frame 51 from November 2015 shows dense canopy behind a fence and a roadside apron on the south approach. The interior and ground profile are obscured. Nearby Río Matasnillo w807924499 is mapped as a stream.

**Contraste**

Frame 51 is a single southern view from 14 November 2015. It supports historical canopy and fencing, with vehicles obscuring much of the edge. The natural=wood tag independently supports woodland.

**Decisión de modelado**

Preserve the wooded park outline and estimated ground. Hold present fence continuity, an entrance from w179859651, paths and any bank connection to w807924499 until current edge and interior views establish them.

- centro01:51 · [Mapillary 318339713012523](https://www.mapillary.com/app/?pKey=318339713012523) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.019481, -79.520514 · 139.6 m

~~~sh
python3 field.py feature r12620474
~~~

## Camino Real de Betania · w618800939 · CURB01

[w618800939](https://www.openstreetmap.org/way/618800939) · 9.003542, -79.523038 · **limited**

**Observación**

CURB01 frames 78 and 79 support unequal edges here. One has a close corrugated barrier and the other has shaded masonry and metal gate fronts with interruptions. CURB01 frame 78 shows paint. CURB01 frame 79 gives no clear matching crossing landing. Nearby OSM crossing and signal nodes, including example n1865401643, remain separate records.

**Contraste**

CURB01 frame 78 on 2024-01-06 shows a zebra marking ahead with corrugated fence on the right and shaded gates on the left. CURB01 frame 79 on 2024-01-07 shows the fence on the left curving toward the approach, with a parked vehicle and gated tree line on the right. The reversal fits opposing sight lines along the northwest to southeast leg by the green strip. Two sight lines are compatible with OSM's one-way single-lane tertiary tag at v8 and give no traffic-direction correction.

**Decisión de modelado**

Allow short local fence and gate variation only on the matched sides. Hold the fence's permanence and crossing placement against an end-on view from the roundabout leg and curb-height views of both landings. Check runoff after rain before adding drains. Keep the mapped stream and path bridge independent.

- curb01:78 · [Mapillary 1179189893072351](https://www.mapillary.com/app/?pKey=1179189893072351) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.003641, -79.523087 · 12.2 m
- curb01:79 · [Mapillary 7446789222021550](https://www.mapillary.com/app/?pKey=7446789222021550) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.003439, -79.522961 · 14.2 m

~~~sh
python3 field.py feature w618800939
~~~

## Carretera Transístmica · w1325507527 · CURB01

[w1325507527](https://www.openstreetmap.org/way/1325507527) · 9.016793, -79.517485 · **limited**

**Observación**

CURB01 frames 80 and 81 corroborate an open under-deck roadway with an edge wall and an exposed outer side. The example records place a metro stop nearby and a marked crossing farther south. Neither capture locates a crossing, fixes clearance or traces a continuous pedestrian route under the station.

**Contraste**

CURB01 frame 80 on 2024-01-07 shows a shadowed wall to the left under the deck, with an access structure ahead and a curb island at right. CURB01 frame 81 on 2026-05-21 shows a similar wall and overhead structure to the left with daylight and a different frontage visible on the right. The repeated wall and deck agree with covered=yes on the v1 one-way primary below mapped Línea 1. The west to northwest ray from CURB01 frame 81 can cross toward the station from an adjoining lane. The same-side wall gives no reciprocal curb view or precise lane match.

**Decisión de modelado**

Preserve the covered road, separate rail and station layers, and mapped walks and stairs. Keep the road opening clear. Hold wall extent, curb islands and stop shade for paired sidewalk views along both sides and a side view of the station entrance. Leave station geometry to individual review.

- curb01:80 · [Mapillary 763819511853884](https://www.mapillary.com/app/?pKey=763819511853884) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.016931, -79.517511 · 15.5 m
- curb01:81 · [Mapillary 1627675231797565](https://www.mapillary.com/app/?pKey=1627675231797565) · [edward](https://www.mapillary.com/app/user/edward) · 2026-05-21 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.016678, -79.517305 · 23.5 m

~~~sh
python3 field.py feature w1325507527
~~~

## Avenida 75 E · w556836430 · CURB01

[w556836430](https://www.openstreetmap.org/way/556836430) · 9.014729, -79.525870 · **hold**

**Observación**

Treat the downhill edge in CURB01 frame 82 as historical context. CURB01 frame 83 may show the adjoining street or frontage. The supplied terrain estimates and concrete tags on both w556836430 and nearby w152181802 give no current curb profile or drainage connection.

**Contraste**

CURB01 frame 82 on 2015-11-14 shows a downhill street with concrete-looking pavement, sloped drive entries, gates and overhead wires, broadly consistent with the southeast sight line and residential concrete tags at v2. CURB01 frame 83 on 2024-01-06 is taken much farther southeast and shows a cross-facing apron with an uphill side opening. The northwest ray to the station is no assurance that the apron faces the selected way. The older gates and slope cannot be matched to a common corner across the time gap.

**Decisión de modelado**

Keep the tagged concrete residential line and existing terrain. Hold driveway, gate and walkway variations. Take current uphill and downhill views from the station with the same corner visible, then check the foot of the slope for a real grade break or runoff inlet.

- curb01:82 · [Mapillary 247278293844305](https://www.mapillary.com/app/?pKey=247278293844305) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.014850, -79.525925 · 14.7 m
- curb01:83 · [Mapillary 2196772153996904](https://www.mapillary.com/app/?pKey=2196772153996904) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.013991, -79.525225 · 108.2 m

~~~sh
python3 field.py feature w556836430
~~~

## Parque Forestal Los Guayacanes · r12620474 · EDGE01

[r12620474](https://www.openstreetmap.org/relation/12620474) · 9.019537, -79.520051 · **limited**

**Observación**

Along the southern edge of Parque Forestal Los Guayacanes v3, EDGE01 31 shows a green-sided incline with white rails beside fencing on the right. EDGE01 32 shows it on the left from the reverse approach. Both date to 2020-10-24. Shade and fencing obscure the landing and Río Matasnillo channel. Neither establishes a public entrance or bridge deck.

**Contraste**

EDGE01 33 corroborates the canopy and fence in CENTRO01 51 on 2015-11-14. Parked vehicles obscure the apron in both. EDGE01 31 and EDGE01 32 add a raised approach but leave its destination hidden.

**Decisión de modelado**

Retain mapped woodland, Avenida 12 C Norte at street level and stream w807924499 separately. Keep ground estimated. Seek a current side view from the sidewalk to the upper landing and a bank view before adding paths, gates or a span.

- edge01:31 · [Mapillary 2926395697578052](https://www.mapillary.com/app/?pKey=2926395697578052) · [trackerit2020](https://www.mapillary.com/app/user/trackerit2020) · 2020-10-24 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.019556, -79.519849 · 22.3 m
- edge01:32 · [Mapillary 301357208256182](https://www.mapillary.com/app/?pKey=301357208256182) · [trackerit2020](https://www.mapillary.com/app/user/trackerit2020) · 2020-10-24 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.019433, -79.520250 · 24.7 m
- edge01:33 · [Mapillary 151451526991556](https://www.mapillary.com/app/?pKey=151451526991556) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.019439, -79.520444 · 44.5 m

~~~sh
python3 field.py feature r12620474
~~~

## Calle 61 Oeste · w42935686 · LOCAL01

[w42935686](https://www.openstreetmap.org/way/42935686) · 8.993330, -79.536857 · **limited**

**Observación**

LOCAL01 118 shows a shaded, fenced roadside edge and yellow transverse markings near the camera. LOCAL01 119 shows a paved pedestrian strip beside grass that separates part of the walk from parked vehicles.

**Contraste**

LOCAL01 118 looks east along the curving residential alignment in v13. LOCAL01 119 looks back approximately west along a path beside parked vehicles, with the junction obscured. It does not confirm where the mapped footpath meets the carriageway.

**Decisión de modelado**

Give the visible path its own paved strip and interrupt the grass where the visible access cuts across it. Stop at the obscured tie-in. Verify the path side, curb ramp and function of the yellow markings before adding a crossing or speed hump.

- local01:118 · [Mapillary 1399694887062436](https://www.mapillary.com/app/?pKey=1399694887062436) · [stephanieev](https://www.mapillary.com/app/user/stephanieev) · 2021-06-01 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.993331, -79.537051 · 21.4 m
- local01:119 · [Mapillary 276508540859430](https://www.mapillary.com/app/?pKey=276508540859430) · [youthmappersup](https://www.mapillary.com/app/user/youthmappersup) · 2018-01-28 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.993282, -79.536614 · 27.2 m

~~~sh
python3 field.py feature w42935686
~~~

##  · w559496945 · LOCAL01

[w559496945](https://www.openstreetmap.org/way/559496945) · 8.992985, -79.530860 · **limited**

**Observación**

LOCAL01 120 and 121 show a grass bank behind a yellow curb and lighting along the bank side. The curb and bank are visible through the crest approach.

**Contraste**

LOCAL01 120 faces southwest and shows the planted bank at right. LOCAL01 121 faces northeast and shows it at left. This agrees with the vegetated northwest side of the v3 residential way. Crest perspective hides the road beyond.

**Decisión de modelado**

Fit a short raised curb to the bank-side pavement edge and retain the pinned terrain behind it. Stop where the crest hides the edge. Verify the walk between the curb and bank and any drainage opening from a side view before adding either.

- local01:120 · [Mapillary 289739622815654](https://www.mapillary.com/app/?pKey=289739622815654) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.993114, -79.530726 · 20.5 m
- local01:121 · [Mapillary 307734027696521](https://www.mapillary.com/app/?pKey=307734027696521) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.992783, -79.531002 · 27.3 m

~~~sh
python3 field.py feature w559496945
~~~

## Calle 62 C Oeste · w179864689 · LOCAL01

[w179864689](https://www.openstreetmap.org/way/179864689) · 8.998342, -79.530288 · **limited**

**Observación**

LOCAL01 122 shows a short curb alongside lawn and a sloped access. LOCAL01 123 shows a rising frontage beside a wall and fence. The walk through the bend is unresolved.

**Contraste**

LOCAL01 122 looks roughly south-southwest along the v22 bend and shows a raised entrance edge on image right. LOCAL01 123 looks back toward the bend but the wide view emphasizes a sloping frontage on its right. Image right in opposing views cannot identify the tagged sidewalk side.

**Decisión de modelado**

Shape the short visible curb transition at the sloped access and preserve the tagged concrete and right-side sidewalk. Stop the detailed treatment at the bend. Verify OSM node order and trace the pedestrian edge through the access before placing the sidewalk continuation.

- local01:122 · [Mapillary 1386437808379928](https://www.mapillary.com/app/?pKey=1386437808379928) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.998550, -79.530227 · 24.0 m
- local01:123 · [Mapillary 487720959144894](https://www.mapillary.com/app/?pKey=487720959144894) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.998115, -79.530602 · 42.7 m

~~~sh
python3 field.py feature w179864689
~~~

## Calle 74 Oeste · w701409316 · LOCAL01

[w701409316](https://www.openstreetmap.org/way/701409316) · 9.011795, -79.527298 · **limited**

**Observación**

LOCAL01 125 shows a solid yellow centerline and a white edge line beside a grassy, fenced verge. LOCAL01 124 shows a driveway between low walls but leaves its road tie-in out of view.

**Contraste**

LOCAL01 125 looks southwest along a marked asphalt carriageway compatible with v12. The virtual crop in LOCAL01 124 centers on a shaded house and driveway, so it cannot corroborate the lane edges or pinpoint a frontage on the way.

**Decisión de modelado**

Add the visible line and grassy verge on the confirmed approach only. Stop at the screened curve. Verify the driveway mouth and pedestrian space in a roadway-facing view before placing frontage breaks or a separate walk.

- local01:124 · [Mapillary 825664582767295](https://www.mapillary.com/app/?pKey=825664582767295) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.011792, -79.527494 · 21.6 m
- local01:125 · [Mapillary 1187236595782540](https://www.mapillary.com/app/?pKey=1187236595782540) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.011918, -79.527148 · 21.3 m

~~~sh
python3 field.py feature w701409316
~~~

## Calle 76 Oeste · w618630457 · LOCAL01

[w618630457](https://www.openstreetmap.org/way/618630457) · 9.019290, -79.530219 · **limited**

**Observación**

LOCAL01 126 and 127 show grass and paved access breaks between the apartment setbacks and the street. Frame 127 exposes more of the southeast verge beside a low wall.

**Contraste**

The repeating apartment blocks flank the road in LOCAL01 126 looking northeast and 127 looking southwest, consistent with v6. Parked vehicles screen the southeast edge in both years. The 2020 and 2015 views do not resolve concrete joints or the current curb layout.

**Decisión de modelado**

Model the exposed grass setback and low street-facing wall, with access breaks only where visible. Interpolate no sidewalk through parked vehicles. Check concrete joints and trace both edges up to the nearest mapped junction before continuing the treatment.

- local01:126 · [Mapillary 475208113811553](https://www.mapillary.com/app/?pKey=475208113811553) · [trackerit2020](https://www.mapillary.com/app/user/trackerit2020) · 2020-10-21 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.019190, -79.530396 · 22.4 m
- local01:127 · [Mapillary 2900641010206215](https://www.mapillary.com/app/?pKey=2900641010206215) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.019421, -79.529990 · 29.0 m

~~~sh
python3 field.py feature w618630457
~~~

## Calle Juan Rivera Reyes · w561369925 · LOCAL01

[w561369925](https://www.openstreetmap.org/way/561369925) · 9.010731, -79.539746 · **limited**

**Observación**

LOCAL01 128 shows an uneven asphalt edge and breaks at paved forecourts. LOCAL01 129 shows one forecourt meeting the road next to a separate grass strip. Neither fixes the side or position of that particular entrance at the station.

**Contraste**

LOCAL01 128 looks approximately east along the shallow bend in v6 and shows a yellow center marking. LOCAL01 129 is mostly across the carriageway toward a storefront, so its westward ray cannot verify the longitudinal section or locate that shop at the station.

**Decisión de modelado**

Use a worn pavement edge and local changes in verge treatment along the visible reach in 128. Hold the specific storefront apron placement. Verify the entrance against a recognizable junction and check the gutter outfall before shaping drainage.

- local01:128 · [Mapillary 478536347945535](https://www.mapillary.com/app/?pKey=478536347945535) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.010824, -79.540012 · 31.1 m
- local01:129 · [Mapillary 359801893661743](https://www.mapillary.com/app/?pKey=359801893661743) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.010702, -79.539514 · 25.7 m

~~~sh
python3 field.py feature w561369925
~~~

## Calle 78 C Oeste · w179859670 · LOCAL01

[w179859670](https://www.openstreetmap.org/way/179859670) · 9.022660, -79.522282 · **limited**

**Observación**

LOCAL01 130 shows short paved driveways breaking a narrow green edge beside gated setbacks. LOCAL01 131 leaves the corner curb and pedestrian crossing ambiguous.

**Contraste**

LOCAL01 130 gives a plausible northwest approach along v3. LOCAL01 131 mainly faces a gated frontage at the corner and shows a similar frontage to 132 on the adjoining way. It does not confirm which edge continues around the mapped junction.

**Decisión de modelado**

Break the green strip at the visible driveway aprons on the confirmed approach and retain the concrete tag. Stop short of the corner. Check the curb return and walk continuity from the side-street approach before tying them to the adjacent way.

- local01:130 · [Mapillary 830755797838902](https://www.mapillary.com/app/?pKey=830755797838902) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.022563, -79.522071 · 25.6 m
- local01:131 · [Mapillary 285641389944196](https://www.mapillary.com/app/?pKey=285641389944196) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.022747, -79.522317 · 10.3 m

~~~sh
python3 field.py feature w179859670
~~~

## Avenida 19 F Norte · w556847747 · LOCAL01

[w556847747](https://www.openstreetmap.org/way/556847747) · 9.022632, -79.522398 · **hold**

**Observación**

LOCAL01 132 and 133 show frontage walls and gates, with a shaded corner and a narrow strip of grass in 133. Their positions on v2 and the curb transition are unverified.

**Contraste**

LOCAL01 132 shows a similar gated frontage to 131 and little of the southwest-running v2 carriageway. LOCAL01 133 looks obliquely at a walled corner with roadway on either side, so the northeast ray alone cannot identify the branch on the mapped link.

**Decisión de modelado**

Keep the pinned link and concrete tag. Hold new corner geometry, walls and overhead-line placement. Check both mapped junctions with a view aligned along the link and match the wall return to the correct branch before building.

- local01:132 · [Mapillary 478255303292224](https://www.mapillary.com/app/?pKey=478255303292224) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.022747, -79.522317 · 15.5 m
- local01:133 · [Mapillary 242549594297484](https://www.mapillary.com/app/?pKey=242549594297484) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.022184, -79.522594 · 54.1 m

~~~sh
python3 field.py feature w556847747
~~~

## Calle 80 B Oeste · w556847715 · LOCAL01

[w556847715](https://www.openstreetmap.org/way/556847715) · 9.023701, -79.518542 · **limited**

**Observación**

LOCAL01 134 and 135 show a painted transverse treatment and blue posts by the west frontage. The height and curb profile are unclear.

**Contraste**

LOCAL01 134 looks north-northwest and 135 south-southeast along the OSM road. The blue and yellow pavement and blue posts switch sides as expected. Slab joints in 134 fit the concrete tag.

**Decisión de modelado**

Place the paint and posts only at the photographed crossing. Verify the ramp lips and whether the treatment is raised before shaping the slab or extending the walking route.

- local01:134 · [Mapillary 477948703478873](https://www.mapillary.com/app/?pKey=477948703478873) · [stephanieev](https://www.mapillary.com/app/user/stephanieev) · 2020-09-16 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.023501, -79.518484 · 23.1 m
- local01:135 · [Mapillary 766970377338399](https://www.mapillary.com/app/?pKey=766970377338399) · [stephanieev](https://www.mapillary.com/app/user/stephanieev) · 2020-09-16 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.023938, -79.518606 · 27.1 m

~~~sh
python3 field.py feature w556847715
~~~

## Avenida La Paz · w553633924 · LOCAL01

[w553633924](https://www.openstreetmap.org/way/553633924) · 9.009287, -79.521035 · **limited**

**Observación**

LOCAL01 137 shows double yellow center paint, a dashed lane stripe and a pale roadside strip beside the fenced frontage. LOCAL01 136 shows an open paved side-street mouth.

**Contraste**

LOCAL01 136 faces roughly south across the side-street opening and 137 looks north-northwest along the straight OSM corridor. The divided directional markings in 137 and dashed stripe in 136 fit the tagged four-lane asphalt layout. Vehicles obscure part of the junction in 136.

**Decisión de modelado**

Keep the painted center separation and the visible breaks at the side-street mouth. Stop the roadside strip at the photographed frontage and check whether it is a walkable sidewalk or a forecourt before connecting it across driveways or adding bicycle separation.

- local01:136 · [Mapillary 1235340097374378](https://www.mapillary.com/app/?pKey=1235340097374378) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.009458, -79.521031 · 18.9 m
- local01:137 · [Mapillary 1185946222769930](https://www.mapillary.com/app/?pKey=1185946222769930) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.009025, -79.520924 · 31.4 m

~~~sh
python3 field.py feature w553633924
~~~

## Sector Conrresa 2 · w179860780 · LOCAL01

[w179860780](https://www.openstreetmap.org/way/179860780) · 9.012146, -79.519408 · **limited**

**Observación**

LOCAL01 138 shows paved driveway aprons and a tree rooted in a small verge beside the carriageway. LOCAL01 139 leaves the opposite edge and any drainage structure unresolved.

**Contraste**

LOCAL01 138 looks north-northeast toward the large curbside tree. In the south-southwest view in 139, a similar canopy falls to the left near the sightline, consistent with the straight residential way. Shadow and parked vehicles hide the lower edges in 139.

**Decisión de modelado**

Model the tree verge interrupting the paved aprons on the visible east edge of 138. End those transitions at the last visible driveway and verify the gutter and pedestrian continuity beyond it.

- local01:138 · [Mapillary 498902311154074](https://www.mapillary.com/app/?pKey=498902311154074) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.011947, -79.519441 · 22.3 m
- local01:139 · [Mapillary 2569541823348124](https://www.mapillary.com/app/?pKey=2569541823348124) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.012340, -79.519359 · 22.1 m

~~~sh
python3 field.py feature w179860780
~~~

## Avenida 14 C Norte · w553633912 · LOCAL01

[w553633912](https://www.openstreetmap.org/way/553633912) · 9.014297, -79.524850 · **limited**

**Observación**

LOCAL01 140 shows a curved curb wrapping a grass corner at the side-road opening. LOCAL01 141 shows a narrow green edge beside a low wall, with wet pavement limiting detail.

**Contraste**

LOCAL01 140 looks southwest with a side opening to the left, matching the southeast branch in the diagram. LOCAL01 141 looks northeast along the same asphalt reach but shade and perspective obscure the corresponding corner.

**Decisión de modelado**

Round the visible southeast corner and tuck the grass behind its curb. End the corner treatment at the visible returns and check the far lip and ramp before carrying any pedestrian connection across.

- local01:140 · [Mapillary 3641884852752357](https://www.mapillary.com/app/?pKey=3641884852752357) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.014463, -79.524698 · 24.8 m
- local01:141 · [Mapillary 398043433210120](https://www.mapillary.com/app/?pKey=398043433210120) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.014149, -79.525051 · 27.5 m

~~~sh
python3 field.py feature w553633912
~~~

## Avenida 75 E · w556833290 · LOCAL01

[w556833290](https://www.openstreetmap.org/way/556833290) · 9.016429, -79.527153 · **limited**

**Observación**

LOCAL01 142 and 143 show low fenced frontages with short driveway cuts and utility lines spanning the street. The corner beside the grass in 143 gives only a partial curb view.

**Contraste**

LOCAL01 142 looks southeast along the residential axis toward the angled OSM junction. LOCAL01 143 looks northwest from near that junction. Wide-angle perspective and parking make the branch opening and edge transitions harder to place than the road axis.

**Decisión de modelado**

Use short recessed driveway entries and overhead lines only on the visible residential approach. Stop at the angled junction and verify the curb break and grade across the branch before joining any pedestrian edge.

- local01:142 · [Mapillary 343578060434926](https://www.mapillary.com/app/?pKey=343578060434926) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.016622, -79.527259 · 24.3 m
- local01:143 · [Mapillary 251043556806460](https://www.mapillary.com/app/?pKey=251043556806460) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.016328, -79.527014 · 18.9 m

~~~sh
python3 field.py feature w556833290
~~~

##  · w179860765 · LOCAL01

[w179860765](https://www.openstreetmap.org/way/179860765) · 9.017481, -79.518946 · **limited**

**Observación**

LOCAL01 144 shows the wall, tree shade and frontage opening. LOCAL01 145 shows a distinct tower podium and a vegetated bank on the right. Surface and exact grade remain unresolved.

**Contraste**

LOCAL01 144 looks southwest into the OSM bend with a walled frontage on the right. LOCAL01 145 looks more nearly south and exposes the open access beside the tower base, but it does not show the downstream edge through the bend.

**Decisión de modelado**

Keep the mapped bend and mark the visible frontage opening and bank as local edge cues. Stop where the view turns away and verify the wall and driveway tie-in. Preserve existing landmark geometry and hold podium dimensions.

- local01:144 · [Mapillary 531769544498773](https://www.mapillary.com/app/?pKey=531769544498773) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.017663, -79.518691 · 34.5 m
- local01:145 · [Mapillary 4695764217106748](https://www.mapillary.com/app/?pKey=4695764217106748) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.017593, -79.518914 · 12.9 m

~~~sh
python3 field.py feature w179860765
~~~

##  · w556841059 · LOCAL01

[w556841059](https://www.openstreetmap.org/way/556841059) · 9.008897, -79.533224 · **limited**

**Observación**

LOCAL01 146 shows a service frontage close to the road with vehicles on the access apron. LOCAL01 147 shows overhead utilities, but leaves the shaded curb and any pedestrian separation uncertain.

**Contraste**

LOCAL01 146 faces north-northwest past a long building on the west edge, consistent with the diagram. LOCAL01 147 faces south-southeast with that side in deep shade. The tagged concrete is a baseline, with the exact slab edges hard to see under parked vehicles.

**Decisión de modelado**

Keep the west service apron flush only across its visible entry and retain the concrete road baseline. Stop apron detail at the vehicle occlusion and check the curb and drainage behind it before extending the edge.

- local01:146 · [Mapillary 3064444850504752](https://www.mapillary.com/app/?pKey=3064444850504752) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.008690, -79.533182 · 23.4 m
- local01:147 · [Mapillary 598132957814885](https://www.mapillary.com/app/?pKey=598132957814885) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.009127, -79.533288 · 26.3 m

~~~sh
python3 field.py feature w556841059
~~~

## Calle 75 A Oeste · w556836450 · LOCAL01

[w556836450](https://www.openstreetmap.org/way/556836450) · 9.015602, -79.530529 · **hold**

**Observación**

LOCAL01 148 shows a walled frontage opposite a shaded vegetated edge. LOCAL01 149 shows a gate at an opening whose relation to the target curb is unresolved.

**Contraste**

LOCAL01 148 faces east along the mapped street with thick greenery on the south side, consistent with the diagram. LOCAL01 149 has a nominal westward ray from the offset side opening, but the gate fills the view and the target reach is out of sight.

**Decisión de modelado**

Retain the mapped street alignment and limit the shade cue to the edge visible in 148. Hold gate placement and curb changes until a west-facing view along the main carriageway ties the opening to the target.

- local01:148 · [Mapillary 482916439684950](https://www.mapillary.com/app/?pKey=482916439684950) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.015603, -79.530725 · 21.6 m
- local01:149 · [Mapillary 777893599786083](https://www.mapillary.com/app/?pKey=777893599786083) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.015676, -79.530053 · 53.0 m

~~~sh
python3 field.py feature w556836450
~~~

## Avenida 20 F Norte · w556847744 · LOCAL01

[w556847744](https://www.openstreetmap.org/way/556847744) · 9.026128, -79.520554 · **limited**

**Observación**

Use the jointed carriageway and low covered frontage visible across the street in LOCAL01 150. Frame 151 gives historical approach context only.

**Contraste**

LOCAL01 150 looks southeast across the street and shows a pavement joint consistent with OSM v6 concrete. The 2015 frame 151 looks northeast along the approach with the towers to its right. The angles and dates differ, and neither confirms the mapped purple crossing.

**Decisión de modelado**

Model the visible pavement joint and frontage curb at the 150 station. Stop at the junction and check the curb return and purple crossing approaches in a view along Avenida 20 F Norte before extending.

- local01:150 · [Mapillary 290878044001437](https://www.mapillary.com/app/?pKey=290878044001437) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.026275, -79.520675 · 21.0 m
- local01:151 · [Mapillary 870619383518251](https://www.mapillary.com/app/?pKey=870619383518251) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.026027, -79.520749 · 24.2 m

~~~sh
python3 field.py feature w556847744
~~~

## Avenida Juan Pablo II · w619847427 · LOCAL01

[w619847427](https://www.openstreetmap.org/way/619847427) · 8.996600, -79.537450 · **limited**

**Observación**

LOCAL01 152 shows grass between the wall and curb beside the corner access. Frame 153 shows a paved pedestrian edge and vegetation on its left.

**Contraste**

LOCAL01 152 faces west and 153 east along the near-straight OSM v8 secondary reach. Both show a two-lane road with a yellow center marking. Glare in 153 obscures parts of the frontage.

**Decisión de modelado**

Build the grass verge and curb transition at the corner seen in 152. Stop at the access mouth and verify the ramp, sidewalk continuity and any cycle separation beyond it.

- local01:152 · [Mapillary 1870128033504700](https://www.mapillary.com/app/?pKey=1870128033504700) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.996628, -79.537251 · 22.1 m
- local01:153 · [Mapillary 1423091558344512](https://www.mapillary.com/app/?pKey=1423091558344512) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.996641, -79.537698 · 27.7 m

~~~sh
python3 field.py feature w619847427
~~~

##  · w620975417 · LOCAL01

[w620975417](https://www.openstreetmap.org/way/620975417) · 9.033418, -79.517659 · **limited**

**Observación**

LOCAL01 154 shows a planted curb edge beside gated frontages. Frame 155 shows a raised pavement strip with yellow paint across the foreground.

**Contraste**

LOCAL01 154 looks north-northwest between houses toward rising terrain. Frame 155 faces south-southeast with a side opening on the left, consistent with the east-side junction on the OSM v7 diagram. The tertiary tag gives no pavement material.

**Decisión de modelado**

Place the raised strip only in the approach shown in 155 and keep the side opening clear. Verify the strip profile and curb continuity through the junction before shaping the opposite approach.

- local01:154 · [Mapillary 1092076438649817](https://www.mapillary.com/app/?pKey=1092076438649817) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.033211, -79.517600 · 23.9 m
- local01:155 · [Mapillary 3669556793369068](https://www.mapillary.com/app/?pKey=3669556793369068) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.033652, -79.517686 · 26.0 m

~~~sh
python3 field.py feature w620975417
~~~

## Sector G · w179860792 · LOCAL01

[w179860792](https://www.openstreetmap.org/way/179860792) · 9.012759, -79.538363 · **hold**

**Observación**

LOCAL01 156 and 157 show overhead wires and recessed house fronts on a residential reach. The apparent closure in 157 cannot be placed at the orange station.

**Contraste**

The southwest view in LOCAL01 156 is compatible with the OSM v3 bend, but parked vehicles and shade obscure the inside edge. Frame 157 shows a barrier ahead where the estimated northeast ray should face the bend. Both are dark fixed views from 2015.

**Decisión de modelado**

Retain the pinned concrete way as the base. Hold any closure, curb or drainage edits at the bend until a view from the short leg shows the turn and confirms the barrier location.

- local01:156 · [Mapillary 300011755047223](https://www.mapillary.com/app/?pKey=300011755047223) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.012899, -79.538180 · 25.4 m
- local01:157 · [Mapillary 988907391914049](https://www.mapillary.com/app/?pKey=988907391914049) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.012691, -79.538416 · 9.5 m

~~~sh
python3 field.py feature w179860792
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
