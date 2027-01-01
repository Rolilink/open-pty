[Ernesto Córdoba Campos](README.md) · [#172](https://github.com/Rolilink/open-pty/issues/172)

# Ernesto Córdoba Campos · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Calle Las Peras · w660846470 · CURB01

[w660846470](https://www.openstreetmap.org/way/660846470) · 9.076580, -79.503455 · **limited**

**Observación**

CURB01 frame 192 supports a local rough verge beside projecting roof edges. CURB01 frame 193 supports local paved frontage interruptions and metal gate or grille detail. Neither gives a clear continuous curb line. The nearby tagged bus platform does not establish shelter or shade, and the bridge is a separate tagged way.

**Contraste**

CURB01 frame 192 on 2024-01-07 looks southwest down the graded residential line, with eave shade, a pale roadway with a longitudinal joint and an irregular grassy or stony edge. CURB01 frame 193 on 2024-01-08 looks northeast uphill between closer fronts, metal grilles and intermittent paved thresholds partly hidden by parked vehicles. The opposite headings and grade reversal fit the OSM residential diagonal. The views plausibly straddle the station and show different frontages.

**Decisión de modelado**

Vary eave projection, setback and short hard or soft frontage edges within the matched ordinary residential sample. Keep the tagged road and platform locations. Walk both edges past the station and capture the stop side-on to locate gaps, steps, runoff paths and any shade.

- curb01:192 · [Mapillary 1153718042539987](https://www.mapillary.com/app/?pKey=1153718042539987) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.076692, -79.503363 · 16.0 m
- curb01:193 · [Mapillary 853731713174040](https://www.mapillary.com/app/?pKey=853731713174040) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.076470, -79.503527 · 14.5 m

~~~sh
python3 field.py feature w660846470
~~~

## Calle Juan Meloni · w1256162557 · CURB01

[w1256162557](https://www.openstreetmap.org/way/1256162557) · 9.079942, -79.512904 · **limited**

**Observación**

CURB01 frame 194 supports a verge between road and path on the visible approach. CURB01 frame 195 supports railed separation around the crossing. Together they support keeping the path visually distinct from the roadway. Use, continuity and the exact approach-to-deck joins remain unresolved.

**Contraste**

On 2024-01-07, CURB01 frame 194 looks roughly southeast along the marked road, with a separated paved strip to the left and an open gravel area to the right. CURB01 frame 195 looks northwest from near the stream crossing toward a gateway, with railings beside offset paved strips. The opposing road axes and crossing position fit the diagram. OSM has a secondary approach, a separate layered road bridge and a separate layered footway crossing. The nearby segregated cycleway tag alone cannot assign the strips in the photos.

**Decisión de modelado**

Keep the mapped approach, road deck, footway crossing and stream distinct. Limit any verge detail to matched edges. Check both banks from the side and trace the path to the tagged crossing and cycleway before modeling joins, rail extents or ramp profiles.

- curb01:194 · [Mapillary 371820888891683](https://www.mapillary.com/app/?pKey=371820888891683) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.080047, -79.512937 · 12.2 m
- curb01:195 · [Mapillary 1195178031639962](https://www.mapillary.com/app/?pKey=1195178031639962) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.079833, -79.512794 · 17.0 m

~~~sh
python3 field.py feature w1256162557
~~~

## Calle de los Cabos · w1266852284 · CURB01

[w1266852284](https://www.openstreetmap.org/way/1266852284) · 9.093717, -79.532329 · **hold**

**Observación**

CURB01 frame 196 shows a pavement-to-grass edge at the junction. CURB01 frame 197 shows a shaded edge with an obscured continuation. The exact receiving branch, curb transitions and pedestrian connection remain unclear. The visible bus supplies no stop or shelter location.

**Contraste**

On 2024-01-07, CURB01 frame 196 looks roughly northeast across a broad paved junction mouth and a grassy nose, with the grade-separated crossing farther up the arterial. CURB01 frame 197 looks southeast from near the arterial into a shaded side approach, where vegetation and a bus obscure the edge. The camera rays meet at the mouth from different branches. The crossing orients CURB01 frame 196 to the corridor but neither view resolves which edge belongs to the short east-west one-way tertiary way versus the adjacent primary link or parallel tertiary line.

**Decisión de modelado**

Keep the tagged one-way links and separate footbridge and steps. Hold island limits, curb returns, ramps and any stop furniture. Take a perpendicular view across the connector mouth plus a view west from the east leg to trace both curb lines around the nose.

- curb01:196 · [Mapillary 1613940342756389](https://www.mapillary.com/app/?pKey=1613940342756389) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.093622, -79.532394 · 12.6 m
- curb01:197 · [Mapillary 787620223153657](https://www.mapillary.com/app/?pKey=787620223153657) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.093826, -79.532428 · 16.3 m

~~~sh
python3 field.py feature w1266852284
~~~

## Yappy Park · w1287516768 · EDGE01

[w1287516768](https://www.openstreetmap.org/way/1287516768) · 9.094471, -79.475527 · **hold**

**Observación**

OSM v2 maps Yappy Park for soccer and padel. On 2026-01-21, EDGE01 15 shows high mesh above a roadside wall and EDGE01 17 shows a grassy bank on the left with a bus blocking the right. EDGE01 16 (2026-02-26) shows a curb, paved strip and trees behind a fence. Road surfaces and estimated grades establish neither a court level nor a deck.

**Contraste**

The right-hand mesh in EDGE01 15 fits the south boundary if facing west. The ray marks the target bearing only. EDGE01 16 cannot confirm the same fence, and EDGE01 17 leaves the bank's relation to the courts unclear. None shows a service road connection.

**Decisión de modelado**

Keep the outline, residential road w1011244928 and service way w1307582957 separate. Seek a signed frontage view tracing any gate from the curb and a side view showing bank crest, toe and court contact before adding access or grading.

- edge01:15 · [Mapillary 1412807470284214](https://www.mapillary.com/app/?pKey=1412807470284214) · [ninoshka2020](https://www.mapillary.com/app/user/ninoshka2020) · 2026-01-21 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.094458, -79.475293 · 25.8 m
- edge01:16 · [Mapillary 953462690339349](https://www.mapillary.com/app/?pKey=953462690339349) · [edward](https://www.mapillary.com/app/user/edward) · 2026-02-26 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.094277, -79.475832 · 39.8 m
- edge01:17 · [Mapillary 1614488282887293](https://www.mapillary.com/app/?pKey=1614488282887293) · [ninoshka2020](https://www.mapillary.com/app/user/ninoshka2020) · 2026-01-21 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.094280, -79.476157 · 72.5 m

~~~sh
python3 field.py feature w1287516768
~~~

## Cinta Norteña · w858710470 · LOCAL01

[w858710470](https://www.openstreetmap.org/way/858710470) · 9.081904, -79.514241 · **limited**

**Observación**

LOCAL01 222 and 223 show a raised planted divider and marked traffic lanes. LOCAL01 223 shows stripes at a side-road mouth across the divider.

**Contraste**

LOCAL01 222 and 223 show the grassy median on opposite sides of the images and a similar commercial frontage. The oblique headings and the parallel carriageways in the v4 diagram leave exact crossing placement uncertain.

**Decisión de modelado**

Keep the planted divider raised along the visible stretch. Pin the striped crossing to its side-road mouth before placing curb openings, and check the mapped footpath connection separately.

- local01:222 · [Mapillary 1234285677980186](https://www.mapillary.com/app/?pKey=1234285677980186) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.082104, -79.514267 · 22.3 m
- local01:223 · [Mapillary 3778801525671985](https://www.mapillary.com/app/?pKey=3778801525671985) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.081812, -79.514076 · 20.8 m

~~~sh
python3 field.py feature w858710470
~~~

##  · w621303693 · LOCAL01

[w621303693](https://www.openstreetmap.org/way/621303693) · 9.077946, -79.506323 · **limited**

**Observación**

LOCAL01 224 and 225 show a paved local street with a variable edge of gravel or hard apron at nearby frontages. LOCAL01 224 shows a low wall and fence opposite.

**Contraste**

LOCAL01 224 looks northeast with the blue frontage on the left and 225 southwest with it on the right, consistent with the same side of the v2 residential axis. The dates and strong color cast in 225 limit finish comparisons.

**Decisión de modelado**

Vary verge and apron treatment only where visible along this reach. Preserve the nearby landmark frontage as a separate feature. Check the mapped footpath tie-in and curb continuity at the corner.

- local01:224 · [Mapillary 1724366415622129](https://www.mapillary.com/app/?pKey=1724366415622129) · [edward](https://www.mapillary.com/app/user/edward) · 2025-04-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.077755, -79.506461 · 26.0 m
- local01:225 · [Mapillary 2093070431556760](https://www.mapillary.com/app/?pKey=2093070431556760) · [edward](https://www.mapillary.com/app/user/edward) · 2026-05-27 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.078093, -79.506232 · 19.2 m

~~~sh
python3 field.py feature w621303693
~~~

##  · w619449166 · LOCAL01

[w619449166](https://www.openstreetmap.org/way/619449166) · 9.082678, -79.456014 · **limited**

**Observación**

LOCAL01 226 and 227 support a curved, jointed paved corridor with near-road grass and set-back walls. The feeder connection and curb breaks are unresolved.

**Contraste**

LOCAL01 226 follows a leftward sweep and 227 looks across a rightward sweep by a similar walled frontage. The v11 curve has a parallel road and a roundabout feeder, so the views may occupy different legs. The capture years differ.

**Decisión de modelado**

Keep the grass verge and walls set back on the visible curve. Hold feeder and roundabout curb edits until a matching approach view establishes the correct leg and driveway openings.

- local01:226 · [Mapillary 1484902260466718](https://www.mapillary.com/app/?pKey=1484902260466718) · [edward](https://www.mapillary.com/app/user/edward) · 2026-12-22 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.082493, -79.455970 · 21.0 m
- local01:227 · [Mapillary 1110854303393964](https://www.mapillary.com/app/?pKey=1110854303393964) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.082787, -79.456248 · 28.4 m

~~~sh
python3 field.py feature w619449166
~~~

## Avenida del Rocio · w620699774 · LOCAL01

[w620699774](https://www.openstreetmap.org/way/620699774) · 9.084964, -79.518753 · **limited**

**Observación**

LOCAL01 228 and 229 show curbed grass with palms and clipped shrubs between paved legs. LOCAL01 229 also shows a narrow paved route beyond the outer right curb.

**Contraste**

LOCAL01 228 looks southwest and 229 northeast along the v7 axis. Both show the planted strip on the left, consistent with views from opposite legs of the paired lines. Neither view establishes a median opening.

**Decisión de modelado**

Retain the planted median between the mapped legs on the visible reach. Check which leg carries the outer paved route and locate any median breaks or crossing ramps before extending it.

- local01:228 · [Mapillary 1410435366252877](https://www.mapillary.com/app/?pKey=1410435366252877) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.085083, -79.518578 · 23.4 m
- local01:229 · [Mapillary 1477048936567817](https://www.mapillary.com/app/?pKey=1477048936567817) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.084830, -79.518901 · 22.0 m

~~~sh
python3 field.py feature w620699774
~~~

##  · w672981496 · LOCAL01

[w672981496](https://www.openstreetmap.org/way/672981496) · 9.088682, -79.464586 · **limited**

**Observación**

LOCAL01 230 shows a narrow wall-side verge at the bend. LOCAL01 231 shows a curbed grass strip with palms between paved runs.

**Contraste**

LOCAL01 230 (2026) looks east-southeast along a bend beside a dark wall, while 231 (2024) looks back west with a planted strip on the left. The paired OSM lines fit the divided layout, but the fixed view and opposite approaches leave the exact tie-in and any change between years uncertain.

**Decisión de modelado**

Follow the mapped bend and keep the planted separator distinct from the outer verge. Stop at the visible curb run and check a same-side view of the branch before adding its curb transition.

- local01:230 · [Mapillary 25665366579828814](https://www.mapillary.com/app/?pKey=25665366579828814) · [edward](https://www.mapillary.com/app/user/edward) · 2026-02-26 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.088748, -79.464722 · 16.6 m
- local01:231 · [Mapillary 1158980122185684](https://www.mapillary.com/app/?pKey=1158980122185684) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.088675, -79.464313 · 30.1 m

~~~sh
python3 field.py feature w672981496
~~~

##  · w366208561 · LOCAL01

[w366208561](https://www.openstreetmap.org/way/366208561) · 9.085871, -79.462135 · **limited**

**Observación**

LOCAL01 232 shows a rounded curb return at a paved entrance. LOCAL01 233 shows a raised grass separator and a narrow verge beside the wall.

**Contraste**

LOCAL01 232 looks nearly north across a paved opening toward a recessed gate. LOCAL01 233 looks southeast along the divided concrete corridor. The OSM diagram has a transverse connection, but the gate view alone cannot place a public pedestrian crossing.

**Decisión de modelado**

Keep a curb break at the visible entrance and end the return at the driveway apron. Check the gate-side corner and median opening before connecting a pedestrian route.

- local01:232 · [Mapillary 386579551021411](https://www.mapillary.com/app/?pKey=386579551021411) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.085668, -79.462117 · 22.5 m
- local01:233 · [Mapillary 1243126063188168](https://www.mapillary.com/app/?pKey=1243126063188168) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.086017, -79.462291 · 23.6 m

~~~sh
python3 field.py feature w366208561
~~~

##  · w508520650 · LOCAL01

[w508520650](https://www.openstreetmap.org/way/508520650) · 9.085666, -79.462177 · **limited**

**Observación**

LOCAL01 234 and 235 show jointed concrete, a tight grass margin along the wall and a raised, planted separator across the carriageway.

**Contraste**

LOCAL01 234 looks north-northwest with the wall and utility line to the left. LOCAL01 235 looks south-southeast with those edges to the right. The reversal fits the mapped paired carriageways, while travel direction comes from the OSM one-way tag.

**Decisión de modelado**

Carry the concrete joints and wall-side grass margin through the visible straight run. Stop the separator detail at the cross-connection and inspect its opening before shaping the curb ends.

- local01:234 · [Mapillary 1159030631938515](https://www.mapillary.com/app/?pKey=1159030631938515) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.085479, -79.462127 · 21.5 m
- local01:235 · [Mapillary 1706883319719083](https://www.mapillary.com/app/?pKey=1706883319719083) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.085842, -79.462216 · 19.9 m

~~~sh
python3 field.py feature w508520650
~~~

##  · w623531864 · LOCAL01

[w623531864](https://www.openstreetmap.org/way/623531864) · 9.097964, -79.513099 · **hold**

**Observación**

LOCAL01 236 supports an asphalt approach with a grassy shoulder in the foreground. LOCAL01 237 leaves the shelter-side curb and any crossing connection obscured.

**Contraste**

LOCAL01 236 looks west toward a bend with a road-narrows sign and distant rails. LOCAL01 237 looks southeast from beside a shelter that blocks the near edge. The OSM bend fits the approaches, but the tertiary line and these views leave the rails and road structure unresolved.

**Decisión de modelado**

Retain the mapped road curve and hold deck, railing and shelter placement. Check an unobstructed view through the bend and a side view of the drainage or structure before adding geometry.

- local01:236 · [Mapillary 462342189720752](https://www.mapillary.com/app/?pKey=462342189720752) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.097941, -79.512930 · 18.8 m
- local01:237 · [Mapillary 1393494987999574](https://www.mapillary.com/app/?pKey=1393494987999574) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.098112, -79.513189 · 19.2 m

~~~sh
python3 field.py feature w623531864
~~~

## Calle de los Cabos · w74113660 · LOCAL01

[w74113660](https://www.openstreetmap.org/way/74113660) · 9.093731, -79.529292 · **limited**

**Observación**

LOCAL01 238 shows the asphalt meeting the side-road apron. LOCAL01 239 shows a yellow center marking, white edge lines and driveway aprons spanning a roadside drainage depression.

**Contraste**

LOCAL01 238 looks west-southwest past a side-road mouth and LOCAL01 239 looks east-northeast along marked asphalt. The reversed approaches fit the OSM curve and south-side branch pattern. Shade hides parts of the verge.

**Decisión de modelado**

Use the visible marking pattern and keep the side-road apron open. Limit the drainage shape to the exposed frontage and inspect continuity beneath the driveways and around the bend.

- local01:238 · [Mapillary 1895882300856594](https://www.mapillary.com/app/?pKey=1895882300856594) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.093815, -79.529148 · 18.3 m
- local01:239 · [Mapillary 698637645711721](https://www.mapillary.com/app/?pKey=698637645711721) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.093693, -79.529555 · 29.2 m

~~~sh
python3 field.py feature w74113660
~~~

## Avenida del Rocio · w858710463 · LOCAL01

[w858710463](https://www.openstreetmap.org/way/858710463) · 9.084523, -79.519313 · **limited**

**Observación**

LOCAL01 240 shows concrete beside a curbed palm strip. LOCAL01 241 shows a rounded grass median nose with a utility pole near its end.

**Contraste**

LOCAL01 240 looks east-northeast with a planted separator on the right. LOCAL01 241 looks southwest beside a rounded separator nose and transverse pavement. These views fit the paired OSM alignment, but the junction crop leaves the far curb transition unclear.

**Decisión de modelado**

Round the visible median end and place the pole within the grass. Stop at the junction opening and look for both curb faces before adding ramps, crossing paint or a bicycle connection.

- local01:240 · [Mapillary 478831481263795](https://www.mapillary.com/app/?pKey=478831481263795) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.084455, -79.519527 · 24.7 m
- local01:241 · [Mapillary 1322245659163251](https://www.mapillary.com/app/?pKey=1322245659163251) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.084705, -79.519146 · 27.2 m

~~~sh
python3 field.py feature w858710463
~~~

## Avenida 3era · w554050391 · LOCAL01

[w554050391](https://www.openstreetmap.org/way/554050391) · 9.089436, -79.501438 · **limited**

**Observación**

LOCAL01 242 shows exposed soil and vegetation beside the pavement. LOCAL01 243 shows a local change to harder frontage at the road edge.

**Contraste**

LOCAL01 242 looks east-southeast along asphalt with a rough, vegetated edge. LOCAL01 243 looks west-northwest past a low roof and an uneven roadside margin. The headings fit the OSM axis, but neither view locates the green spur's landing confidently.

**Decisión de modelado**

Vary the surface at the visible pavement edge and keep the mapped spur as a separate line. Hold its curb treatment and grade until the mouth can be seen from the spur itself.

- local01:242 · [Mapillary 1116389819467292](https://www.mapillary.com/app/?pKey=1116389819467292) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.089540, -79.501657 · 26.8 m
- local01:243 · [Mapillary 325762010556753](https://www.mapillary.com/app/?pKey=325762010556753) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.089310, -79.501211 · 28.6 m

~~~sh
python3 field.py feature w554050391
~~~

##  · w623467927 · LOCAL01

[w623467927](https://www.openstreetmap.org/way/623467927) · 9.084006, -79.501913 · **limited**

**Observación**

LOCAL01 244 shows narrow asphalt under overhead wires. LOCAL01 245 shows an exposed paved entrance apron on one side and dense vegetation at the other edge.

**Contraste**

LOCAL01 244 looks southeast and LOCAL01 245 northwest, in line with the short diagonal OSM residential segment. A parked vehicle and shade mask one edge in 244, while foliage masks an edge in 245. The corner profiles remain uncertain.

**Decisión de modelado**

Use the visible apron as a local edge break and keep the overhead wires above the open roadway. Stop at the mapped endpoints and verify the concealed edges and any pedestrian or bicycle separation from corner views.

- local01:244 · [Mapillary 1710076676433706](https://www.mapillary.com/app/?pKey=1710076676433706) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.084172, -79.502048 · 23.7 m
- local01:245 · [Mapillary 792782956162793](https://www.mapillary.com/app/?pKey=792782956162793) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.083887, -79.501754 · 21.9 m

~~~sh
python3 field.py feature w623467927
~~~

## Vía Panamá Norte · w808259815 · LOCAL01

[w808259815](https://www.openstreetmap.org/way/808259815) · 9.099957, -79.502876 · **limited**

**Observación**

LOCAL01 246 and 247 show dashed lane markings, a curbed grass median and a paved outer edge interrupted by access pavement. Its pedestrian or bicycle use is unclear.

**Contraste**

The eastward and westward views follow the v15 divided alignment. The same orange frontage switches sides and the grass median lies between the mapped carriageways. The westward view may be aimed back along the way.

**Decisión de modelado**

Model the curbed median and the visible outer pavement break. Stop before the bend hides either edge. Check the access tie-in and outer strip designation before extending them.

- local01:246 · [Mapillary 1933067000469570](https://www.mapillary.com/app/?pKey=1933067000469570) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.099892, -79.503150 · 31.0 m
- local01:247 · [Mapillary 1145612443151235](https://www.mapillary.com/app/?pKey=1145612443151235) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.100018, -79.502527 · 38.9 m

~~~sh
python3 field.py feature w808259815
~~~

## Carretera Transístmica · w1194857110 · LOCAL01

[w1194857110](https://www.openstreetmap.org/way/1194857110) · 9.085212, -79.527993 · **limited**

**Observación**

LOCAL01 248 and 249 support a covered pedestrian span with an edge railing and a visible red support. The diagram puts the crossing northwest of the orange station, and the photos leave the full approach layout unresolved.

**Contraste**

The northwest view in 248 shows a covered span ahead near the mapped footpath crossing. The southeast fixed view in 249 shows a near support and partial span. The 2025 fence and canopy and the 2026 foreground pavement do not establish the same outer-edge layout.

**Decisión de modelado**

Keep the span on the mapped crossing and the roadway open beneath it. Stop the treatment at the visible supports. Verify stair and path tie-ins, clearance and current roadside barriers from a side view.

- local01:248 · [Mapillary 1883564052964515](https://www.mapillary.com/app/?pKey=1883564052964515) · [EHtmp2033](https://www.mapillary.com/app/user/EHtmp2033) · 2026-12-23 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.085060, -79.527839 · 23.9 m
- local01:249 · [Mapillary 686699103752428](https://www.mapillary.com/app/?pKey=686699103752428) · [edward](https://www.mapillary.com/app/user/edward) · 2025-04-29 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.085389, -79.528073 · 21.4 m

~~~sh
python3 field.py feature w1194857110
~~~

## Carretera Transístmica · w1262547635 · LOCAL01

[w1262547635](https://www.openstreetmap.org/way/1262547635) · 9.086555, -79.529891 · **limited**

**Observación**

LOCAL01 250 shows a short outer-edge railing and a yellow curb end. LOCAL01 251 shows a rounded grass curb beside a driveway. The pair leaves any link between the railing and the mapped drainage unverified.

**Contraste**

Frame 250 looks southeast down the divided road. The roughly west-northwest fixed view in 251 shows the median on the opposite side of the image and a curbed access on the right. The v3 frontage network fits the corridor, but the exact access and edge correspondence across years is uncertain.

**Decisión de modelado**

Keep the rail and the rounded driveway nose as separate details. End each where the frame loses the edge, and confirm its position against the mapped frontage junctions before placing it. Hold any culvert or bridge treatment.

- local01:250 · [Mapillary 1384501658905304](https://www.mapillary.com/app/?pKey=1384501658905304) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.086685, -79.530032 · 21.2 m
- local01:251 · [Mapillary 2261750254761782](https://www.mapillary.com/app/?pKey=2261750254761782) · [EHtmp2033](https://www.mapillary.com/app/user/EHtmp2033) · 2026-12-23 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.086486, -79.529664 · 26.1 m

~~~sh
python3 field.py feature w1262547635
~~~

##  · w620699452 · LOCAL01

[w620699452](https://www.openstreetmap.org/way/620699452) · 9.082301, -79.524331 · **limited**

**Observación**

LOCAL01 253 shows narrow unmarked pavement with seams and a curbed grass strip. LOCAL01 252 shows shade and an oblique view of the road edge, with the corner partly screened.

**Contraste**

Frame 253 looks northeast along the residential leg toward the v4 turn. The southwest-aimed frame 252 is dominated by a tree and wall and catches pavement at one side. It gives limited confirmation of the precise junction.

**Decisión de modelado**

Model the visible pavement seams and the short grass verge on the approach. Stop at the screened corner. Check the curb return and any pedestrian continuation from the far leg.

- local01:252 · [Mapillary 1159813585218964](https://www.mapillary.com/app/?pKey=1159813585218964) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.082369, -79.524123 · 24.1 m
- local01:253 · [Mapillary 1134453631178525](https://www.mapillary.com/app/?pKey=1134453631178525) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.082157, -79.524461 · 21.3 m

~~~sh
python3 field.py feature w620699452
~~~

## Avenida del Rocio · w74116717 · LOCAL01

[w74116717](https://www.openstreetmap.org/way/74116717) · 9.083064, -79.525940 · **limited**

**Observación**

LOCAL01 254 and 255 show unmarked pavement, overhead utilities and intermittent paved frontage strips cut by entrances. Shaded edges obscure some curb transitions.

**Contraste**

East-southeast 254 and westbound-facing 255 show the same overhead street feature from opposite sides and follow the bend in the v10 secondary way. The views confirm the reach more clearly than either corner.

**Decisión de modelado**

Use short paved frontage strips broken at visible driveway cuts. Keep overhead utilities above the street and protect the overhead feature as existing context. Verify corner ramps, strip continuity and the overhead feature's form before adding detail.

- local01:254 · [Mapillary 1062193425389104](https://www.mapillary.com/app/?pKey=1062193425389104) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.083120, -79.526160 · 25.0 m
- local01:255 · [Mapillary 838458928325923](https://www.mapillary.com/app/?pKey=838458928325923) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.083074, -79.525688 · 27.8 m

~~~sh
python3 field.py feature w74116717
~~~

##  · w1214397549 · LOCAL01

[w1214397549](https://www.openstreetmap.org/way/1214397549) · 9.101838, -79.495599 · **hold**

**Observación**

LOCAL01 256 and 257 give arterial context only. The spur's surface, slope and curb transition at the bend are unresolved.

**Contraste**

South-facing 256 looks across arterial pavement and a grass divider. Southeast-aimed 257 principally shows the arterial and paved outer strip. The views do not trace the v1 residential spur through its mapped bend.

**Decisión de modelado**

Keep the mapped spur alignment and hold photo-based edge details. Verify the mouth and the bend from a view taken on the spur before adding a curb cut, verge or driveway grade.

- local01:256 · [Mapillary 1197118471425810](https://www.mapillary.com/app/?pKey=1197118471425810) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.102110, -79.495581 · 30.1 m
- local01:257 · [Mapillary 1206382740555348](https://www.mapillary.com/app/?pKey=1206382740555348) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.102143, -79.495946 · 50.9 m

~~~sh
python3 field.py feature w1214397549
~~~

##  · w623177446 · LOCAL01

[w623177446](https://www.openstreetmap.org/way/623177446) · 9.088145, -79.497397 · **hold**

**Observación**

LOCAL01 258 shows a paved approach meeting a rough turnout. LOCAL01 259 shows sloped frontage aprons, with the target leg and its edge obscured.

**Contraste**

Frame 258 looks northwest up a sloping street across a rough corner edge. Northeast-facing 259 looks toward gated frontage. Neither clearly follows the short v2 leg running north-northeast past the junction.

**Decisión de modelado**

Hold the spur grade and corner geometry. Check from inside the north-northeast leg to identify the actual turnout, curb break and drainage path before extending the approach.

- local01:258 · [Mapillary 1107983880279350](https://www.mapillary.com/app/?pKey=1107983880279350) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.087988, -79.497254 · 23.4 m
- local01:259 · [Mapillary 441523168804682](https://www.mapillary.com/app/?pKey=441523168804682) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.088075, -79.497440 · 9.1 m

~~~sh
python3 field.py feature w623177446
~~~

## Bodegas Grupo Tova ¦ Las Cumbres · w1154633725 · NORTH01

[w1154633725](https://www.openstreetmap.org/way/1154633725) · 9.087842, -79.528332 · **hold**

**Observación**

OSM v1 gives an irregular building outline and name. The plan shows a diagonal road edge, with w1214813989 tagged service nearby. No matched view.

**Contraste**

OSM v1 supplies building=yes and a name. The service tag on w1214813989 establishes a nearby road, with no matched frame tying it to a loading face.

**Decisión de modelado**

Preserve the full v1 footprint beyond the cropped panel. Hold roof steps, height, loading bays, pavement connections and ground contact pending views of two adjoining sides.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w1154633725
~~~

## Yappy Park · w1287516768 · NORTH01

[w1287516768](https://www.openstreetmap.org/way/1287516768) · 9.095531, -79.475167 · **hold**

**Observación**

OSM v2 maps Yappy Park as a sports centre for soccer and padel. One-way service road w1307582957 is nearby. The estimated display grades of 48.4–75.6 m span a 150 m sample around the center. They do not locate a court surface or slope break.

**Contraste**

The sports_centre and soccer and padel tags describe use. Without matched views, a gate, planted edge and distinct slope break are assumptions in the proposed check.

**Decisión de modelado**

Keep the sports boundary and service road separate. Trace any entrance from the road before linking it. Hold courts, planting, gates and grading until the perimeter and terrain contacts are visible.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w1287516768
~~~

## Tech Mobile - Villa Zaita Mall · n10131482227 · NORTH01

[n10131482227](https://www.openstreetmap.org/node/10131482227) · 9.074669, -79.523373 · **limited**

**Observación**

OSM v1 identifies Tech Mobile - Villa Zaita Mall as a shop point with wheelchair=yes near service way w771963722. January 2024 frames 11–13 show retail frontage, screening and disturbed ground. Frame 12 shows a broad driveway with a planted curb. The shop entrance and accessible route remain unverified.

**Contraste**

Frames 11–13 look toward the retail complex from over 100 m away. Screening obscures the approach and the shop name cannot be verified at a specific door.

**Decisión de modelado**

Retain the point and its tag. Keep the driveway separate from any pedestrian route. Hold mall massing and access links until the building outline, façade setbacks and current curb-to-door route are verified.

- north01:11 · [Mapillary 472601498781337](https://www.mapillary.com/app/?pKey=472601498781337) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.074266, -79.524221 · 103.3 m
- north01:12 · [Mapillary 427319763586854](https://www.mapillary.com/app/?pKey=427319763586854) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.073756, -79.523980 · 121.1 m
- north01:13 · [Mapillary 296257226878622](https://www.mapillary.com/app/?pKey=296257226878622) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.074002, -79.524096 · 108.5 m

~~~sh
python3 field.py feature n10131482227
~~~

## Calle A · w1256134901 · NORTH01

[w1256134901](https://www.openstreetmap.org/way/1256134901) · 9.075311, -79.520594 · **limited**

**Observación**

OSM v1 names the tertiary bridge itself Calle A and tags it bridge=yes, layer=1 over Quebrada Santa Rita w598671572. January 2024 frames 8 and 10 show asphalt, vegetation and a gated frontage. Frame 9 shows partial white markings. Deck ends and the channel beneath remain unresolved.

**Contraste**

A vehicle blocks much of the roadside in frame 9. The visible paint cannot be assigned securely to the deck edge or a walking route.

**Decisión de modelado**

Check alignment with w554031092 and preserve the stream below the road without a shared junction. Hold deck elevation, bank slopes, clearance and sidewalk continuity pending side views of both banks and curb returns.

- north01:8 · [Mapillary 845643720950104](https://www.mapillary.com/app/?pKey=845643720950104) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.075395, -79.520654 · 11.4 m
- north01:9 · [Mapillary 289337857169348](https://www.mapillary.com/app/?pKey=289337857169348) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.075230, -79.520460 · 17.2 m
- north01:10 · [Mapillary 263157710147196](https://www.mapillary.com/app/?pKey=263157710147196) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.075319, -79.520507 · 9.6 m

~~~sh
python3 field.py feature w1256134901
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
