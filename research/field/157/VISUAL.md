[Tocumen](README.md) · [#157](https://github.com/Rolilink/open-pty/issues/157)

# Tocumen · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Calle Primera Norte · w365610113 · CURB01

[w365610113](https://www.openstreetmap.org/way/365610113) · 9.073425, -79.360396 · **limited**

**Observación**

CURB01 frame 162 supports concrete carriageway and contrasting hard frontage and grassy margins in the visible area. CURB01 frame 163 leaves the curb side, continuity and current building or gate line unresolved. The mapped stream and nearby bridge are separate site features.

**Contraste**

CURB01 frame 162 (2024-09-10) looks along a concrete slab street with overhead utilities and a painted hump, consistent with the south-southeast run of the tagged concrete way. Its near right edge is obscured. CURB01 frame 163 (2019-02-15), from south of the station, is split between rough ground and an arched masonry frontage with hard paving. The seam and missing junction view prevent a reliable reverse match across Calle 3F, which OSM tags as asphalt.

**Decisión de modelado**

Keep the v11 concrete residential way and the separately tagged asphalt side street. Scope any margin treatment to the clear view. Check both curb returns at Calle 3F and walk the hard edge to establish whether it continues and where it drains.

- curb01:162 · [Mapillary 1065954388477041](https://www.mapillary.com/app/?pKey=1065954388477041) · [edward](https://www.mapillary.com/app/user/edward) · 2024-09-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.073552, -79.360428 · 14.5 m
- curb01:163 · [Mapillary 392968098376102](https://www.mapillary.com/app/?pKey=392968098376102) · [gondola](https://www.mapillary.com/app/user/gondola) · 2019-02-15 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.073300, -79.360403 · 13.8 m

~~~sh
python3 field.py feature w365610113
~~~

## Avenida José Agustín Arango · w557682190 · CURB01

[w557682190](https://www.openstreetmap.org/way/557682190) · 9.097313, -79.372583 · **hold**

**Observación**

CURB01 frames 164 and 165 establish an elevated pedestrian structure over the divided road during works. Temporary cones, exposed ground and unfinished edges leave present curb, sidewalk, crossing and landing connections unresolved.

**Contraste**

CURB01 frame 164 (2024-01-08) approaches the span from the east with a stair tower on the right and disturbed ground. CURB01 frame 165 (2024-01-08) approaches from the west with the tower on the left, a hard median and active roadworks. The reversal and nearby mapped w1258447682 fit the same crossing. The opposite-way view may be on w693032826 with its own lane tag.

**Decisión de modelado**

Keep the v9 one-way asphalt alignment, paired road, separately mapped layer-1 footbridge, steps, crossing and stop. Hold permanent edge and access details. Check both landings and the median after works, then review the bridge individually.

- curb01:164 · [Mapillary 292827803808325](https://www.mapillary.com/app/?pKey=292827803808325) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.097355, -79.372410 · 19.6 m
- curb01:165 · [Mapillary 925918238909158](https://www.mapillary.com/app/?pKey=925918238909158) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.097333, -79.372760 · 19.6 m

~~~sh
python3 field.py feature w557682190
~~~

## Calle Aeropuerto · w557125808 · CURB01

[w557125808](https://www.openstreetmap.org/way/557125808) · 9.086519, -79.384299 · **limited**

**Observación**

Use CURB01 frame 167 for the grass margin on the visible bridge approach. CURB01 frame 166 supports a hard curb around a nearby grassy turn, with the exact branch uncertain. The mapped ditch is separate. Neither view follows the sidewalk to the crossing or confirms shade at the stop.

**Contraste**

CURB01 frame 166 (2024-01-05) looks across a turning roadway edged by grass and curved curbs. The eastward ray from west of the station can pick up a roundabout branch. CURB01 frame 167 (2024-01-08) looks south along the approach and shows a covered span and stairs with grass beside the roadway. That ordering fits w1167189711 south of the camera and the covered steps in the OSM examples.

**Decisión de modelado**

Keep the v3 two-lane one-way asphalt alignment and separate bridge, stairs, paths and ditch. Limit edge treatment to the matched approach. Check from the roundabout exit and both stair landings to trace path connections and confirm the curved curb's branch.

- curb01:166 · [Mapillary 2146833865682299](https://www.mapillary.com/app/?pKey=2146833865682299) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.086483, -79.384419 · 13.7 m
- curb01:167 · [Mapillary 949665356786472](https://www.mapillary.com/app/?pKey=949665356786472) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.086622, -79.384281 · 11.6 m

~~~sh
python3 field.py feature w557125808
~~~

## Tocumen Cargo City · w1576429238 · EAST01

[w1576429238](https://www.openstreetmap.org/way/1576429238) · 9.085050, -79.369625 · **hold**

**Observación**

OSM v2 maps Tocumen Cargo City as industrial land with industrial=warehouse. The nearby one-way service road w1283317654 has no confirmed site connection in this sample. No matched frame is available.

**Contraste**

The clipped plan cannot establish a chamfer in the full boundary. The industrial=warehouse tag describes land use here.

**Decisión de modelado**

Retain the mapped land-use boundary and road direction. Check full outlines and shared nodes before assigning access. Hold building massing, loading areas and grades.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w1576429238
~~~

## Linea 2 (Ramal Aeropuerto) · w1053967040 · EAST01

[w1053967040](https://www.openstreetmap.org/way/1053967040) · 9.069447, -79.401782 · **limited**

**Observación**

Frames 33–35 from January 2024 show an elevated concrete deck, transverse caps, round columns, guardrails and a wooded verge. OSM v11 and nearby w1279197727 both carry subway bridge and layer 1 tags. Nearby w29409009 is a one-way concrete ramp.

**Contraste**

Frames 33–35 show the pier caps and guardrails from the side and below. Both w1053967040 and w1279197727 carry bridge=yes and layer=1.

**Decisión de modelado**

Preserve both rail alignments. Match the road bend to one-way link w29409009 before placing supports. Check the opening below the caps and keep piers clear of traffic. Hold exact pier ownership, spacing and clearance.

- east01:33 · [Mapillary 298940109919586](https://www.mapillary.com/app/?pKey=298940109919586) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.069540, -79.401826 · 11.4 m
- east01:34 · [Mapillary 430516059628301](https://www.mapillary.com/app/?pKey=430516059628301) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.069591, -79.401645 · 21.9 m
- east01:35 · [Mapillary 961729905348722](https://www.mapillary.com/app/?pKey=961729905348722) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.069453, -79.402039 · 28.2 m

~~~sh
python3 field.py feature w1053967040
~~~

## Estación La Siesta · w343340290 · EAST01

[w343340290](https://www.openstreetmap.org/way/343340290) · 9.080024, -79.356589 · **limited**

**Observación**

OSM v3 maps La Siesta bus station near one-way service road w560114207 and candidate approach w1430038431. The September 2024 view from the south in 37 shows a broad roof projecting past inset panels over a curbed island. Trees and vehicles obscure the January view in 36. Frame 38 faces a different frontage.

**Contraste**

The brief lists w1430038431 for sidewalk review without a highway tag. Frame 37 shows an island but cannot verify the path connection.

**Decisión de modelado**

Trace the service loop and verify the approach tags and shared nodes. Retain the visible overhang as a reference. Hold island placement, curb crossings and step-free access.

- east01:36 · [Mapillary 273612912498531](https://www.mapillary.com/app/?pKey=273612912498531) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.080093, -79.356238 · 39.4 m
- east01:37 · [Mapillary 2756590141187385](https://www.mapillary.com/app/?pKey=2756590141187385) · [edward](https://www.mapillary.com/app/user/edward) · 2024-09-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.079711, -79.356560 · 34.8 m
- east01:38 · [Mapillary 3715317035393160](https://www.mapillary.com/app/?pKey=3715317035393160) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.080199, -79.356186 · 48.4 m

~~~sh
python3 field.py feature w343340290
~~~

## Crowne Plaza · w383686047 · EAST01

[w383686047](https://www.openstreetmap.org/way/383686047) · 9.070183, -79.393745 · **hold**

**Observación**

OSM v3 tags Crowne Plaza as a hotel with six building levels. Frame 40 shows part of a pale block with vertical bays from the southwest. Its footprint match remains uncertain. The elevated crossing and red stair structure in 39 and 41 are consistent with layer 1 footbridge w1030479321.

**Contraste**

Trees obscure the building in 40 (2024). Frames 41 (2025) and 39 (2026) emphasize the separate footbridge and cannot verify the hotel façade.

**Decisión de modelado**

Keep the hotel footprint and tagged levels. Trace the bridge and stairs separately over the road. Hold hotel access, bay depth, returns and height until a clear corner and ground-floor view establish the match.

- east01:39 · [Mapillary 2241288803361121](https://www.mapillary.com/app/?pKey=2241288803361121) · [edward](https://www.mapillary.com/app/user/edward) · 2026-09-23 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.069343, -79.393642 · 93.5 m
- east01:40 · [Mapillary 1074846646991232](https://www.mapillary.com/app/?pKey=1074846646991232) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.069442, -79.394605 · 125.1 m
- east01:41 · [Mapillary 1832552840917819](https://www.mapillary.com/app/?pKey=1832552840917819) · [edward](https://www.mapillary.com/app/user/edward) · 2025-02-18 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.069548, -79.393236 · 89.8 m

~~~sh
python3 field.py feature w383686047
~~~

## Avenida La Siesta · w387429277 · LOCAL01

[w387429277](https://www.openstreetmap.org/way/387429277) · 9.080000, -79.356214 · **hold**

**Observación**

LOCAL01 480 shows a broken pavement edge by an apron, while 481 shows a raised frontage edge by a shelter. Their relationship to the station is unclear.

**Contraste**

LOCAL01 480 faces a broad paved apron and 481 faces roofed frontage. Neither fixed view follows the red way around its bend, so the concrete and one-way tags do not resolve the curb or the mapped green path connection.

**Decisión de modelado**

Retain the mapped road and paths. Hold the curb return and path crossing until a road-aligned view shows the bend and both path ends.

- local01:480 · [Mapillary 354863207442493](https://www.mapillary.com/app/?pKey=354863207442493) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.079821, -79.356303 · 22.1 m
- local01:481 · [Mapillary 7522482874511091](https://www.mapillary.com/app/?pKey=7522482874511091) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.080148, -79.356005 · 28.2 m

~~~sh
python3 field.py feature w387429277
~~~

## Calle Jilguero · w180018338 · LOCAL01

[w180018338](https://www.openstreetmap.org/way/180018338) · 9.092149, -79.382185 · **limited**

**Observación**

LOCAL01 482 shows a concrete edge strip on the east and a grass margin in the west foreground. LOCAL01 483 shows short concrete sections broken by grass along the west frontage.

**Contraste**

LOCAL01 482 looks north and 483 south along the nearly north–south residential axis. Both show unmarked paving consistent with tagged asphalt. The pavement looks dusty in 482, and parked vehicles hide parts of both edges.

**Decisión de modelado**

Use short concrete frontage sections and grass margins where exposed. Stop them at occluded edges and check the east side junction for a continuous walk or ramp.

- local01:482 · [Mapillary 311410578651264](https://www.mapillary.com/app/?pKey=311410578651264) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.091919, -79.382222 · 25.8 m
- local01:483 · [Mapillary 913580297230462](https://www.mapillary.com/app/?pKey=913580297230462) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.092385, -79.382111 · 27.3 m

~~~sh
python3 field.py feature w180018338
~~~

## Calle Guanico · w180030814 · LOCAL01

[w180030814](https://www.openstreetmap.org/way/180030814) · 9.081533, -79.396149 · **limited**

**Observación**

LOCAL01 484 supports a local raised edge below the fence and a rough roadside depression. LOCAL01 485 shows closely set walls beside the lane, with the pavement edge in shadow.

**Contraste**

LOCAL01 484 looks southeast with a raised fenced edge on the southwest side. LOCAL01 485 looks northwest along the same diagonal but shows frontage walls and a different edge treatment. Dusk and the 2015 date limit a current curb reading.

**Decisión de modelado**

Limit raised edge detail to the visible enclosure in 484. Stop at the obscured end and verify the wall return, drainage outlet and current grade from a closer daylight view.

- local01:484 · [Mapillary 552081062618994](https://www.mapillary.com/app/?pKey=552081062618994) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.081690, -79.396282 · 22.7 m
- local01:485 · [Mapillary 741207116550194](https://www.mapillary.com/app/?pKey=741207116550194) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.081356, -79.396008 · 25.0 m

~~~sh
python3 field.py feature w180030814
~~~

##  · w620656818 · LOCAL01

[w620656818](https://www.openstreetmap.org/way/620656818) · 9.110488, -79.374017 · **limited**

**Observación**

LOCAL01 486 and 487 show a broken yellow centerline and pale edge lines. LOCAL01 486 shows a grass-lined depression beyond the northeast edge line.

**Contraste**

LOCAL01 486 from 2018 looks northwest and 487 from 2015 southeast along the mapped diagonal. Both show marked asphalt consistent with the two-lane tags. The verge profiles vary with viewpoint and date.

**Decisión de modelado**

Apply the road markings only along the visible reach. Limit the verge depression to the exposed side and verify its continuity and driveway transitions before extending it.

- local01:486 · [Mapillary 735976013747836](https://www.mapillary.com/app/?pKey=735976013747836) · [stephanieev](https://www.mapillary.com/app/user/stephanieev) · 2018-10-15 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.110308, -79.373909 · 23.2 m
- local01:487 · [Mapillary 304700637809369](https://www.mapillary.com/app/?pKey=304700637809369) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.110638, -79.374105 · 19.2 m

~~~sh
python3 field.py feature w620656818
~~~

## Avenida José Agustín Arango · w560080723 · LOCAL01

[w560080723](https://www.openstreetmap.org/way/560080723) · 9.088755, -79.382031 · **limited**

**Observación**

LOCAL01 488 shows a raised curb and paved strip between the carriageway and fence. In LOCAL01 489, a truck obscures the commercial-side edge.

**Contraste**

LOCAL01 488 looks northeast with the fenced open tract on the right, and 489 looks southwest with it on the left. Lane markings fit the four-lane asphalt tags. The 2024 and 2025 views do not establish matching curb conditions on both sides.

**Decisión de modelado**

Model the visible fence-side curb and paved strip along the sampled reach. Stop before the side-road transitions and check both corners for ramps, crossings and bicycle markings.

- local01:488 · [Mapillary 1758536288354903](https://www.mapillary.com/app/?pKey=1758536288354903) · [edward](https://www.mapillary.com/app/user/edward) · 2025-03-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.088596, -79.382167 · 23.1 m
- local01:489 · [Mapillary 1865625063873362](https://www.mapillary.com/app/?pKey=1865625063873362) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.088979, -79.381885 · 29.6 m

~~~sh
python3 field.py feature w560080723
~~~

##  · w180030673 · LOCAL01

[w180030673](https://www.openstreetmap.org/way/180030673) · 9.079597, -79.397217 · **hold**

**Observación**

LOCAL01 490 shows a narrow concrete strip at a wall base, and 491 shows another hard edge in front of a wall. Neither establishes the target surface or a sidewalk connection.

**Contraste**

LOCAL01 490 and 491 are fixed frontage views near different ends of the mapped residential link. Both show wall bases, but neither reveals a continuous view along the orange axis.

**Decisión de modelado**

Keep the mapped link and hold surface and curb details. Check from the southern junction looking north, then verify the northern connection from within the link.

- local01:490 · [Mapillary 567120510936717](https://www.mapillary.com/app/?pKey=567120510936717) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.079175, -79.397180 · 46.8 m
- local01:491 · [Mapillary 176207464378619](https://www.mapillary.com/app/?pKey=176207464378619) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.080053, -79.397045 · 53.8 m

~~~sh
python3 field.py feature w180030673
~~~

## Punta del Este · w390852886 · LOCAL01

[w390852886](https://www.openstreetmap.org/way/390852886) · 9.094508, -79.387335 · **limited**

**Observación**

LOCAL01 492 shows grass against the traveled lane. LOCAL01 493 shows a short curved corner edge at the side opening, with the crossing treatment unclear.

**Contraste**

LOCAL01 492 looks north along the mapped axis with diffuse road edges. LOCAL01 493 looks south past a side-street opening with a clearer edge. The brown cast in the 2015 views leaves the tagged asphalt finish uncertain.

**Decisión de modelado**

Keep the tagged surface and limit the grass margin and curved corner treatment to visible portions. Verify the corner on foot before adding a ramp or crossing and check the surface in daylight.

- local01:492 · [Mapillary 892971471433644](https://www.mapillary.com/app/?pKey=892971471433644) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.094331, -79.387302 · 19.9 m
- local01:493 · [Mapillary 303254411266972](https://www.mapillary.com/app/?pKey=303254411266972) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.094697, -79.387387 · 21.7 m

~~~sh
python3 field.py feature w390852886
~~~

##  · w560087311 · LOCAL01

[w560087311](https://www.openstreetmap.org/way/560087311) · 9.084651, -79.365134 · **hold**

**Observación**

LOCAL01 494 shows an unmarked approach with overhead lines. LOCAL01 495 shows a gated frontage at the junction, with its connection to the target branch uncertain.

**Contraste**

LOCAL01 494 shows a road approach oblique to the target branch, and 495 faces a wall and gate. The fixed views do not resolve the turn onto the red way where the diagram changes direction.

**Decisión de modelado**

Retain the mapped bend. Hold the driveway transition and verge treatment until a view from the branch looking back ties the visible edge to the junction.

- local01:494 · [Mapillary 755942425073398](https://www.mapillary.com/app/?pKey=755942425073398) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.084605, -79.364937 · 22.3 m
- local01:495 · [Mapillary 482448826325681](https://www.mapillary.com/app/?pKey=482448826325681) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.084733, -79.365092 · 10.2 m

~~~sh
python3 field.py feature w560087311
~~~

##  · w620657653 · LOCAL01

[w620657653](https://www.openstreetmap.org/way/620657653) · 9.104544, -79.371711 · **limited**

**Observación**

LOCAL01 496 shows a hard forecourt edge opposite a rough green margin. LOCAL01 497 shows a raised curb on the east and a vegetated margin on the west.

**Contraste**

LOCAL01 496 looks north with the large commercial frontage on the east, consistent with the diagram. LOCAL01 497 looks south and confirms the yellow center marking on the tagged two-lane asphalt. Vehicles obscure parts of the junction.

**Decisión de modelado**

Keep the carriageway markings and use distinct hard and vegetated edges on the exposed portions. Stop at the junction and check the forecourt entry and curb returns without altering mapped building footprints.

- local01:496 · [Mapillary 1689969991408651](https://www.mapillary.com/app/?pKey=1689969991408651) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.104342, -79.371720 · 22.4 m
- local01:497 · [Mapillary 403109808930513](https://www.mapillary.com/app/?pKey=403109808930513) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.104770, -79.371731 · 25.0 m

~~~sh
python3 field.py feature w620657653
~~~

## Calle Marcos Gelabert · w557682176 · LOCAL01

[w557682176](https://www.openstreetmap.org/way/557682176) · 9.097365, -79.377576 · **limited**

**Observación**

LOCAL01 498 shows a rough east shoulder and a shaded wall-side edge. LOCAL01 499 shows concrete frontage paving interrupted by a visible grate on the east.

**Contraste**

LOCAL01 498 looks south and 499 north along the mapped tertiary way. Both show asphalt with no visible painted centerline on the sampled reach despite the two-lane tag. Glare and shadow limit the west-edge reading.

**Decisión de modelado**

Use unstriped asphalt and add the east-side grate only in the visible frontage section. Check whether it serves a continuous gutter before extending drainage or joining the paved strips.

- local01:498 · [Mapillary 1413792222908937](https://www.mapillary.com/app/?pKey=1413792222908937) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.097574, -79.377546 · 23.4 m
- local01:499 · [Mapillary 625925622992995](https://www.mapillary.com/app/?pKey=625925622992995) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.097208, -79.377566 · 17.4 m

~~~sh
python3 field.py feature w557682176
~~~

##  · w391283109 · LOCAL01

[w391283109](https://www.openstreetmap.org/way/391283109) · 9.101465, -79.380546 · **hold**

**Observación**

LOCAL01 500 and 501 leave the connector surface, curb and access unresolved. The pavement glimpse in 501 could belong to the adjoining street.

**Contraste**

LOCAL01 500 faces vegetation and a roof from near the mapped east–west road. LOCAL01 501 offers a side glimpse of pavement through trees. Neither fixed frame clearly shows the short north–south connector between the two mapped junctions.

**Decisión de modelado**

Retain the tagged asphalt connector as mapped. Hold curb, barrier and planting placement until views from both mapped junctions show the connector and its exits.

- local01:500 · [Mapillary 458506088542340](https://www.mapillary.com/app/?pKey=458506088542340) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.101882, -79.380476 · 46.8 m
- local01:501 · [Mapillary 907818883406374](https://www.mapillary.com/app/?pKey=907818883406374) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.101915, -79.380743 · 54.2 m

~~~sh
python3 field.py feature w391283109
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
