[Arnulfo Arias](README.md) · [#167](https://github.com/Rolilink/open-pty/issues/167)

# Arnulfo Arias · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Calle Martin Luther King · w883999651 · CURB01

[w883999651](https://www.openstreetmap.org/way/883999651) · 9.067213, -79.477866 · **limited**

**Observación**

CURB01 frames 30 and 31 support local variation between unpaved shoulders, open drive aprons and overhanging vegetation. Some edges are hidden. The mapped Quebrada San Pablo and nearby bridges give no evidence of visible curb drainage or a connection here.

**Contraste**

In the 2024-01-07 pair, CURB01 frame 30 looks plausibly east with dense foliage on the right and open drive access on the left. CURB01 frame 31 looks west with dense foliage on the left and exposed pavement-to-yard transitions on the right. This mirrors the corridor around the v3 residential station. The nearby service way w1263888371 and steps w1263888370 are mapped, but their exact entrances are not identifiable in these views.

**Decisión de modelado**

Keep irregular edges and patchy shade local to the matched station. Retain separate mapped path and service geometry. Walk both frontages after the drive openings to verify any curb gaps, drains and stair landing.

- curb01:30 · [Mapillary 1048726006814868](https://www.mapillary.com/app/?pKey=1048726006814868) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.067213, -79.477994 · 14.1 m
- curb01:31 · [Mapillary 1086370479342929](https://www.mapillary.com/app/?pKey=1086370479342929) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.067215, -79.477731 · 14.9 m

~~~sh
python3 field.py feature w883999651
~~~

## Avenida A · w179887054 · CURB01

[w179887054](https://www.openstreetmap.org/way/179887054) · 9.061897, -79.474539 · **hold**

**Observación**

CURB01 frame 32 provides a corner treatment cue with uncertain ownership. CURB01 frame 33 provides separate approach context. A continuous path between them and the presence of a curb ramp at the corner remain unresolved.

**Contraste**

CURB01 frame 32 (2025-08-13) looks roughly northwest at a rounded curb, planted setback and fenced frontage. Its offset could put the corner on an adjoining residential way. CURB01 frame 33 (2024-01-07) is much farther north and looks back from grass beside an elevated stair structure. It does not resolve the later corner. OSM v5 identifies Avenida A as residential and maps nearby steps w1262221778 and a separate layer-1 footbridge w620681404.

**Decisión de modelado**

Use the mapped residential lines, steps and footbridge with their tagged separation. Hold the corner treatment until opposite views from the exact intersection identify each curb return and a walking view traces the footbridge landing.

- curb01:32 · [Mapillary 2170854960076497](https://www.mapillary.com/app/?pKey=2170854960076497) · [edward](https://www.mapillary.com/app/user/edward) · 2025-08-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.061712, -79.474330 · 30.8 m
- curb01:33 · [Mapillary 1182068126140099](https://www.mapillary.com/app/?pKey=1182068126140099) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.062849, -79.474681 · 106.4 m

~~~sh
python3 field.py feature w179887054
~~~

## Avenida Rafael E. Alemán · w561369933 · CURB01

[w561369933](https://www.openstreetmap.org/way/561369933) · 9.071270, -79.478855 · **hold**

**Observación**

CURB01 frames 34 and 35 show barrier separation and paved shoulders in the toll corridor. They do not identify where those treatments start on the selected way or establish its surface, access rules or a pedestrian or cycle facility.

**Contraste**

Both are from 2024-01-05. CURB01 frame 34 shows the median barrier on the left, a cut slope on the right and a structure ahead. CURB01 frame 35 shows the barrier on the right and a vegetated cut on the left. This fits opposite corridor views, but the oblique camera-to-station rays and parallel roads make exact carriageway assignment uncertain. The v7 way is tagged secondary, one-way and toll. Concrete and foot and bicycle restrictions appear on nearby w179974171 and w1119233670.

**Decisión de modelado**

Use the selected way's tagged one-way toll topology and preserve the mapped parallel roads and links. Check a cross section and both views through the ramp split before assigning barrier ends, shoulder details or drainage.

- curb01:34 · [Mapillary 1817242192048529](https://www.mapillary.com/app/?pKey=1817242192048529) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.071213, -79.478718 · 16.3 m
- curb01:35 · [Mapillary 1183241053083786](https://www.mapillary.com/app/?pKey=1183241053083786) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.071424, -79.478849 · 17.1 m

~~~sh
python3 field.py feature w561369933
~~~

## Calle Martin Luther King · w1263888375 · LOCAL01

[w1263888375](https://www.openstreetmap.org/way/1263888375) · 9.063644, -79.489883 · **limited**

**Observación**

LOCAL01 42 shows a raised walk with a narrow grass strip and a driveway break on the left. The opposite frontage has rough paved aprons. LOCAL01 43 leaves apron and walk continuity uncertain.

**Contraste**

LOCAL01 42 looks east-northeast along the paved tertiary axis in v1 and 43 looks back west-southwest. The road and pole lines fit the axis. Glare and vehicles in 43 hide the curb at the mapped side streets.

**Decisión de modelado**

Model the visible north-side curb and walk with a driveway interruption and overhead utility spans. End the detail at the first obscured corner and check both curb returns and any bicycle separation in a clear corner view.

- local01:42 · [Mapillary 1555148275339527](https://www.mapillary.com/app/?pKey=1555148275339527) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.063597, -79.490060 · 20.2 m
- local01:43 · [Mapillary 1384792708894650](https://www.mapillary.com/app/?pKey=1384792708894650) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.063730, -79.489661 · 26.2 m

~~~sh
python3 field.py feature w1263888375
~~~

## Avenida 4ta · w179981194 · LOCAL01

[w179981194](https://www.openstreetmap.org/way/179981194) · 9.068871, -79.480460 · **limited**

**Observación**

LOCAL01 44 shows exposed roadside cuts and a slab over a drainage opening on the right. LOCAL01 45 shows a porch apron opposite a grassy edge and chain-link fence.

**Contraste**

LOCAL01 44 climbs toward the v10 tertiary junction from the southwest and 45 descends toward it from the northeast, consistent with the opposing rays. The visible grade and roadside edges vary around the junction.

**Decisión de modelado**

Shape the visible sloping asphalt and broken edge, with a short access slab over the open drain on the uphill approach. Limit the fence to the visible run and check drain continuity and pedestrian crossings at the junction before extending either edge.

- local01:44 · [Mapillary 1432265561020349](https://www.mapillary.com/app/?pKey=1432265561020349) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.068751, -79.480562 · 17.3 m
- local01:45 · [Mapillary 1007051344374976](https://www.mapillary.com/app/?pKey=1007051344374976) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.069002, -79.480383 · 16.8 m

~~~sh
python3 field.py feature w179981194
~~~

## Avenida 4ta · w179981183 · LOCAL01

[w179981183](https://www.openstreetmap.org/way/179981183) · 9.071052, -79.482194 · **limited**

**Observación**

LOCAL01 46 shows a rough grassy edge by the bend. LOCAL01 47 shows a short concrete walk against lawn on its left and a rough frontage apron under a low awning on its right.

**Contraste**

LOCAL01 46 looks southeast and 47 looks west-northwest along the v12 tertiary bend. Parked vehicles and debris obscure the junction throat, so the exact branch mouths cannot be confirmed from the frames.

**Decisión de modelado**

Keep the mapped bend and give the 47 lawn-side walk a distinct edge that stops at the last visible slab. Use a rough surface transition at the apron and check the side-road curb return and walk continuation from the branch.

- local01:46 · [Mapillary 1087129569051731](https://www.mapillary.com/app/?pKey=1087129569051731) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.071186, -79.482335 · 21.3 m
- local01:47 · [Mapillary 362336846750089](https://www.mapillary.com/app/?pKey=362336846750089) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.070942, -79.481968 · 27.6 m

~~~sh
python3 field.py feature w179981183
~~~

## Belén · w1016469980 · SM01

[w1016469980](https://www.openstreetmap.org/way/1016469980) · 9.056877, -79.486306 · **hold**

**Observación**

Belén is a service road tagged bridge=yes and layer=1 with a concrete running surface and smoothness=bad. The plan crosses Quebrada w835138009 near the same-named service way w1016469979. The approach joins and deck profile remain visually unverified.

**Contraste**

OSM v2 gives surface=concrete and smoothness=bad. Neither tag specifies deck construction or current structural condition, and there is no matched frame.

**Decisión de modelado**

Preserve the road above the stream and check both endpoint nodes. Hold structural material, rails, walking edges, bank heights and clearance for approach and bank-side evidence. The 40.2 m display estimate cannot set deck height.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w1016469980
~~~

## Calle Topacio · w1262642802 · SM01

[w1262642802](https://www.openstreetmap.org/way/1262642802) · 9.065352, -79.492121 · **hold**

**Observación**

The plan shows Calle Topacio crossing Quebrada Palomo w762953508 on a tagged residential bridge. Nearby w621242805 shares its name. With no matched frame, the walking edges and physical transitions at both ends remain unresolved.

**Contraste**

OSM v1 identifies a residential bridge on layer 1. The sidewalk review candidate w1457543022 is 102.3 m away and supplies no endpoint evidence for this crossing.

**Decisión de modelado**

Keep the road and waterway vertically separate. Verify shared nodes with the approaches before extending any walking route. Hold sidewalks, surface, width, bank profile and clearance pending views along the street and across the stream.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w1262642802
~~~

## Futuro · w1427579716 · SM01

[w1427579716](https://www.openstreetmap.org/way/1427579716) · 9.061101, -79.482135 · **hold**

**Observación**

OSM maps Futuro as a soccer pitch with access=yes and lit=no. Residential way w621318327 passes nearby. No matched frame establishes an entrance or surface. The 72.1–99.9 m range covers a 150 m span of estimated display grades around the site.

**Contraste**

OSM v1 access=yes describes permission. It cannot establish a usable entrance or wheelchair access from residential way w621318327.

**Decisión de modelado**

Retain the polygon and tags. Verify an entrance from the street and compare the opposite edge before connecting paths or grading the pitch. Hold step-free access, retaining works, fencing, markings and playing surface.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w1427579716
~~~

## Calle Principal Cerro Batea · w179978266 · SM01

[w179978266](https://www.openstreetmap.org/way/179978266) · 9.053922, -79.489989 · **limited**

**Observación**

OSM v3 tags a layer 1 tertiary bridge near approach w621257877 and Quebrada Palomo w179975242. Frame 44 shows pavement between low rails, with trees opposite a blue roadside wall. Reverse frame 45 shows walls narrowing the visible margins. Oblique 46 shows a rail beside a rough, sloped edge.

**Contraste**

Frame 44 shows low rails on both sides. The blue frontage switches sides in the shadowed reverse view 45, and frame 46 distinguishes the rail end from the rough sloping edge beside the wall.

**Decisión de modelado**

Use the layer 1 alignment and only the visible rail runs as provisional detail. Check both approach joins, including w621257877, and trace the stream branches near w179975242 under the road. Hold the wall’s structural role, pedestrian continuity, channel section, soffit and deck elevations.

- sm01:44 · [Mapillary 1655075825232222](https://www.mapillary.com/app/?pKey=1655075825232222) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.053792, -79.489969 · 14.6 m
- sm01:45 · [Mapillary 1811690159299153](https://www.mapillary.com/app/?pKey=1811690159299153) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.054044, -79.490048 · 14.9 m
- sm01:46 · [Mapillary 1236811350615162](https://www.mapillary.com/app/?pKey=1236811350615162) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.054145, -79.489972 · 24.7 m

~~~sh
python3 field.py feature w179978266
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
