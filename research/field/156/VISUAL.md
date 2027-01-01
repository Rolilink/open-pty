[Las Mañanitas](README.md) · [#156](https://github.com/Rolilink/open-pty/issues/156)

# Las Mañanitas · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Parque Real · w1261921022 · CURB01

[w1261921022](https://www.openstreetmap.org/way/1261921022) · 9.071780, -79.414499 · **hold**

**Observación**

CURB01 frame 156 shows a curb beside grass and poles along one corridor edge. CURB01 frame 157 shows a break in the grass at a paved corner. Assignment to the selected station, curb continuity and shelter at mapped stop n5846672838 remain unverified.

**Contraste**

CURB01 frame 156 (2026-06-10) looks along marked asphalt past a fenced grass strip from southeast of the selected bend. CURB01 frame 157 (2024-01-05), shot from east of the station, looks obliquely across a curved paved apron toward a shaded frontage. The bend and frontage do not tie the two views to the same curb. The rays also approach nearby residential ways, including one-way w1261921017.

**Decisión de modelado**

Keep the v1 asphalt, two-lane one-way residential alignment and mapped stop point. Hold frontage, sidewalk and shelter details. Check both ends of the selected bend at pavement height with the branch junction and stop visible.

- curb01:156 · [Mapillary 2162322667935474](https://www.mapillary.com/app/?pKey=2162322667935474) · [edward](https://www.mapillary.com/app/user/edward) · 2026-06-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.071552, -79.414230 · 38.9 m
- curb01:157 · [Mapillary 1109691253651465](https://www.mapillary.com/app/?pKey=1109691253651465) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.071780, -79.414134 · 40.2 m

~~~sh
python3 field.py feature w1261921022
~~~

## Avenida Domingo Díaz · w29425516 · CURB01

[w29425516](https://www.openstreetmap.org/way/29425516) · 9.067422, -79.410765 · **limited**

**Observación**

Use the grassy curb-bounded median from CURB01 frame 159 and the outer paved edge near the stairs from CURB01 frame 158 as localized treatments. The pair supports distinct road, pedestrian span and rail levels. It leaves crossing controls, ramp continuity and deck clearances unresolved.

**Contraste**

CURB01 frame 158 (2024-01-05) looks west along the avenue toward stairs and a pedestrian span, with elevated rail on the right, consistent with the diagram placing the tracks north and the span west of the camera. CURB01 frame 159 (2024-01-05) looks obliquely across a raised grassy divider and the opposite roadway. It helps establish the divided section, with the stair landings outside the frame. OSM has two three-lane one-way asphalt ways here, layer-2 rail w618627370 and separately mapped layer-1 stairs w752853006.

**Decisión de modelado**

Keep the two carriageways and elevated routes separate. Limit median and edge treatment to the visible approach. Check the median ends and both stair landings from pavement level. Review the span individually.

- curb01:158 · [Mapillary 1873390046426933](https://www.mapillary.com/app/?pKey=1873390046426933) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.067454, -79.410638 · 14.4 m
- curb01:159 · [Mapillary 1249830329725081](https://www.mapillary.com/app/?pKey=1249830329725081) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.067531, -79.410833 · 14.1 m

~~~sh
python3 field.py feature w29425516
~~~

## Calle Unamuno · w1258901817 · CURB01

[w1258901817](https://www.openstreetmap.org/way/1258901817) · 9.094656, -79.407473 · **limited**

**Observación**

CURB01 frames 160 and 161 support a local paved surface and one narrow hard strip adjoining the grass, with a different edge on the bank side. Its use as a sidewalk, gutter or combined edge and its continuity through the side junction remain unclear.

**Contraste**

CURB01 frame 160 (2024-01-05) shows an uphill-looking paved run with a narrow concrete strip beside tall grass and a long low frontage on the right. CURB01 frame 161 (2024-01-05) shows a downhill-looking run with that grass, strip and low frontage on the left and a rising green bank on the right. The mirrored edges and opposing viewpoints fit the northwest–southeast tertiary reach. Nearby layer-1 bridge w1258901816 is a separate OSM way.

**Decisión de modelado**

Keep the tagged tertiary alignment and existing terrain. Use the asymmetric margins only where visible. Check the strip perpendicular to the road and at the side junction for drainage, breaks and crossings. Keep the nearby bridge as a separate feature.

- curb01:160 · [Mapillary 1172021940472187](https://www.mapillary.com/app/?pKey=1172021940472187) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.094735, -79.407580 · 14.7 m
- curb01:161 · [Mapillary 1097211234919953](https://www.mapillary.com/app/?pKey=1097211234919953) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.094561, -79.407334 · 18.5 m

~~~sh
python3 field.py feature w1258901817
~~~

## Mañanitas Country Club · w1482654895 · EAST01

[w1482654895](https://www.openstreetmap.org/way/1482654895) · 9.101907, -79.389565 · **hold**

**Observación**

OSM v1 maps a sports centre near service road w868476166. Estimated display grades range from 51.2 to 62.6 m across the 150 m sample. No matched view resolves the grounds.

**Contraste**

The leisure=sports_centre tag and proximity of w868476166 establish neither public access nor a level playing surface.

**Decisión de modelado**

Keep the mapped boundary, road and continuous terrain. Verify access rights separately from physical entry. Hold gates, field layout and grading.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w1482654895
~~~

## Parque Industrial y Corporativo Sur · w254084146 · EAST01

[w254084146](https://www.openstreetmap.org/way/254084146) · 9.062851, -79.406822 · **hold**

**Observación**

OSM v8 maps Parque Industrial y Corporativo Sur as industrial land. The sample has no matched view of the site or access from w180588664.

**Contraste**

The clipped landuse=industrial area and nearby highway=service way w180588664 establish neither a warehouse outline nor a driveway connection.

**Decisión de modelado**

Preserve the full mapped area and existing road nodes. Hold driveway links, building profiles, loading bays and yard grades.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w254084146
~~~

## Corredor Sur · w684868242 · EAST01

[w684868242](https://www.openstreetmap.org/way/684868242) · 9.068822, -79.407123 · **limited**

**Observación**

OSM v8 places Corredor Sur station on layer 2. Frames 27–28 show deep beams, columns and an arched roof over the Avenida Domingo Díaz corridor. Frame 27 shows roof framing and blue panels above the spans. The shelter in 29 remains unassigned.

**Contraste**

Frame 29 faces a curbside shelter. Its proximity to the station does not establish a route to steps w1266147653.

**Decisión de modelado**

Keep the raised station outline and open roadway below. Check the roof curve and beam undersides in section. Hold panel material, obscured pier bases and entrance links.

- east01:27 · [Mapillary 1401071527190136](https://www.mapillary.com/app/?pKey=1401071527190136) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.068610, -79.407853 · 83.6 m
- east01:28 · [Mapillary 357040300122285](https://www.mapillary.com/app/?pKey=357040300122285) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.068438, -79.407815 · 87.1 m
- east01:29 · [Mapillary 841743934303955](https://www.mapillary.com/app/?pKey=841743934303955) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.068396, -79.407610 · 71.3 m

~~~sh
python3 field.py feature w684868242
~~~

## Línea 2 · w1157924952 · EAST01

[w1157924952](https://www.openstreetmap.org/way/1157924952) · 9.068806, -79.406681 · **limited**

**Observación**

OSM v2 tags Línea 2 as a layer 2 subway bridge. Frames 31–32 show parallel elevated spans on columns. Frames 30 and 32 show a transverse span toward a roadside structure, a possible match for layer 1 footbridge w1266147654.

**Contraste**

Frames 30 and 32 show the underside and side edge of a transverse span but do not establish full enclosure or both landings.

**Decisión de modelado**

Trace w1157924952 and w1157924953 separately from the footway. Check both one-way carriageways below and trace steps w1266147656 to a landing before joining paths. Hold span assignment, pier spacing and clearances.

- east01:30 · [Mapillary 1631313837638482](https://www.mapillary.com/app/?pKey=1631313837638482) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.068923, -79.406742 · 14.6 m
- east01:31 · [Mapillary 900378532100448](https://www.mapillary.com/app/?pKey=900378532100448) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.068761, -79.406819 · 16.0 m
- east01:32 · [Mapillary 1079628183354496](https://www.mapillary.com/app/?pKey=1079628183354496) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.068889, -79.406895 · 25.4 m

~~~sh
python3 field.py feature w1157924952
~~~

## Parque Industrial y Corporativo Sur · w254084146 · EDGE01

[w254084146](https://www.openstreetmap.org/way/254084146) · 9.068172, -79.408247 · **hold**

**Observación**

OSM v8 maps industrial land. On 2024-01-05, EDGE01 62 shows a rolling gate and curved roof beside the surface road. Trees obscure the corner in EDGE01 63. A viaduct pier interrupts the view across Avenida Domingo Díaz in EDGE01 64. The roof and gate remain unassigned.

**Contraste**

EAST01 27–32 cover the station corridor. EDGE01 62 shows a gate near the north edge by the bend in w180588663. The earlier hold on a driveway from w180588664 stands.

**Decisión de modelado**

Keep the area, surface roads and elevated rail separate. Seek a signed view following the bend to the gate and a second roof angle before assigning buildings or yard access.

- edge01:62 · [Mapillary 1474103433529416](https://www.mapillary.com/app/?pKey=1474103433529416) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.068097, -79.408452 · 23.9 m
- edge01:63 · [Mapillary 1417505205785075](https://www.mapillary.com/app/?pKey=1417505205785075) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.068324, -79.408188 · 18.1 m
- edge01:64 · [Mapillary 1063566121408523](https://www.mapillary.com/app/?pKey=1063566121408523) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.068395, -79.408447 · 33.1 m

~~~sh
python3 field.py feature w254084146
~~~

## Mañanitas Country Club · w1482654895 · EDGE01

[w1482654895](https://www.openstreetmap.org/way/1482654895) · 9.100572, -79.388053 · **hold**

**Observación**

OSM v1 maps a sports centre. EDGE01 65 shows a long wall and vegetation on 2026-08-11. On 2026-12-30, parked vehicles and trees screen the verge in EDGE01 66–67. The elevated rail deck runs along the median. No field or signed club entry is visible.

**Contraste**

EAST01 sampled farther northwest. EDGE01 65–67 look along the highway near the southeast edge. Neither the wall nor roadside parking identifies the club or connects it to w868476166.

**Decisión de modelado**

Preserve the boundary, service road and continuous terrain. Display grades cannot establish a level field. Seek a signed approach and a side view of grade breaks. Verify access rights separately.

- edge01:65 · [Mapillary 1786375792533235](https://www.mapillary.com/app/?pKey=1786375792533235) · [edward](https://www.mapillary.com/app/user/edward) · 2026-08-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.100617, -79.387795 · 28.8 m
- edge01:66 · [Mapillary 1498493968463953](https://www.mapillary.com/app/?pKey=1498493968463953) · [edward](https://www.mapillary.com/app/user/edward) · 2026-12-30 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.100272, -79.388057 · 33.2 m
- edge01:67 · [Mapillary 3433433160186622](https://www.mapillary.com/app/?pKey=3433433160186622) · [edward](https://www.mapillary.com/app/user/edward) · 2026-12-30 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.100343, -79.387937 · 28.4 m

~~~sh
python3 field.py feature w1482654895
~~~

## Calle Principal · w620629958 · LOCAL01

[w620629958](https://www.openstreetmap.org/way/620629958) · 9.093464, -79.403690 · **limited**

**Observación**

LOCAL01 464 and 465 show a yellow center marking, white edge lines and concrete access slabs with a visible roadside drain opening on the raised frontage side.

**Contraste**

LOCAL01 464 looks northwest downhill and 465 southeast uphill along the mapped tertiary axis. The stepped frontage switches sides in the opposing views.

**Decisión de modelado**

Carry the pavement grade through the visible station and leave the drainage gap open beneath the visible access. Stop at the last clear apron and verify drain continuity, crest profile and curb transitions.

- local01:464 · [Mapillary 1150978352566720](https://www.mapillary.com/app/?pKey=1150978352566720) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.093362, -79.403516 · 22.2 m
- local01:465 · [Mapillary 1003008117921741](https://www.mapillary.com/app/?pKey=1003008117921741) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.093554, -79.403824 · 17.9 m

~~~sh
python3 field.py feature w620629958
~~~

##  · w620651219 · LOCAL01

[w620651219](https://www.openstreetmap.org/way/620651219) · 9.110737, -79.397664 · **limited**

**Observación**

LOCAL01 466 shows a concrete access slab and grassy road edge. In 467, a grass strip separates the pavement from a frontage path near a paved side opening.

**Contraste**

LOCAL01 466 looks south-southeast along the residential approach and 467 looks back north-northwest, with an opening on the right consistent with the mapped junction.

**Decisión de modelado**

Shape the visible grassy verge and taper the pavement into the side opening. End the frontage path where its connection becomes unclear and verify curb treatment and the path's continuity across the junction.

- local01:466 · [Mapillary 1343272776344844](https://www.mapillary.com/app/?pKey=1343272776344844) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.110897, -79.397708 · 18.4 m
- local01:467 · [Mapillary 2164939660505997](https://www.mapillary.com/app/?pKey=2164939660505997) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.110489, -79.397564 · 29.6 m

~~~sh
python3 field.py feature w620651219
~~~

## Avenida la Arena · w620635227 · LOCAL01

[w620635227](https://www.openstreetmap.org/way/620635227) · 9.103514, -79.401132 · **limited**

**Observación**

LOCAL01 468 shows a narrow roadside strip beside a low wall under overhanging vegetation. LOCAL01 469 shows a grass strip and short paved accesses along the corresponding side.

**Contraste**

LOCAL01 468 looks south-southwest and fixed frame 469 looks up the marked road in the reciprocal direction, consistent with the mapped tertiary axis. Shade and vehicles obscure parts of both edges.

**Decisión de modelado**

Use overhanging canopy above the visible wall-side verge and retain the breaks at paved accesses. Stop the edge detail at the shadowed junction and verify the corner, any pedestrian crossing and verge continuity in a clear view.

- local01:468 · [Mapillary 1404059406911611](https://www.mapillary.com/app/?pKey=1404059406911611) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.103755, -79.401081 · 27.2 m
- local01:469 · [Mapillary 228678390303717](https://www.mapillary.com/app/?pKey=228678390303717) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.103324, -79.401166 · 21.4 m

~~~sh
python3 field.py feature w620635227
~~~

##  · w620651211 · LOCAL01

[w620651211](https://www.openstreetmap.org/way/620651211) · 9.112040, -79.399545 · **limited**

**Observación**

LOCAL01 470 and 471 show a yellow center marking and a white edge line beside an uneven frontage strip. LOCAL01 471 shows pavement widening into a side opening opposite the wall.

**Contraste**

The painted roadside wall shifts from right in east-southeast LOCAL01 470 to left in west-northwest 471. The opening on the right in 471 fits the north-side branch on the residential diagram.

**Decisión de modelado**

Give the visible opening a short pavement return and retain the rough strip on the opposite edge. Stop at the turn into the branch and verify the corner shape and edge-line termination from the branch approach.

- local01:470 · [Mapillary 1219914098983612](https://www.mapillary.com/app/?pKey=1219914098983612) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.112124, -79.399730 · 22.4 m
- local01:471 · [Mapillary 1001533031400823](https://www.mapillary.com/app/?pKey=1001533031400823) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.111997, -79.399364 · 20.5 m

~~~sh
python3 field.py feature w620651211
~~~

##  · w620428788 · LOCAL01

[w620428788](https://www.openstreetmap.org/way/620428788) · 9.083647, -79.406472 · **limited**

**Observación**

LOCAL01 472 shows a shaded paved side opening by a large tree. LOCAL01 473 shows an awning over a recessed frontage with a paved pull-in beside the road.

**Contraste**

LOCAL01 472 looks southeast from near a branch and 473 looks northwest along the diagram's tertiary axis. Moving traffic hides the middle of the junction and makes the crossing layout uncertain.

**Decisión de modelado**

Show the visible paved approach and recess the shaded frontage behind the pull-in. Stop where parked and moving vehicles hide the edge and verify curb returns, ramp placement and crossing markings with a clear junction view.

- local01:472 · [Mapillary 1120856452484499](https://www.mapillary.com/app/?pKey=1120856452484499) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.083802, -79.406608 · 22.7 m
- local01:473 · [Mapillary 408400851968416](https://www.mapillary.com/app/?pKey=408400851968416) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.083504, -79.406314 · 23.6 m

~~~sh
python3 field.py feature w620428788
~~~

##  · w620629971 · LOCAL01

[w620629971](https://www.openstreetmap.org/way/620629971) · 9.093584, -79.403564 · **hold**

**Observación**

LOCAL01 474 and 475 show the Calle Principal frontage already visible in 465. The steps and drainage openings belong to that visible edge and cannot establish the branch's cross-section.

**Contraste**

LOCAL01 474 aims mostly across the junction along Calle Principal. LOCAL01 475 aims toward the residential branch on the diagram but presents the same raised frontage nearly face-on. The branch pavement and its entrance remain unresolved.

**Decisión de modelado**

Use the pinned residential centerline only at this station. Hold the mouth geometry and roadside details until a view from Calle Principal looking northeast up the branch confirms the pavement and curb transition.

- local01:474 · [Mapillary 1854369988319637](https://www.mapillary.com/app/?pKey=1854369988319637) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.093552, -79.403805 · 26.7 m
- local01:475 · [Mapillary 1218679682873746](https://www.mapillary.com/app/?pKey=1218679682873746) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.093441, -79.403651 · 18.5 m

~~~sh
python3 field.py feature w620629971
~~~

##  · w180392932 · LOCAL01

[w180392932](https://www.openstreetmap.org/way/180392932) · 9.095359, -79.396387 · **hold**

**Observación**

LOCAL01 476 shows pale pavement and a recessed roofed frontage along the possible approach. LOCAL01 477 leaves the surface transition at the junction obscured, and current conditions are unknown.

**Contraste**

Fixed LOCAL01 476 looks roughly northwest along the mapped residential leg, with a pale surface consistent with the concrete tag. Fixed 477 faces across a corner and gives little confirmation of the leg. Both views date to 2015.

**Decisión de modelado**

Retain the pinned centerline and concrete tag. Hold visual edge and roofed-frontage details until a current view along the way and a reverse view from the junction confirm the approach, surface and corner.

- local01:476 · [Mapillary 1507913152890663](https://www.mapillary.com/app/?pKey=1507913152890663) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.095172, -79.396231 · 26.9 m
- local01:477 · [Mapillary 374629070583484](https://www.mapillary.com/app/?pKey=374629070583484) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.095424, -79.396575 · 21.8 m

~~~sh
python3 field.py feature w180392932
~~~

## Calle Unamuno · w176381684 · LOCAL01

[w176381684](https://www.openstreetmap.org/way/176381684) · 9.097533, -79.410080 · **limited**

**Observación**

LOCAL01 478 shows overhead utilities beside the paved edge. LOCAL01 479 shows a broad hard-surfaced frontage merging with the road edge beneath trees.

**Contraste**

LOCAL01 478 looks southeast and 479 northwest along the straight mapped Calle Unamuno tertiary reach. Both show dashed yellow markings and paved roadside access, while shade hides some curb detail.

**Decisión de modelado**

Show a flush paved access where 479 exposes the join and place the overhead utility run along the visible reach. Stop at the obscured corner and verify whether a raised curb or separated footway continues beyond the apron.

- local01:478 · [Mapillary 1172794447067029](https://www.mapillary.com/app/?pKey=1172794447067029) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.097744, -79.410231 · 28.7 m
- local01:479 · [Mapillary 1187466102618758](https://www.mapillary.com/app/?pKey=1187466102618758) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.097319, -79.409912 · 30.0 m

~~~sh
python3 field.py feature w176381684
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
