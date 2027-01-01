[José Domingo Espinar](README.md) · [#164](https://github.com/Rolilink/open-pty/issues/164)

# José Domingo Espinar · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## vista verde villa lucre · w179974044 · CURB01

[w179974044](https://www.openstreetmap.org/way/179974044) · 9.055510, -79.485951 · **limited**

**Observación**

CURB01 frame 12 supports a shaded verge beside a masonry and metal frontage. CURB01 frame 13 shows the opposite grass strip with a defined curb and a narrow paved edge behind it. The concrete appearance fits the tags. Bicycle permission does not establish a separate bikeway and the frames show no clear one at this station.

**Contraste**

CURB01 frame 12 from 2024-09-27 looks southwest with the yellow wall and metal fence on the right and the road bending left. CURB01 frame 13 from 2026-07-27 looks northeast with matching wall treatment on the left and a planted curb return on the right. The side reversal and curve fit the sheet and support the same frontage across dates. OSM v5 tags concrete and bicycle permission on the residential way and keeps Calle 36 and the nearby path and stream separate.

**Decisión de modelado**

Keep the tagged concrete way and use the visible local verge, wall and canopy contrast through the bend. Verify both curb returns and any walking-strip breaks at the adjoining street, and check the low edge for a drain before adding one.

- curb01:12 · [Mapillary 836370108699180](https://www.mapillary.com/app/?pKey=836370108699180) · [ELasso](https://www.mapillary.com/app/user/ELasso) · 2024-09-27 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.055636, -79.485869 · 16.6 m
- curb01:13 · [Mapillary 851365568059158](https://www.mapillary.com/app/?pKey=851365568059158) · [edward](https://www.mapillary.com/app/user/edward) · 2026-07-27 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.055385, -79.486015 · 15.5 m

~~~sh
python3 field.py feature w179974044
~~~

## Circunvalación · w1384216303 · CURB01

[w1384216303](https://www.openstreetmap.org/way/1384216303) · 9.031376, -79.491142 · **limited**

**Observación**

CURB01 frame 14 supports a raised passenger-side edge in the approach view. CURB01 frame 15 supports a separate grassy divider and covered transit frontage in the wider setting. The frames leave the specific shelter's boarding edge and the continuity of curb ramps, crossings and any cycle separation unresolved.

**Contraste**

CURB01 frame 14 from 2026-01-06 follows the easterly approach to a raised roadside edge near buses, with an elevated crossing ahead. CURB01 frame 15 from 2024-01-05 is a cross-road view across a yellow-curbed grass strip toward station frontage and elevated structure. The angles fit the transit setting but the nearby parallel one-way alignment w82306599 prevents assigning the strip in CURB01 frame 15 to the target. OSM v2 tags two one-way concrete-plate lanes, with separate crossing, footbridge and steps. The examples tag shelter and bench at Cincuentenario and wheelchair access at the subway entrance as distinct points.

**Decisión de modelado**

Use the tagged lanes and surface. Keep stop, street crossing, ramp links and elevated footway separate per OSM, and hold divider placement until each carriageway is confirmed. Walk the platform edge and both ends of the crossing to check curb breaks, shelter shade, step access and signals. Reserve the station and bridge for individual review.

- curb01:14 · [Mapillary 2994668104057681](https://www.mapillary.com/app/?pKey=2994668104057681) · [edward](https://www.mapillary.com/app/user/edward) · 2026-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.031355, -79.491285 · 15.9 m
- curb01:15 · [Mapillary 1096100738116628](https://www.mapillary.com/app/?pKey=1096100738116628) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.031493, -79.491120 · 13.2 m

~~~sh
python3 field.py feature w1384216303
~~~

## Calle 4ta · w179886870 · CURB01

[w179886870](https://www.openstreetmap.org/way/179886870) · 9.048584, -79.472840 · **hold**

**Observación**

CURB01 frame 16 supports a curb and rough bank at its own foreground. CURB01 frame 17 supports only a historical glimpse of closely spaced enclosed frontages on an uncertain alignment. Neither establishes curb continuity, grade or drainage at the selected station.

**Contraste**

CURB01 frame 16 from 2025-08-13 is far southwest near another junction and looks across a curb at an open vegetated slope. CURB01 frame 17 from 2015-11-15 is closer at the northeast end with a southwest target ray, but rain obscures its road edge and it shows close fenced frontages that could belong to the adjoining street. No distinct shared corner survives the angle and date gap. OSM v3 tags a short asphalt residential way close to separately mapped Calle 5ta.

**Decisión de modelado**

Use the tagged asphalt alignment and mapped junction geometry. Hold frontage and curb variation. Take dry current views from both ends of the short way with the Calle 5ta junction identified, then check the cross slope, sidewalk breaks and drainage at the station.

- curb01:16 · [Mapillary 793905366302230](https://www.mapillary.com/app/?pKey=793905366302230) · [edward](https://www.mapillary.com/app/user/edward) · 2025-08-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.048028, -79.473772 · 119.5 m
- curb01:17 · [Mapillary 472815990679287](https://www.mapillary.com/app/?pKey=472815990679287) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-15 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.048731, -79.472734 · 20.0 m

~~~sh
python3 field.py feature w179886870
~~~

## Ricardo A. Wilson · w81816513 · LOCAL01

[w81816513](https://www.openstreetmap.org/way/81816513) · 9.037775, -79.487849 · **limited**

**Observación**

LOCAL01 22 and 23 support mixed road edges, including a rough verge and a curb interrupted by a driveway apron.

**Contraste**

The southeast and northwest rays fit the residential way axis. LOCAL01 22 (2024) has a broken shoulder and broad aprons, while 23 (2022) shows an edged driveway and grass. Opposite headings and parked vehicles obscure a common curb break.

**Decisión de modelado**

Model the visible curb-to-apron transition and stop where parked vehicles hide the edge. Verify the curb return at the mapped side street before extending any walk.

- local01:22 · [Mapillary 891357645737761](https://www.mapillary.com/app/?pKey=891357645737761) · [ELasso](https://www.mapillary.com/app/user/ELasso) · 2024-09-27 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.037968, -79.487962 · 24.7 m
- local01:23 · [Mapillary 175272698314086](https://www.mapillary.com/app/?pKey=175272698314086) · [JacobMendoza](https://www.mapillary.com/app/user/JacobMendoza) · 2022-07-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.037565, -79.487761 · 25.2 m

~~~sh
python3 field.py feature w81816513
~~~

##  · w666708773 · LOCAL01

[w666708773](https://www.openstreetmap.org/way/666708773) · 9.034217, -79.488421 · **hold**

**Observación**

LOCAL01 24 is single-view context for the corner pavement and lawn edge. Exclude 25 as evidence for the curb, drainage or house alignment.

**Contraste**

LOCAL01 24 (2025) looks toward the southwest-running residential leg from near the junction and shows a paved street with covers in the road. The 2018 virtual view in 25 is blurred and mostly shows a frontage, so the junction and road edge cannot be tied to the orange way.

**Decisión de modelado**

Keep the mapped residential alignment as the base. Hold curb returns and drainage details until a sharp reverse view matches the corner and the road covers.

- local01:24 · [Mapillary 1731976527752631](https://www.mapillary.com/app/?pKey=1731976527752631) · [edward](https://www.mapillary.com/app/user/edward) · 2025-02-12 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.034265, -79.488302 · 14.0 m
- local01:25 · [Mapillary 3936138316476655](https://www.mapillary.com/app/?pKey=3936138316476655) · [edward](https://www.mapillary.com/app/user/edward) · 2018-11-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.034439, -79.488443 · 24.6 m

~~~sh
python3 field.py feature w666708773
~~~

## Las Trancas · w860236668 · LOCAL01

[w860236668](https://www.openstreetmap.org/way/860236668) · 9.060873, -79.464761 · **limited**

**Observación**

LOCAL01 26 and 27 support an asphalt bend with a wall behind a narrow grassy edge and a vegetated bank visible opposite.

**Contraste**

LOCAL01 26 looks southeast with the masonry wall on the right, and 27 looks west with a similar wall on the left. Those sides fit the same outside edge of the mapped bend, and both views are consistent with the asphalt tag. The bend and dashboard hide the wall limits.

**Decisión de modelado**

Trace the visible wall and grass strip around the sampled curve and keep the opposite bank separate. Verify the wall ends and the grade around the blind bend before extending either edge.

- local01:26 · [Mapillary 2004956066965020](https://www.mapillary.com/app/?pKey=2004956066965020) · [edward](https://www.mapillary.com/app/user/edward) · 2025-12-19 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.060982, -79.464862 · 16.4 m
- local01:27 · [Mapillary 888732199851919](https://www.mapillary.com/app/?pKey=888732199851919) · [ELasso](https://www.mapillary.com/app/user/ELasso) · 2024-09-27 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.060853, -79.464533 · 25.1 m

~~~sh
python3 field.py feature w860236668
~~~

## Avenida Manuel Fernando Zárate · w620430319 · LOCAL01

[w620430319](https://www.openstreetmap.org/way/620430319) · 9.056707, -79.461781 · **limited**

**Observación**

LOCAL01 28 and 29 support a west-side paved path beside a planted edge and a separate grassy median. Bicycle designation is unclear.

**Contraste**

LOCAL01 28 shows a hedge-side path on the left looking north, and 29 shows a similar path on the right looking south. This fits the west edge of the divided road diagram. The virtual aim in 28 faces back toward traffic, and the dark pavement in both views leaves the concrete tag unresolved.

**Decisión de modelado**

Place the visible path beside the west carriageway and keep the median separate. Stop at the obscured path ends. Check the surface finish, path designation and driveway continuity before carrying the detail farther.

- local01:28 · [Mapillary 1422657285305064](https://www.mapillary.com/app/?pKey=1422657285305064) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.056543, -79.461756 · 18.4 m
- local01:29 · [Mapillary 1399479171544389](https://www.mapillary.com/app/?pKey=1399479171544389) · [edward](https://www.mapillary.com/app/user/edward) · 2025-12-19 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.056900, -79.461817 · 21.7 m

~~~sh
python3 field.py feature w620430319
~~~

## Avenida Manuel Fernando Zárate · w1259106988 · LOCAL01

[w1259106988](https://www.openstreetmap.org/way/1259106988) · 9.054172, -79.461329 · **limited**

**Observación**

LOCAL01 30 shows yellow flexible posts and a curb bending around a grassy corner below a wall. LOCAL01 31 shows a street opening across from a walled edge.

**Contraste**

The southward ray in LOCAL01 30 puts a raised residential corner on the right, consistent with a west-side corner in the diagram. LOCAL01 31 looks back toward a wall on the left and an opening on the right. The 2025 posts visible in 30 cannot be confirmed in the 2024 view, and neither image resolves the concrete tag.

**Decisión de modelado**

Model the visible corner curb return and the bank behind it. Limit the posts to the 2025 view's confirmed footprint. Verify the lane connection, post layout and any curb ramp from across the junction before extending the corner.

- local01:30 · [Mapillary 780324581736127](https://www.mapillary.com/app/?pKey=780324581736127) · [edward](https://www.mapillary.com/app/user/edward) · 2025-12-19 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.054368, -79.461347 · 21.8 m
- local01:31 · [Mapillary 1110937296811915](https://www.mapillary.com/app/?pKey=1110937296811915) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.053994, -79.461262 · 21.0 m

~~~sh
python3 field.py feature w1259106988
~~~

## Calle 1-W · w621537377 · LOCAL01

[w621537377](https://www.openstreetmap.org/way/621537377) · 9.052773, -79.483508 · **limited**

**Observación**

LOCAL01 32 and 33 support jointed roadway paving and a curbed grass edge, with a paved walk visible through the verge in 32.

**Contraste**

LOCAL01 32 looks south toward a curb return and grass verge. LOCAL01 33 looks northeast along slab-jointed pavement with a sloping verge on the right. The verges fall on the same general side under the opposing rays, though the exact junction corner is clearer in 32.

**Decisión de modelado**

Follow the slab joints and the visible curb return. Keep the verge and slope outside the road edge. Stop the walk at its last visible point and verify its landing and any ramp from the other side.

- local01:32 · [Mapillary 1323234462336957](https://www.mapillary.com/app/?pKey=1323234462336957) · [edward](https://www.mapillary.com/app/user/edward) · 2025-02-12 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.053012, -79.483454 · 27.1 m
- local01:33 · [Mapillary 1596715635059359](https://www.mapillary.com/app/?pKey=1596715635059359) · [ELasso](https://www.mapillary.com/app/user/ELasso) · 2024-09-27 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.052559, -79.483627 · 27.0 m

~~~sh
python3 field.py feature w621537377
~~~

## Calle M · w563407928 · LOCAL01

[w563407928](https://www.openstreetmap.org/way/563407928) · 9.041829, -79.492847 · **limited**

**Observación**

LOCAL01 34 supports localized pavement patches, a sloped gate apron and overhead utility lines. LOCAL01 35 leaves curb and gutter continuity uncertain.

**Contraste**

LOCAL01 34 looks north past a gated apron on the right and patched slabs. LOCAL01 35 looks south past an uneven edge on the left. Both are plausible along the mapped tertiary axis, but the 2024 virtual view and 2026 fixed view do not resolve the mapped west-side footpath outlet.

**Decisión de modelado**

Add the visible patch and apron at the gate, keeping the gutter opening where visible. Stop before the unseen outlet. Check the footpath landing and drainage beside the apron from curb height.

- local01:34 · [Mapillary 1581489273592608](https://www.mapillary.com/app/?pKey=1581489273592608) · [edward](https://www.mapillary.com/app/user/edward) · 2026-07-27 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.041587, -79.492813 · 27.1 m
- local01:35 · [Mapillary 1147465876256687](https://www.mapillary.com/app/?pKey=1147465876256687) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.042043, -79.492822 · 23.8 m

~~~sh
python3 field.py feature w563407928
~~~

## Villa Lucre · w684868252 · SM01

[w684868252](https://www.openstreetmap.org/way/684868252) · 9.037137, -79.481525 · **hold**

**Observación**

January 2024 frame 13 shows the curved roof, exposed trusses and projecting station body. Frame 14 shows its underside and paired supports beside traffic. Frame 15 shows separated elevated alignments. OSM v9 places the station at layer 3, Línea 2 w684868237 at layer 2 and identifies w684887081 as a platform. These tags give no metric clearance.

**Contraste**

Frames 13–15 all approach from the west or southwest. The separate span at right in 15 cannot be assigned to the station from these angles.

**Decisión de modelado**

Preserve the station hold. Check continuous track passage through the station and open traffic lanes on w1242057342 below. Verify n11541189926 and n11541189928 independently of steps w1324872928. Hold span assignment, pier positions, stair connections and clearance pending an opposite-side view.

- sm01:13 · [Mapillary 1841894709557596](https://www.mapillary.com/app/?pKey=1841894709557596) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.037115, -79.481987 · 50.9 m
- sm01:14 · [Mapillary 1426532014673728](https://www.mapillary.com/app/?pKey=1426532014673728) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.036838, -79.482029 · 64.5 m
- sm01:15 · [Mapillary 1351878468839394](https://www.mapillary.com/app/?pKey=1351878468839394) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.036618, -79.482067 · 82.8 m

~~~sh
python3 field.py feature w684868252
~~~

## P.H. Portoalegre · w1315431442 · SM01

[w1315431442](https://www.openstreetmap.org/way/1315431442) · 9.038898, -79.483980 · **limited**

**Observación**

Frame 16 shows a tall slab with repeated horizontal bands, a narrow visible side and a wider low volume in front. Recess depth and the connection to the lower volume remain uncertain. All three views date to January 2024. Both the apartment way and nearby building:part relation r18042481 carry building:levels=20 at v1. Their membership and geometry need reconciliation.

**Contraste**

Dark horizontal bands in the northern view in 16 suggest depth, but tree cover in 17–18 prevents a second view of the reveals or podium junction.

**Decisión de modelado**

Retain the tagged count once for the apparent tower pending a relation check. Compare the shaft and base silhouettes in 16. Require a clear east oblique showing slab undersides and returns before assigning recesses, podium ownership or entry geometry. Hold metric height.

- sm01:16 · [Mapillary 1135682294133837](https://www.mapillary.com/app/?pKey=1135682294133837) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.039798, -79.484117 · 100.7 m
- sm01:17 · [Mapillary 272570145926267](https://www.mapillary.com/app/?pKey=272570145926267) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.038476, -79.483053 · 112.1 m
- sm01:18 · [Mapillary 1448792125708073](https://www.mapillary.com/app/?pKey=1448792125708073) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.038842, -79.483346 · 70.0 m

~~~sh
python3 field.py feature w1315431442
~~~

## Avenida Domingo Díaz · w81816516 · SM01

[w81816516](https://www.openstreetmap.org/way/81816516) · 9.035276, -79.484608 · **limited**

**Observación**

OSM v4 marks this asphalt primary road as a one-way, three-lane bridge at layer 1 with foot=no. January 2024 frames 19 and 21 show opposing corridor views with barriers and elevated rail. Frame 20 shows overhead beams from a different alignment. The overview records separate crossings of Río Matías Hernández w29408106 by this road and by layer-1 footway w1294780851. A second road bridge w81816514 lies nearby.

**Contraste**

Frame 20 lies south of the selected road segment, offset toward the other carriageway. Its March 2025 crossheads are overhead, so they cannot establish the supports of the road bridge under traffic.

**Decisión de modelado**

Check both road approaches and the separate footway landings on each bank. Keep rail, roads, pedestrian routing and channel distinct. Hold barrier attribution, support locations, deck elevations, water level and clearances until a side view resolves the section.

- sm01:19 · [Mapillary 1419585872089986](https://www.mapillary.com/app/?pKey=1419585872089986) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.035326, -79.484476 · 15.5 m
- sm01:20 · [Mapillary 1172333664299696](https://www.mapillary.com/app/?pKey=1172333664299696) · [macarrizo05](https://www.mapillary.com/app/user/macarrizo05) · 2025-03-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.035151, -79.484581 · 14.2 m
- sm01:21 · [Mapillary 2403196673210035](https://www.mapillary.com/app/?pKey=2403196673210035) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.035222, -79.484800 · 22.0 m

~~~sh
python3 field.py feature w81816516
~~~

## parque recreativo el crisol · w575304230 · SM01

[w575304230](https://www.openstreetmap.org/way/575304230) · 9.049329, -79.473765 · **limited**

**Observación**

OSM v4 maps leisure=park near Calle 1 Colinas de Nazareth w179887081 and w387190541. January 2024 frame 22 shows low green edging turning beside a paved walk at the southwest corner. Frames 23–24 show grass, trees and equipment behind the edging. The views cover part of the perimeter and leave slope, openings and the far side uncertain.

**Contraste**

All three cameras in 22–24 sit along the west edge. The 17.4 m proximity of w179887081 to the target center does not identify which street appears along that edge.

**Decisión de modelado**

Retain the polygon and check the two road alignments before naming either frontage. Limit the green edge to observed stretches and keep the walk clear. Hold a continuous enclosure, step-free routes, equipment positions and grading.

- sm01:22 · [Mapillary 375995018765251](https://www.mapillary.com/app/?pKey=375995018765251) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.049187, -79.473964 · 27.0 m
- sm01:23 · [Mapillary 1074036560356110](https://www.mapillary.com/app/?pKey=1074036560356110) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.049496, -79.474029 · 34.4 m
- sm01:24 · [Mapillary 2424743224391790](https://www.mapillary.com/app/?pKey=2424743224391790) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.049350, -79.473997 · 25.6 m

~~~sh
python3 field.py feature w575304230
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
