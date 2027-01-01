[Rufina Alfaro](README.md) · [#170](https://github.com/Rolilink/open-pty/issues/170)

# Rufina Alfaro · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Calle Espave · w619546290 · CURB01

[w619546290](https://www.openstreetmap.org/way/619546290) · 9.061645, -79.438254 · **limited**

**Observación**

CURB01 frames 48 and 49 support a walled frontage with driveway openings and a localized grass curb return. Near-side pavement and transitions are partially obscured. The tags do not establish observed ramp geometry or current accessibility.

**Contraste**

Both captures are from 2024-01-05. CURB01 frame 48 looks south-southeast past a curved grass-and-curb return and low wall; CURB01 frame 49 looks east across a paved opening with the same wall and contrasting garage frontage. The shared corner fits the near-junction station, but the far paved leg could be Avenida Urracá 1. Espave has separate sidewalks tagged on both sides and foot=use_sidepath. The visible corner does not trace either route.

**Decisión de modelado**

Preserve separately mapped paths and their nodes. Limit wall, driveway and verge details to the matched corner. Take low views of all junction returns and both sidepaths through the drives before placing curb cuts, steps, crossings or stop access.

- curb01:48 · [Mapillary 1452371685634562](https://www.mapillary.com/app/?pKey=1452371685634562) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.061787, -79.438312 · 17.0 m
- curb01:49 · [Mapillary 1104567120771916](https://www.mapillary.com/app/?pKey=1104567120771916) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.061693, -79.438418 · 18.8 m

~~~sh
python3 field.py feature w619546290
~~~

## Avenida Pedro J Ameglio · w1370702622 · CURB01

[w1370702622](https://www.openstreetmap.org/way/1370702622) · 9.052894, -79.444110 · **limited**

**Observación**

CURB01 frames 50 and 51 support an asymmetric street edge with a concrete separator on one side and a paved frontage used for vehicle access on the other. The near platform n12615704260 and the tagged stairs remain separate leads. Continuous clear walking space and drainage are unresolved.

**Contraste**

Both captures are from 2024-01-05. CURB01 frame 50 looks south-southeast toward an overhead crossing with a separator left and a commercial apron right. CURB01 frame 51 looks north-northwest with the same frontage and separator on opposite sides, showing more wall and pavement edge. This fits the sampled approach but cannot establish one-way travel from camera headings or locate the ramp split visually. The tertiary has lit and separate-sidewalk tags, with w1258790829 and w254084156 mapped as distinct ramp elements.

**Decisión de modelado**

Keep the one-way and separate-walk topology, lights as tagged, and the bridge layer on its own link. Confirm the ramp split with an oblique side view. Walk the apron to the platform and crossing to identify pedestrian gaps, curb changes and the gutter outlet.

- curb01:50 · [Mapillary 1583207039198767](https://www.mapillary.com/app/?pKey=1583207039198767) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.053018, -79.444153 · 14.5 m
- curb01:51 · [Mapillary 1614382619304046](https://www.mapillary.com/app/?pKey=1614382619304046) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.052752, -79.444026 · 18.3 m

~~~sh
python3 field.py feature w1370702622
~~~

## Avenida Manuel Fernando Zárate · w179891178 · CURB01

[w179891178](https://www.openstreetmap.org/way/179891178) · 9.062565, -79.462193 · **limited**

**Observación**

CURB01 frames 52 and 53 support planted separation between the mapped carriageways and an irregular brush edge near the station. Neither establishes a protected cycle lane, continuous footway, drainage channel or crossing.

**Contraste**

Both captures are from 2024-01-05. CURB01 frame 52 looks west across a low grassy divider toward roadway and brush from near the parallel line. CURB01 frame 53 looks south along the selected axis and shows a grassy divider left and dense edge growth right. The repeated divider fits the mapped parallel primary one-way ways. The side view can be from w620430313, and dark pavement appearance cannot resolve the concrete surface tags.

**Decisión de modelado**

Keep the tagged concrete and separate one-way lines. Limit planting variation to the observed divider and roadside patch. Take a transverse view from each carriageway and low verge views at the nearest junction to confirm divider ends, foot or cycle provision and runoff.

- curb01:52 · [Mapillary 1063460704942530](https://www.mapillary.com/app/?pKey=1063460704942530) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.062590, -79.462072 · 13.6 m
- curb01:53 · [Mapillary 1421321029259801](https://www.mapillary.com/app/?pKey=1421321029259801) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.062739, -79.462193 · 19.2 m

~~~sh
python3 field.py feature w179891178
~~~

## Avenida Manuel Fernando Zárate · w620430286 · LOCAL01

[w620430286](https://www.openstreetmap.org/way/620430286) · 9.069412, -79.462279 · **limited**

**Observación**

LOCAL01 66 shows a grass-to-pavement edge at the utility corridor. Frame 67 shows a curved grass verge by the junction and tree shade over the road.

**Contraste**

LOCAL01 66 looks south with grass and a pylon to the right. Frame 67 looks north with the grassy edge to the left, consistent with the west edge of the mapped bend. The dark pavement in both frames leaves the concrete tag unconfirmed.

**Decisión de modelado**

Follow the visible west-side grass verge around the bend and stop where traffic and shade obscure the junction edge. Hold pavement material changes. Check a close daylight view for joints, corner ramps and any drainage inlet before adding them.

- local01:66 · [Mapillary 1183600022608582](https://www.mapillary.com/app/?pKey=1183600022608582) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.069688, -79.462332 · 31.1 m
- local01:67 · [Mapillary 1197874097848722](https://www.mapillary.com/app/?pKey=1197874097848722) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.069097, -79.462333 · 35.3 m

~~~sh
python3 field.py feature w620430286
~~~

## Avenida Principal Brisas del Golf · w619266886 · LOCAL01

[w619266886](https://www.openstreetmap.org/way/619266886) · 9.057236, -79.459802 · **limited**

**Observación**

LOCAL01 68 shows a planted, treed separator. Frame 69 shows the curved curb near the island end and a narrow grass strip between pavement and the fenced edge.

**Contraste**

LOCAL01 68 looks obliquely southwest with a yellow island curb to the right. Frame 69 looks north-northwest with a similar curb to the left. This fits the parallel-road corridor, but the rays leave carriageway assignment uncertain and the pavement seams alone cannot resolve the asphalt tag.

**Decisión de modelado**

Represent the visible planted separator and rounded curb end once aligned to the mapped carriageways. Keep the fence-side strip local to 69. Stop before the side-street connection and verify the curb opening, path continuity and pavement material from the island end.

- local01:68 · [Mapillary 1473220429934009](https://www.mapillary.com/app/?pKey=1473220429934009) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.057362, -79.459706 · 17.5 m
- local01:69 · [Mapillary 1537078433504943](https://www.mapillary.com/app/?pKey=1537078433504943) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.056981, -79.459697 · 30.5 m

~~~sh
python3 field.py feature w619266886
~~~

##  · w179896835 · LOCAL01

[w179896835](https://www.openstreetmap.org/way/179896835) · 9.073740, -79.449015 · **hold**

**Observación**

LOCAL01 70 and 71 show wet road reflections. The junction corners, curb and pedestrian edges are unreadable.

**Contraste**

LOCAL01 70 looks north-northeast roughly along the mapped residential way, but glare hides the corner. Frame 71 looks south-southeast toward the target at an oblique angle and rain obscures the view. Neither verifies the mapped junction.

**Decisión de modelado**

Keep the pinned residential alignment. Hold corner, frontage and drainage details until dry daylight views in both directions identify the same junction and show the pavement edge through it.

- local01:70 · [Mapillary 158713626119614](https://www.mapillary.com/app/?pKey=158713626119614) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-15 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.073563, -79.449072 · 20.6 m
- local01:71 · [Mapillary 326869055464166](https://www.mapillary.com/app/?pKey=326869055464166) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-15 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.073867, -79.449055 · 14.7 m

~~~sh
python3 field.py feature w179896835
~~~

## Metromall · w315474695 · SM01

[w315474695](https://www.openstreetmap.org/way/315474695) · 9.052629, -79.451665 · **limited**

**Observación**

Across the west parking lot in 55, pale vertical returns frame a darker central bay between long wall runs and tall glazed sections. From the east-southeast in 56, dark panels above a pale horizontal band and a tall glazed bay are visible over parked vehicles. Trees partly screen the north approach in 57. These January 2024 views leave door locations, recess depths and threshold levels uncertain.

**Contraste**

Frame 55 shows a framed central bay, while the oblique view in 56 leaves the depth of the dark panels ambiguous. A change of finish alone cannot establish a projection.

**Decisión de modelado**

Retain the stepped retail footprint and one-way aisle w1315422682. Check each visible bay against its own corner. Hold the southern frontage, podium grade and pedestrian link until the route from a verified Cerro Viento exit through the parking edge is traced.

- sm01:55 · [Mapillary 1078511359960765](https://www.mapillary.com/app/?pKey=1078511359960765) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.052433, -79.453341 · 185.6 m
- sm01:56 · [Mapillary 1117026509416040](https://www.mapillary.com/app/?pKey=1117026509416040) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.052108, -79.449934 · 198.9 m
- sm01:57 · [Mapillary 1478909009502616](https://www.mapillary.com/app/?pKey=1478909009502616) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.054425, -79.451997 · 202.0 m

~~~sh
python3 field.py feature w315474695
~~~

## San Antonio · w684868245 · SM01

[w684868245](https://www.openstreetmap.org/way/684868245) · 9.051940, -79.445048 · **limited**

**Observación**

58 and 60 show a curved canopy, viaduct soffit, columns and open roadway. 59 shows curbside paving and a partly screened station-side structure. Road light poles are visible. Station and Línea 2 w684868237 are tagged layer 2 above Domingo Díaz.

**Contraste**

Frame 58 shows the arched roof and guideway over traffic, while 60 exposes transverse beams and columns. The curbside structure in 59 cannot by itself locate the wheelchair route.

**Decisión de modelado**

Preserve the layer-2 station and rail w684868237 above one-way Avenida Domingo Díaz w1327106984. Keep platform w684887089 distinct. Check both sidewalks and steps w1325427812 around the piers. Hold lift access, exact supports and clearance pending a matched section.

- sm01:58 · [Mapillary 1363623570997420](https://www.mapillary.com/app/?pKey=1363623570997420) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.051712, -79.445711 · 77.1 m
- sm01:59 · [Mapillary 693124362904033](https://www.mapillary.com/app/?pKey=693124362904033) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.052221, -79.444699 · 49.4 m
- sm01:60 · [Mapillary 1954375258793754](https://www.mapillary.com/app/?pKey=1954375258793754) · [edward](https://www.mapillary.com/app/user/edward) · 2026-01-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.052055, -79.445098 · 13.8 m

~~~sh
python3 field.py feature w684868245
~~~

## Parque de Brisas de Golf · w551163428 · SM01

[w551163428](https://www.openstreetmap.org/way/551163428) · 9.068445, -79.453358 · **limited**

**Observación**

East-frontage frame 62 shows mature shade trees, a curb and fence through foliage. 61 and 63 mainly show drive or roadside edges, with traffic and deep shadow obscuring thresholds. OSM tags the park and nearby service way w1245109182.

**Contraste**

Frame 62 shows shade trees and fencing from the southeast, but the screened structure in 61 and paved opening in 63 lack a secure tie to the leisure=park boundary.

**Decisión de modelado**

Retain the park and service way w1245109182 separately. Record shade and partial fencing only along the observed edge. Hold gates, court limits, internal paths and any connection to steps w1260696153 and w1260696154 until their endpoints are verified.

- sm01:61 · [Mapillary 1081426279753980](https://www.mapillary.com/app/?pKey=1081426279753980) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.068234, -79.452657 · 80.6 m
- sm01:62 · [Mapillary 1123977202110316](https://www.mapillary.com/app/?pKey=1123977202110316) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.067704, -79.452851 · 99.1 m
- sm01:63 · [Mapillary 1184250352571127](https://www.mapillary.com/app/?pKey=1184250352571127) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.068719, -79.452505 · 98.6 m

~~~sh
python3 field.py feature w551163428
~~~

## Corredor Norte · w193406158 · SM01

[w193406158](https://www.openstreetmap.org/way/193406158) · 9.080966, -79.470809 · **hold**

**Observación**

Frames 64 and 65 show lane markings, barriers and vegetation near the northern alignment. Frame 66 shows a close concrete barrier and another carriageway beyond. Both w193406158 and w193406159 are tagged one-way, two-lane motorway bridges with layer=1 and surface=concrete. These January 2024 views leave the underside and vertical separation from tertiary road w1011246507 unresolved.

**Contraste**

Frame 66 plots on the southern alignment near w193406159, 28.2 m from the selected centre. Its foreground concrete barrier cannot be assigned to the northern target.

**Decisión de modelado**

Retain the two spans and keep w1011246507 continuous through the plan crossing without a motorway junction. Hold parapet assignment, piers, approach grades and clearance until a lower-road section verifies both spans. Check culvert w1266306546 separately against w193406161 and w385055125.

- sm01:64 · [Mapillary 1417968359087482](https://www.mapillary.com/app/?pKey=1417968359087482) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.081029, -79.470705 · 13.3 m
- sm01:65 · [Mapillary 1166733737974917](https://www.mapillary.com/app/?pKey=1166733737974917) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.080995, -79.470896 · 10.1 m
- sm01:66 · [Mapillary 413480481189442](https://www.mapillary.com/app/?pKey=413480481189442) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.080712, -79.470796 · 28.2 m

~~~sh
python3 field.py feature w193406158
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
