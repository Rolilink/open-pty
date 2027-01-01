[Las Garzas](README.md) · [#161](https://github.com/Rolilink/open-pty/issues/161)

# Las Garzas · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

##  · w876337820 · CURB01

[w876337820](https://www.openstreetmap.org/way/876337820) · 9.097744, -79.269362 · **hold**

**Observación**

CURB01 frames 180 and 181 show a curbed planted division on the boulevard and intermittent frontage planting beside a wall. The connector's own curb profile, ramp and walking continuity remain unresolved.

**Contraste**

CURB01 frame 180 from July 2025 shows a boulevard junction opening with a planted island on the left and a wall-side corner on the right. CURB01 frame 181 from April 2025 looks from farther north toward a similar walled frontage and planted separation, with a bus visible at left. The shared arrangement fits the north-to-south approach better than a view along the short east-west oblique OSM v2 one-way connector. The differing angles and dates leave the exact mouth uncertain.

**Decisión de modelado**

Retain the connector and the adjacent one-way residential lines from OSM. Check across its mouth and back along it from the opposite carriageway, including both curb returns and any pedestrian crossing gap.

- curb01:180 · [Mapillary 806848788446550](https://www.mapillary.com/app/?pKey=806848788446550) · [edward](https://www.mapillary.com/app/user/edward) · 2025-07-22 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.097839, -79.269279 · 14.0 m
- curb01:181 · [Mapillary 1018715300192937](https://www.mapillary.com/app/?pKey=1018715300192937) · [edward](https://www.mapillary.com/app/user/edward) · 2025-04-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.098101, -79.269409 · 39.8 m

~~~sh
python3 field.py feature w876337820
~~~

## Avenida José Agustín Arango · w192701880 · CURB01

[w192701880](https://www.openstreetmap.org/way/192701880) · 9.103646, -79.273117 · **limited**

**Observación**

CURB01 frame 182 supports a local island tip and CURB01 frame 183 supports a planted median and rough shoulder in the adjacent corridor. Shelter and crossings are mapped separately. Their exact shape, visible marking condition and connection to the link remain unresolved.

**Contraste**

CURB01 frame 182 from January 2024 looks across the arterial from west of the station and shows a curbed planted island tip beside broad pavement. CURB01 frame 183 from September 2025 looks along the divided corridor toward the southwest, with a longer median left and a broad rough shoulder and utility poles right. The views fit the mapped divided-road context, but neither clearly follows the short oblique OSM v12 secondary link through both ends. The example data tags a nearby sheltered platform and marked uncontrolled crossings.

**Decisión de modelado**

Keep the short link, main carriageways, service way and tagged pedestrian features on their own mapped alignments. Confine visible median and shoulder cues to the corridor. Check both ends of the link from the roadside and walk the stop-to-crossing approach to locate curb gaps, shelter and signals.

- curb01:182 · [Mapillary 2059683944387429](https://www.mapillary.com/app/?pKey=2059683944387429) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.103673, -79.273258 · 15.8 m
- curb01:183 · [Mapillary 1133610625502884](https://www.mapillary.com/app/?pKey=1133610625502884) · [edward](https://www.mapillary.com/app/user/edward) · 2025-09-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.103810, -79.272962 · 24.9 m

~~~sh
python3 field.py feature w192701880
~~~

##  · w1476330059 · CURB01

[w1476330059](https://www.openstreetmap.org/way/1476330059) · 9.086416, -79.221853 · **hold**

**Observación**

CURB01 frame 184 shows an open grass corner and CURB01 frame 185 shows a more enclosed utility-lined edge with a partial paved path visible. Neither establishes a barrier on the selected link or the continuity of its walking edge.

**Contraste**

Both views are from September 2025. CURB01 frame 184 looks east-northeast across an open paved junction, with a grass edge and a light masonry corner frontage. CURB01 frame 185 is farther south and looks roughly north along pavement beside a fence and a narrow strip, with concrete objects obscuring part of the near roadway. The OSM v1 residential target is a short northwest-to-southeast connector between parallel streets. Both angles can show adjoining streets and the curb at the station is unconfirmed.

**Decisión de modelado**

Retain the mapped link between the parallel streets. Check along it from both ends and take a side view of the grass-to-pavement transition. Confirm the location and permanence of any obstructions before adding a barrier or changing access.

- curb01:184 · [Mapillary 1779051832998791](https://www.mapillary.com/app/?pKey=1779051832998791) · [edward](https://www.mapillary.com/app/user/edward) · 2025-09-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.086352, -79.222065 · 24.3 m
- curb01:185 · [Mapillary 1838959560036063](https://www.mapillary.com/app/?pKey=1838959560036063) · [edward](https://www.mapillary.com/app/user/edward) · 2025-09-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.085635, -79.221963 · 87.2 m

~~~sh
python3 field.py feature w1476330059
~~~

## Avenida José Agustín Arango · w1031004782 · EAST01

[w1031004782](https://www.openstreetmap.org/way/1031004782) · 9.126888, -79.233247 · **hold**

**Observación**

OSM v1 tags the Avenida José Agustín Arango secondary segment as a bridge on layer 1 over Río Señora w603137813. The lines intersect in plan. The 27.3–31.7 m display range is estimated terrain context.

**Contraste**

The overview pairs this bridge=yes, layer=1 way with Río Señora w603137813 at cell 252,-139. The shared node at 253,-139 belongs to w1031004768.

**Decisión de modelado**

Keep the river continuous below the road and verify the w1031004774 approach. Hold supports, clearance and deck grades. The estimated 27.3–31.7 m range cannot set them.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w1031004782
~~~

## Refugio de Vida Silvestre Humedal de Bahía de Panamá · w723549086 · EAST01

[w723549086](https://www.openstreetmap.org/way/723549086) · 9.057435, -79.145848 · **hold**

**Observación**

OSM v25 maps a protected nature reserve. The local plan is inside its boundary and nearby w1441558957 has no supplied tags. Estimated display grades of 4.0–6.1 m do not establish bank or water levels.

**Contraste**

The v25 boundary=protected_area and leisure=nature_reserve tags describe protection. The supplied empty tag list for w1441558957 cannot distinguish water from vegetation.

**Decisión de modelado**

Retain the reserve boundary separately from water and wetland features. Hold bank shapes, cover limits and water levels. The 4.0–6.1 m display range estimates the local surface only.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w723549086
~~~

## Plaza Comercial Monte Madero · w1281818580 · EAST01

[w1281818580](https://www.openstreetmap.org/way/1281818580) · 9.103380, -79.270823 · **hold**

**Observación**

OSM v4 maps Plaza Comercial Monte Madero as retail land use. April 2025 frames 54 and 56 show a divided road, dense roadside vegetation and work barrels. March 2025 frame 55 shows a curved curb, sidewalk, palms, fencing and a low roof. The plaza frontage and access remain unidentified.

**Contraste**

Frame 55 shows a fence and roof in the same sightline. Trees screen the roadside in frames 54 and 56, so the three views cannot tie either feature to the plaza.

**Decisión de modelado**

Keep the retail boundary. Check shared nodes along service way w1545946464 toward w737702899. Hold driveway placement, façade depth and roof massing pending a matched entrance and second side.

- east01:54 · [Mapillary 709056021563131](https://www.mapillary.com/app/?pKey=709056021563131) · [edward](https://www.mapillary.com/app/user/edward) · 2025-04-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.104543, -79.270960 · 129.5 m
- east01:55 · [Mapillary 4056677834478770](https://www.mapillary.com/app/?pKey=4056677834478770) · [macarrizo05](https://www.mapillary.com/app/user/macarrizo05) · 2025-03-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.102284, -79.271352 · 134.5 m
- east01:56 · [Mapillary 610057282033739](https://www.mapillary.com/app/?pKey=610057282033739) · [edward](https://www.mapillary.com/app/user/edward) · 2025-04-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.104423, -79.271257 · 124.8 m

~~~sh
python3 field.py feature w1281818580
~~~

##  · n10891518095 · EAST01

[n10891518095](https://www.openstreetmap.org/node/10891518095) · 9.104036, -79.272471 · **limited**

**Observación**

OSM v1 maps an unnamed bus platform near one-way Panamericana w1089183526 and crossing n9977600982. Frame 59 shows traffic across the divided road in January 2024. April 2025 frame 57 shows cones and a roadside canopy. September 2025 frame 58 shows a broad paved junction and a planted median. The boarding edge and canopy assignment remain unclear.

**Contraste**

Frame 59 looks across traffic from 80.9 m away in January 2024. Its camera position cannot establish a side approach, and the supplied records list w1089184093 and w1089184094 for review without full way tags.

**Decisión de modelado**

Keep the node distinct from n9977600974 and n10891518096. Verify w1089184093 and w1089184094 at each carriageway and check trunk link w1089183845 separately. Hold accessible routing, shelter and curb ramps. Exclude temporary cones from permanent geometry.

- east01:57 · [Mapillary 654416730529423](https://www.mapillary.com/app/?pKey=654416730529423) · [edward](https://www.mapillary.com/app/user/edward) · 2025-04-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.104072, -79.272339 · 15.1 m
- east01:58 · [Mapillary 1290577802526049](https://www.mapillary.com/app/?pKey=1290577802526049) · [edward](https://www.mapillary.com/app/user/edward) · 2025-09-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.103847, -79.272477 · 20.9 m
- east01:59 · [Mapillary 397428356175671](https://www.mapillary.com/app/?pKey=397428356175671) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.103728, -79.273139 · 80.9 m

~~~sh
python3 field.py feature n10891518095
~~~

##  · w622353284 · LOCAL01

[w622353284](https://www.openstreetmap.org/way/622353284) · 9.113629, -79.234440 · **limited**

**Observación**

LOCAL01 530 and 531 show a broken yellow center marking and a formed gutter on camera-right, with grass rising beyond the pavement in 530.

**Contraste**

LOCAL01 530 looks north toward an apparent crest and 531 looks south down a bend. The opposing views fit the curving OSM v7 tertiary way. The crest hides the road beyond it.

**Decisión de modelado**

Add the broken centerline and gutters within the visible pavement limits. Keep grade on the pinned terrain and verify the crest profile and gutter continuity with a side view.

- local01:530 · [Mapillary 4139481999599948](https://www.mapillary.com/app/?pKey=4139481999599948) · [edward](https://www.mapillary.com/app/user/edward) · 2025-09-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.113418, -79.234455 · 23.3 m
- local01:531 · [Mapillary 1206467334857108](https://www.mapillary.com/app/?pKey=1206467334857108) · [edward](https://www.mapillary.com/app/user/edward) · 2025-09-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.113812, -79.234438 · 20.2 m

~~~sh
python3 field.py feature w622353284
~~~

##  · w147561758 · LOCAL01

[w147561758](https://www.openstreetmap.org/way/147561758) · 9.090529, -79.231745 · **limited**

**Observación**

LOCAL01 532 shows a pale uneven road edge beside vegetation. LOCAL01 533 shows an open junction mouth with grass beyond it. Surface material and the obscured edge remain uncertain.

**Contraste**

LOCAL01 532 looks southeast along the mapped OSM v7 unclassified alignment, with a vehicle masking one edge. LOCAL01 533 looks into the junction from the north-northeast branch and mainly shows the cross-road.

**Decisión de modelado**

Keep the mapped fork and show the visible rough verge near the mouth. Hold curb, surface material and any transit-stop fixtures until a clear southeast-facing view resolves both edges.

- local01:532 · [Mapillary 765222019629302](https://www.mapillary.com/app/?pKey=765222019629302) · [edward](https://www.mapillary.com/app/user/edward) · 2025-09-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.090703, -79.231865 · 23.4 m
- local01:533 · [Mapillary 1114599936853541](https://www.mapillary.com/app/?pKey=1114599936853541) · [edward](https://www.mapillary.com/app/user/edward) · 2025-09-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.090748, -79.231682 · 25.3 m

~~~sh
python3 field.py feature w147561758
~~~

##  · w1063321175 · LOCAL01

[w1063321175](https://www.openstreetmap.org/way/1063321175) · 9.095729, -79.235442 · **limited**

**Observación**

LOCAL01 534 shows dark, unmarked pavement against a wide grassy edge. LOCAL01 535 shows a formed curb against the built-up frontage.

**Contraste**

LOCAL01 534 looks northeast and 535 southwest along the OSM v1 residential diagonal. Dark pavement and differing frontage edges fit the opposing views. Surface material is untagged.

**Decisión de modelado**

Use dark pavement for the visible reach and vary the verge by side. Stop the formed curb where the edge disappears and check the next side-street mouth before extending it.

- local01:534 · [Mapillary 1462521841883195](https://www.mapillary.com/app/?pKey=1462521841883195) · [edward](https://www.mapillary.com/app/user/edward) · 2025-09-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.095542, -79.235548 · 23.7 m
- local01:535 · [Mapillary 660097819980897](https://www.mapillary.com/app/?pKey=660097819980897) · [edward](https://www.mapillary.com/app/user/edward) · 2025-09-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.095883, -79.235335 · 20.8 m

~~~sh
python3 field.py feature w1063321175
~~~

##  · w1063321164 · LOCAL01

[w1063321164](https://www.openstreetmap.org/way/1063321164) · 9.096810, -79.236442 · **limited**

**Observación**

LOCAL01 536 shows a grass corner at an open side-street mouth. LOCAL01 537 shows jointed pavement and narrow paved approaches through the grassy frontage.

**Contraste**

LOCAL01 536 looks southeast past a side-street mouth and 537 looks west-northwest along the OSM v1 residential diagonal. Pale pavement fits both views, with joints most legible in 537.

**Decisión de modelado**

Use pale jointed paving on the photographed reach and keep the short frontage approaches discrete. Verify the corner from the verge before connecting them as a continuous walkway.

- local01:536 · [Mapillary 653106447412565](https://www.mapillary.com/app/?pKey=653106447412565) · [edward](https://www.mapillary.com/app/user/edward) · 2025-09-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.096950, -79.236603 · 23.5 m
- local01:537 · [Mapillary 772601492137742](https://www.mapillary.com/app/?pKey=772601492137742) · [edward](https://www.mapillary.com/app/user/edward) · 2025-09-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.096745, -79.236250 · 22.3 m

~~~sh
python3 field.py feature w1063321164
~~~

##  · w1063321154 · LOCAL01

[w1063321154](https://www.openstreetmap.org/way/1063321154) · 9.098959, -79.234024 · **limited**

**Observación**

LOCAL01 538 shows a lighter paved transition at the side-street mouth. LOCAL01 539 shows patchy pavement and a ragged grass edge.

**Contraste**

LOCAL01 538 looks northwest with an opening on the right, consistent with the northeast branch in the OSM v1 diagram. LOCAL01 539 looks southeast toward the junction, with vegetation limiting the opposite corner check.

**Decisión de modelado**

Keep the paved transition at the visible branch mouth and taper the road edge into grass on the photographed approach. Verify the corner beyond the vegetation before adding curb or crossing geometry.

- local01:538 · [Mapillary 1294893732415121](https://www.mapillary.com/app/?pKey=1294893732415121) · [edward](https://www.mapillary.com/app/user/edward) · 2025-09-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.098852, -79.233855 · 22.1 m
- local01:539 · [Mapillary 2621597964882923](https://www.mapillary.com/app/?pKey=2621597964882923) · [edward](https://www.mapillary.com/app/user/edward) · 2025-09-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.099130, -79.234145 · 23.1 m

~~~sh
python3 field.py feature w1063321154
~~~

##  · w246045488 · LOCAL01

[w246045488](https://www.openstreetmap.org/way/246045488) · 9.123469, -79.252362 · **limited**

**Observación**

LOCAL01 540 shows a paved approach with a rough verge. LOCAL01 541 shows a pale roadside strip near the approach junction. The 2018 views leave pedestrian continuity and bridge details open.

**Contraste**

LOCAL01 540 looks south away from the mapped crossing and a vehicle blocks part of the near edge. LOCAL01 541 looks north along the OSM v3 tertiary approach, with the deck and banks unresolved in the distance.

**Decisión de modelado**

Use the visible roadside strips on the approach only. Hold deck, barriers, clearance and drainage pending newer views from both banks and an unobstructed side view.

- local01:540 · [Mapillary 1112687705903342](https://www.mapillary.com/app/?pKey=1112687705903342) · [maxbernal](https://www.mapillary.com/app/user/maxbernal) · 2018-08-02 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.123629, -79.252377 · 17.8 m
- local01:541 · [Mapillary 319952252864897](https://www.mapillary.com/app/?pKey=319952252864897) · [maxbernal](https://www.mapillary.com/app/user/maxbernal) · 2018-08-02 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.123253, -79.252287 · 25.2 m

~~~sh
python3 field.py feature w246045488
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
