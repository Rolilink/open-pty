[Pedregal](README.md) · [#154](https://github.com/Rolilink/open-pty/issues/154)

# Pedregal · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Calle 140 Oeste · w562122574 · CURB01

[w562122574](https://www.openstreetmap.org/way/562122574) · 9.060084, -79.429806 · **limited**

**Observación**

At this station approach, CURB01 frames 144 and 145 support a localized fence-side raised sidewalk. Their different dates and angles leave sidewalk continuity, gate openings, ramp connections and shelter shade unresolved.

**Contraste**

CURB01 frame 144 (2026-06-30) is an oblique view toward the station-side fence and raised frontage near the southward rail approach. CURB01 frame 145 (2023-01-25) faces roughly north with a raised paved walk beside a similar metal fence on the right. The fence and rail-side setting fit the reciprocal positions, with the newer oblique view potentially including an adjoining entrance or service frontage. OSM v4 gives a residential asphalt way and separately maps the service road, raised footway and steps. The OSM examples tag a station entrance for wheelchair access without defining this curb route.

**Decisión de modelado**

Keep the tagged carriageway, service spur, footbridge and steps separate. Limit the curb and fence-side walk to the matched frontage. Walk both sides from the corner to the station entrance and record driveway gaps, curb cuts, steps and cover at the stop.

- curb01:144 · [Mapillary 1597400258564538](https://www.mapillary.com/app/?pKey=1597400258564538) · [edward](https://www.mapillary.com/app/user/edward) · 2026-06-30 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.060265, -79.429892 · 22.1 m
- curb01:145 · [Mapillary 216537420849467](https://www.mapillary.com/app/?pKey=216537420849467) · [JacobMendoza](https://www.mapillary.com/app/user/JacobMendoza) · 2023-01-25 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.059951, -79.429819 · 14.9 m

~~~sh
python3 field.py feature w562122574
~~~

## Avenida José María Torrijos · w1489524942 · CURB01

[w1489524942](https://www.openstreetmap.org/way/1489524942) · 9.058655, -79.432552 · **limited**

**Observación**

CURB01 frame 146 confirms road-below-rail separation in view. CURB01 frame 147 adds local frontage and curb detail. The cover is visible, but its match to the tagged bus stop and the current crossing markings remain open.

**Contraste**

CURB01 frame 146 (2024-01-05) looks south toward the overhead rail crossing, with a yellow commercial corner on the left and a double yellow line in the roadway. CURB01 frame 147 (2026-06-30) looks north with the same corner on the right, showing a curb interruption and a small covered roadside structure. The corner reversal and the rail leaving the reverse view fit the plan. OSM v1 tags a two-lane one-way segment near other road lines and a distinct layer-2 rail bridge. The visible center marking and traffic cannot assign all the pavement to this way. The examples include a nearby uncontrolled crossing and separate steps.

**Decisión de modelado**

Preserve the tagged road, link and rail topology. Keep curb detail local to the matched corner. Take an across-road view under the rail to assign lane edges and confirm clearances separately. Walk the tagged crossing and bus platform to check curb cuts, steps and the shelter match.

- curb01:146 · [Mapillary 1088929662307494](https://www.mapillary.com/app/?pKey=1088929662307494) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.058799, -79.432549 · 16.0 m
- curb01:147 · [Mapillary 1755973658923150](https://www.mapillary.com/app/?pKey=1755973658923150) · [edward](https://www.mapillary.com/app/user/edward) · 2026-06-30 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.058540, -79.432562 · 12.7 m

~~~sh
python3 field.py feature w1489524942
~~~

## Carretera Los Pinos · w677681541 · CURB01

[w677681541](https://www.openstreetmap.org/way/677681541) · 9.114541, -79.442850 · **limited**

**Observación**

CURB01 frames 148 and 149 support a paved bend with exposed earth at the uphill edge and a vegetated downhill shoulder. Continuous sidewalk, engineered retaining walls and connected drainage are unverified.

**Contraste**

Both frames are from 2024-01-05. CURB01 frame 148 looks south with exposed uphill soil and a shallow edge strip on the left and a greener open shoulder on the right. CURB01 frame 149 looks north with the shaded bank on the right and the open vegetated side on the left. This reversal and the overhead wires fit the mapped bend. OSM v3 gives a residential alignment with no surface or sidewalk detail in the local tags. The local display samples show relief, and the frames show the cut at the road edge.

**Decisión de modelado**

Use the asymmetric edge only at the photographed bend. Preserve the existing terrain and check both shoulders on foot, including a cross-slope view and the uphill strip's runoff outlet, before specifying a gutter or retaining work.

- curb01:148 · [Mapillary 1663087494489986](https://www.mapillary.com/app/?pKey=1663087494489986) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.114661, -79.442859 · 13.2 m
- curb01:149 · [Mapillary 989917759138786](https://www.mapillary.com/app/?pKey=989917759138786) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.114446, -79.442875 · 10.9 m

~~~sh
python3 field.py feature w677681541
~~~

## Estación de Parador · w343338005 · EAST01

[w343338005](https://www.openstreetmap.org/way/343338005) · 9.060204, -79.429160 · **limited**

**Observación**

January 2026 frame 12 shows a curved station canopy, ribbed elevated deck on round piers and a curbed road below. The polygon is a wheelchair-tagged bus station. Metro w684868244 separately has a round roof and layer 2.

**Contraste**

Frame 12 looks along the viaduct from about 134 m east of the target. The curved canopy fits roof:shape=round on Metro w684868244, while w343338005 carries amenity=bus_station.

**Decisión de modelado**

Keep the bus polygon distinct from the Metro and layer 2 rail bridge w684868237. Preserve roadway space below. Hold bay positions, clearances and the step-free transfer route despite wheelchair=yes.

- east01:12 · [Mapillary 1401953551589706](https://www.mapillary.com/app/?pKey=1401953551589706) · [edward](https://www.mapillary.com/app/user/edward) · 2026-01-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.060320, -79.427947 · 134.0 m

~~~sh
python3 field.py feature w343338005
~~~

## Calle Villalobos · w1258438290 · EAST01

[w1258438290](https://www.openstreetmap.org/way/1258438290) · 9.073648, -79.434315 · **limited**

**Observación**

Opposing January 2024 approaches (13 versus 14–15) show a paved deck, low rails, dense bankside vegetation and a narrow raised edge beside the roadway. The layer 1 bridge crosses Río Naranjal w677705523.

**Contraste**

Frames 13 and 15 show low rails from opposite sides of the mapped Río Naranjal crossing. Frame 14 shows an edge transition but cannot establish a continuous pedestrian route.

**Decisión de modelado**

Retain the layer 1 road span and low rails. Check both approach joins and continuity of w677705523 below. Keep grades provisional and hold sidewalk links, abutments and clearance for side and landing views.

- east01:13 · [Mapillary 334546619044730](https://www.mapillary.com/app/?pKey=334546619044730) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.073590, -79.434227 · 11.6 m
- east01:14 · [Mapillary 408538351888221](https://www.mapillary.com/app/?pKey=408538351888221) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.073728, -79.434328 · 9.0 m
- east01:15 · [Mapillary 767161258853971](https://www.mapillary.com/app/?pKey=767161258853971) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.073862, -79.434422 · 26.4 m

~~~sh
python3 field.py feature w1258438290
~~~

## Parque Industrial Las Olas · w254084147 · EAST01

[w254084147](https://www.openstreetmap.org/way/254084147) · 9.064990, -79.418996 · **hold**

**Observación**

OSM v7 maps industrial land at Las Olas. Frame 17 from January 2024 shows piers and a grass verge. Frame 16 from September 2026 shows low buildings beyond the viaduct. The different angles and dates leave parcel identity and changes unresolved.

**Contraste**

Frames 16 and 17 are both from the southeast, over 130 m from the target centre. The viaduct and trees break the sightline between the frontage and service way w391272542.

**Decisión de modelado**

Preserve the industrial boundary, service road and separate elevated rail alignment. Hold building assignments, gates and loading access until a curbside view connects a verified entrance to the service road.

- east01:16 · [Mapillary 1755896845616341](https://www.mapillary.com/app/?pKey=1755896845616341) · [edward](https://www.mapillary.com/app/user/edward) · 2026-09-23 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.063935, -79.418353 · 136.4 m
- east01:17 · [Mapillary 1065754958018369](https://www.mapillary.com/app/?pKey=1065754958018369) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.064128, -79.418091 · 137.9 m

~~~sh
python3 field.py feature w254084147
~~~

## Pedregal Mall · w1578368566 · EAST01

[w1578368566](https://www.openstreetmap.org/way/1578368566) · 9.068354, -79.421114 · **limited**

**Observación**

OSM v1 maps Pedregal Mall as commercial land use. January 2024 frames 9 and 11 show a low shop frontage beside a driveway with a planted island visible in frame 9. Frame 10 shows a long shallow roof over a slatted roadside structure. Its function and ownership remain uncertain.

**Contraste**

Frames 9–11 are all from south of the target. The sign in frame 9 identifies a business but cannot tie the roadside roof in frame 10 to the mall or bus station.

**Decisión de modelado**

Keep the land-use boundary and mapped service roads. Trace driveway crossings independently of bus station w1578368561. Hold the mall footprint, roof connections and boarding areas for side and entrance views.

- east01:9 · [Mapillary 1672716646804373](https://www.mapillary.com/app/?pKey=1672716646804373) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.067934, -79.421269 · 49.4 m
- east01:10 · [Mapillary 395998633417417](https://www.mapillary.com/app/?pKey=395998633417417) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.067681, -79.420965 · 76.2 m
- east01:11 · [Mapillary 369052152508030](https://www.mapillary.com/app/?pKey=369052152508030) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.067813, -79.421124 · 59.8 m

~~~sh
python3 field.py feature w1578368566
~~~

## Estación de Parador · w343338005 · EDGE01

[w343338005](https://www.openstreetmap.org/way/343338005) · 9.060063, -79.428579 · **limited**

**Observación**

On 2024-01-05, EDGE01 56 shows the Line 2 span on piers, EDGE01 57 shows the curved roof consistent with Metro w684868244 and EDGE01 58 shows open roadway beneath the deck. OSM v5 maps Estación de Parador separately as a bus station. Its wheelchair tag does not trace a step-free route.

**Contraste**

EAST01 12 (2026-01-14) shows the viaduct from the east. EDGE01 57 connects the curved canopy to the elevated Metro structure. Piers and traffic obscure the bus frontage in EDGE01 56.

**Decisión de modelado**

Keep the bus area, Avenida Domingo Díaz surface and layer 2 rail spans w684868237 and w618627370 separate. Seek opposing curb views from bays to entrances and a measured section for clearance.

- edge01:56 · [Mapillary 1923534721412798](https://www.mapillary.com/app/?pKey=1923534721412798) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.059850, -79.428618 · 24.0 m
- edge01:57 · [Mapillary 1399757400639911](https://www.mapillary.com/app/?pKey=1399757400639911) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.059929, -79.428400 · 24.7 m
- edge01:58 · [Mapillary 1162623584919777](https://www.mapillary.com/app/?pKey=1162623584919777) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.059973, -79.428764 · 22.6 m

~~~sh
python3 field.py feature w343338005
~~~

## Calle Principal San Joaquín · w620420619 · LOCAL01

[w620420619](https://www.openstreetmap.org/way/620420619) · 9.077253, -79.420366 · **hold**

**Observación**

LOCAL01 404 shows a grassy strip beside the roadside wall. LOCAL01 405 provides no clear view of how the stair frontage connects to the target pavement.

**Contraste**

LOCAL01 404 shows a forward view beside a wall consistent with the OSM v4 corridor. LOCAL01 405 is side-looking across stairs and a wall, so its ray and the mapped side-street corner cannot be confirmed from the pair.

**Decisión de modelado**

Retain the pinned asphalt axis and hold the wall-side access, steps and corner geometry. Check a current reverse view with the road edge and side-street mouth in the same frame.

- local01:404 · [Mapillary 970366508015298](https://www.mapillary.com/app/?pKey=970366508015298) · [edward](https://www.mapillary.com/app/user/edward) · 2025-02-18 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.077450, -79.420242 · 25.6 m
- local01:405 · [Mapillary 743864389641991](https://www.mapillary.com/app/?pKey=743864389641991) · [edward](https://www.mapillary.com/app/user/edward) · 2018-11-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.077142, -79.420524 · 21.4 m

~~~sh
python3 field.py feature w620420619
~~~

## Calle 144 Oeste · w179989829 · LOCAL01

[w179989829](https://www.openstreetmap.org/way/179989829) · 9.062821, -79.426525 · **limited**

**Observación**

LOCAL01 406–407 show dark paved surfacing with white edge lines, a grass shoulder and local slope beside the road.

**Contraste**

LOCAL01 406 shows the marked edge bending near the side-road approach and 407 shows the opposite axial view with a rise ahead. The OSM v6 residential way has no surface tag.

**Decisión de modelado**

Use the observed dark pavement and white edge lines through the visible approach. Follow the existing terrain and verify the side-road tie and grade break before extending past the rise.

- local01:406 · [Mapillary 1134504754454551](https://www.mapillary.com/app/?pKey=1134504754454551) · [kaart_3](https://www.mapillary.com/app/user/kaart_3) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.062602, -79.426428 · 26.5 m
- local01:407 · [Mapillary 1072200630667523](https://www.mapillary.com/app/?pKey=1072200630667523) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.063039, -79.426660 · 28.3 m

~~~sh
python3 field.py feature w179989829
~~~

##  · w180589853 · LOCAL01

[w180589853](https://www.openstreetmap.org/way/180589853) · 9.087978, -79.432469 · **hold**

**Observación**

LOCAL01 408–409 show unmarked gray pavement and soft vegetated edges as context. Vehicles and foliage obscure the edge transitions.

**Contraste**

LOCAL01 408 and 409 both show a narrow leafy lane, but their views appear to look along the same stretch despite opposing rays. No clear junction or corner fixes either view to the slight OSM v4 bend.

**Decisión de modelado**

Keep the pinned alignment and hold the surface classification, verge profile and drainage geometry. Verify both headings at a recognizable bend before placing roadside details.

- local01:408 · [Mapillary 487784839232025](https://www.mapillary.com/app/?pKey=487784839232025) · [stephanieev](https://www.mapillary.com/app/user/stephanieev) · 2018-10-19 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.088005, -79.432242 · 25.2 m
- local01:409 · [Mapillary 231428615419606](https://www.mapillary.com/app/?pKey=231428615419606) · [stephanieev](https://www.mapillary.com/app/user/stephanieev) · 2018-10-19 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.087955, -79.432653 · 20.3 m

~~~sh
python3 field.py feature w180589853
~~~

## Calle Villalobos · w385173924 · LOCAL01

[w385173924](https://www.openstreetmap.org/way/385173924) · 9.082999, -79.443051 · **limited**

**Observación**

LOCAL01 410–411 show a yellow centerline, white edge lines and a grass shoulder with intermittent tree shade.

**Contraste**

LOCAL01 410 and 411 show the marked road in opposing views consistent with the OSM v9 secondary axis. Shade in 411 obscures parts of the shoulder and the mapped footpath tie remains unclear.

**Decisión de modelado**

Add the centerline, edge lines and visible grass shoulder along the paired reach. Stop before the obscured access and verify the footpath connection and any separate cycle provision from a clear edge view.

- local01:410 · [Mapillary 1377044626315679](https://www.mapillary.com/app/?pKey=1377044626315679) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.082795, -79.442916 · 27.0 m
- local01:411 · [Mapillary 1286235309001181](https://www.mapillary.com/app/?pKey=1286235309001181) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.083155, -79.443080 · 17.5 m

~~~sh
python3 field.py feature w385173924
~~~

## Calle Villalobos · w620375225 · LOCAL01

[w620375225](https://www.openstreetmap.org/way/620375225) · 9.076308, -79.436119 · **limited**

**Observación**

LOCAL01 412 shows a faint yellow center marking, a bare earth shoulder on the right and intermittent hard frontage on the left. LOCAL01 413 shows the tree bank on the left and separate driveway aprons on the right.

**Contraste**

LOCAL01 412 looks northwest and 413 looks back south along the v9 secondary-road bend. The tree bank and built frontage change sides consistently in the two views.

**Decisión de modelado**

Model the worn paved reach with an earth verge under the tree bank and separate driveway cuts on the frontage side. Stop the aprons at the shown accesses and verify whether a raised pedestrian edge connects them beyond the bend.

- local01:412 · [Mapillary 1056589092288827](https://www.mapillary.com/app/?pKey=1056589092288827) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.076142, -79.435987 · 23.5 m
- local01:413 · [Mapillary 1605583933625662](https://www.mapillary.com/app/?pKey=1605583933625662) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.076491, -79.436154 · 20.5 m

~~~sh
python3 field.py feature w620375225
~~~

## Avenida José María Torrijos · w559553160 · LOCAL01

[w559553160](https://www.openstreetmap.org/way/559553160) · 9.066680, -79.431231 · **limited**

**Observación**

LOCAL01 414 shows a curbside path, a utility pole and a side-street opening. LOCAL01 415 shows a hard frontage strip broken by driveway access beside visibly marked pavement.

**Contraste**

LOCAL01 414 looks northeast along the corridor and 415 looks southwest on a more oblique ray beside the mapped parallel alignment. Both show dashed white markings and double yellow to the camera's right. The v13 asphalt tag fits the surface, but the two views leave carriageway assignment under the oneway tag unresolved.

**Decisión de modelado**

Keep the pinned road alignment. Model the visible curb returns and driveway interruptions only after tying each edge to its carriageway. Verify the lane allocation, traffic direction and any curb ramp before carrying details through the junction.

- local01:414 · [Mapillary 1079264756467026](https://www.mapillary.com/app/?pKey=1079264756467026) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.066495, -79.431306 · 22.0 m
- local01:415 · [Mapillary 1029638905500602](https://www.mapillary.com/app/?pKey=1029638905500602) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.066816, -79.431089 · 21.6 m

~~~sh
python3 field.py feature w559553160
~~~

##  · w176381667 · LOCAL01

[w176381667](https://www.openstreetmap.org/way/176381667) · 9.098708, -79.423958 · **hold**

**Observación**

LOCAL01 416 shows a paved corner with overhead wires. LOCAL01 417 shows a bare sloping verge below a fence and overhanging vegetation. Their correspondence at the mapped junction is unresolved.

**Contraste**

LOCAL01 416 looks west-northwest across a corner and is oblique to the mapped northwest axis. LOCAL01 417 looks southeast along a plausible alignment, but the foreground and shade leave the v13 junction correspondence uncertain.

**Decisión de modelado**

Keep the mapped road trace and defer corner geometry and verge placement. Verify the junction from a view that shows the side-street mouth and both road edges together.

- local01:416 · [Mapillary 730583013447560](https://www.mapillary.com/app/?pKey=730583013447560) · [edward](https://www.mapillary.com/app/user/edward) · 2026-05-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.098615, -79.423770 · 23.1 m
- local01:417 · [Mapillary 1980565312581659](https://www.mapillary.com/app/?pKey=1980565312581659) · [edward](https://www.mapillary.com/app/user/edward) · 2026-05-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.098795, -79.424023 · 12.0 m

~~~sh
python3 field.py feature w176381667
~~~

##  · w621607495 · LOCAL01

[w621607495](https://www.openstreetmap.org/way/621607495) · 9.088095, -79.436341 · **limited**

**Observación**

LOCAL01 418 shows pale deck pavement bounded by low rails and end blocks. LOCAL01 419 shows the opposite approach and vegetation close to the rail ends. Both views date to 2018.

**Contraste**

LOCAL01 418 looks east and 419 looks west along the v2 residential way. Both show the same narrow crossing with side rails. The supplied tags identify the road class and leave the crossing structure unspecified.

**Decisión de modelado**

Model a short distinct deck with side rails between the visible rail ends. Verify current rails, the opening below, deck grade and any pedestrian provision before finalizing the approaches.

- local01:418 · [Mapillary 458743565426734](https://www.mapillary.com/app/?pKey=458743565426734) · [stephanieev](https://www.mapillary.com/app/user/stephanieev) · 2018-10-19 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.088099, -79.436569 · 25.0 m
- local01:419 · [Mapillary 2651017228524520](https://www.mapillary.com/app/?pKey=2651017228524520) · [stephanieev](https://www.mapillary.com/app/user/stephanieev) · 2018-10-19 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.088094, -79.436153 · 20.7 m

~~~sh
python3 field.py feature w621607495
~~~

##  · w621600424 · LOCAL01

[w621600424](https://www.openstreetmap.org/way/621600424) · 9.103319, -79.431234 · **limited**

**Observación**

LOCAL01 420 shows a narrow raised strip behind a concrete drainage edge on the right. LOCAL01 421 shows the open channel on the left, with tree shade and a slab along part of that edge.

**Contraste**

LOCAL01 420 looks southeast and 421 looks northwest along the v9 tertiary bend. The yellow centerline and the drainage edge switch sides together in the opposing views.

**Decisión de modelado**

Follow the mapped curve and shape the open roadside drain separately from the raised strip. Stop the strip where shade or the bend hides its edge and verify the next driveway crossing and drainage continuity.

- local01:420 · [Mapillary 1195163191854613](https://www.mapillary.com/app/?pKey=1195163191854613) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.103430, -79.431357 · 18.3 m
- local01:421 · [Mapillary 7380147802102412](https://www.mapillary.com/app/?pKey=7380147802102412) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.103236, -79.431111 · 16.3 m

~~~sh
python3 field.py feature w621600424
~~~

##  · w621596224 · LOCAL01

[w621596224](https://www.openstreetmap.org/way/621596224) · 9.109482, -79.431582 · **limited**

**Observación**

LOCAL01 422 shows a paved branch opening, a concrete strip and a sloped apron. LOCAL01 423 shows a curved curb, a narrow grassy separation and a concrete strip beside it.

**Contraste**

LOCAL01 422 looks northwest toward the v2 residential junction. LOCAL01 423 looks east-northeast across a curved edge, giving an oblique view of the corner. The pair supports local curb detail while the branch assignment remains uncertain.

**Decisión de modelado**

Shape the short curb return and keep the concrete strip behind the verge at the visible corner. Verify which branch the apron serves and whether a pedestrian crossing connects the strip before extending it.

- local01:422 · [Mapillary 452037647495712](https://www.mapillary.com/app/?pKey=452037647495712) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.109351, -79.431511 · 16.5 m
- local01:423 · [Mapillary 1103725560934446](https://www.mapillary.com/app/?pKey=1103725560934446) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.109442, -79.431654 · 9.1 m

~~~sh
python3 field.py feature w621596224
~~~

## Calle Principal La Primavera · w621596207 · LOCAL01

[w621596207](https://www.openstreetmap.org/way/621596207) · 9.110119, -79.452481 · **limited**

**Observación**

LOCAL01 424 shows a mown frontage and a narrow hard edge to the left. LOCAL01 425 shows a shallow roadside dip beside a pole on the left and a planted bank on the right.

**Contraste**

LOCAL01 424 looks northeast and 425 looks southwest along the v8 tertiary alignment. White edge lines and the opposing views of the gentle bend support the road match. Neither view clearly ties the side junction to a marked crossing.

**Decisión de modelado**

Carry the white edge lines through the visible reach and vary the verge between mown frontage and planted bank. Limit the roadside dip to the visible section and verify its connection and the junction edges before extending it.

- local01:424 · [Mapillary 1386436448730957](https://www.mapillary.com/app/?pKey=1386436448730957) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.109963, -79.452636 · 24.3 m
- local01:425 · [Mapillary 1053005365807218](https://www.mapillary.com/app/?pKey=1053005365807218) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.110241, -79.452352 · 19.6 m

~~~sh
python3 field.py feature w621596207
~~~

##  · w179989871 · LOCAL01

[w179989871](https://www.openstreetmap.org/way/179989871) · 9.057954, -79.433610 · **hold**

**Observación**

LOCAL01 426 and 427 show surface pavement between elevated structures and a grass strip with a curb beside the column-supported deck. The orange way's curb and connection are unconfirmed.

**Contraste**

LOCAL01 426 looks west-northwest from the adjacent corridor and 427 looks northeast along it. Both show parallel elevated decks, but the rails and piers identify the corridor more clearly than the orange v7 residential way or its connection.

**Decisión de modelado**

Preserve the existing elevated structures and open clearance below. Defer a new connection or crossing on the orange way until a ground-level view traces it through the junction and ties it to the correct deck and surface road.

- local01:426 · [Mapillary 358344900414953](https://www.mapillary.com/app/?pKey=358344900414953) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.057898, -79.433326 · 31.8 m
- local01:427 · [Mapillary 1379644772664368](https://www.mapillary.com/app/?pKey=1379644772664368) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.057664, -79.433757 · 35.9 m

~~~sh
python3 field.py feature w179989871
~~~

## Calle Rana de Oro · w176380795 · LOCAL01

[w176380795](https://www.openstreetmap.org/way/176380795) · 9.076334, -79.428978 · **limited**

**Observación**

LOCAL01 428 shows the rising shaded bank on the west and a paved frontage edge to the east. LOCAL01 429 shows the west bank on the right and a descending access beside the east frontage.

**Contraste**

LOCAL01 428 looks nearly north and 429 looks south along the v20 tertiary way. The steep grass bank and lower built frontage swap sides in agreement with the north-up diagram.

**Decisión de modelado**

Keep the road grade separate from the uphill grass bank and shape the short downhill access on the opposite side. Stop at the visible frontage and verify drainage and any continuous pedestrian route at the next side street.

- local01:428 · [Mapillary 1093159321976394](https://www.mapillary.com/app/?pKey=1093159321976394) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.076119, -79.429018 · 24.1 m
- local01:429 · [Mapillary 811390811023362](https://www.mapillary.com/app/?pKey=811390811023362) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.076486, -79.428977 · 16.9 m

~~~sh
python3 field.py feature w176380795
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
