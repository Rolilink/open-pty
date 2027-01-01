[San Francisco](README.md) · [#141](https://github.com/Rolilink/open-pty/issues/141)

# San Francisco · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Parque Recreativo y Cultural Omar · w204080447 · CENTRO01

[w204080447](https://www.openstreetmap.org/way/204080447) · 9.001194, -79.506310 · **hold**

**Observación**

OSM v15 maps Parque Recreativo y Cultural Omar. Footway w48298501 v14 is tagged lit, asphalt and open to bicycles. The district inventory records natural=wood on w495835290 v1. The center crop has no matched street frame to verify gates, woodland edges or individual trees.

**Contraste**

OSM w48298501 passes within 0.9 m of the selected center. That distance says nothing about a gate or a junction with residential w1264219503.

**Decisión de modelado**

Trace the park boundary and mapped path, checking actual shared nodes before connecting to streets. Verify the wood polygon against the boundary. Hold gate access, path width, slope, planting and amenities. The 24.4–32.3 m display samples cannot establish a path profile.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w204080447
~~~

## Multiplaza · w146818755 · CENTRO01

[w146818755](https://www.openstreetmap.org/way/146818755) · 8.985494, -79.510768 · **hold**

**Observación**

OSM v14 maps Multiplaza with four tagged levels. January 2024 frames 21 and 23 show low volumes beyond fencing and paved space. Frame 22 shows a tall roadside wall obscuring much of the site. These views leave the boundary with mall candidate w1377224638 and the entrance locations unresolved.

**Contraste**

Frame 22 shows a wall beside the road from the west, while frames 21 and 23 look from the east and northeast. The wall's function and attachment to the mall remain unclear.

**Decisión de modelado**

Retain footprint and levels. Check n12181057246 and n6183631599 as candidate crossings and trace one-way service road w660466574 independently. Hold wall ownership, grade, façade returns and door links until continuous curb-to-door views establish them.

- centro01:21 · [Mapillary 1473705890230006](https://www.mapillary.com/app/?pKey=1473705890230006) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.985278, -79.509329 · 160.0 m
- centro01:22 · [Mapillary 308475992230732](https://www.mapillary.com/app/?pKey=308475992230732) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.984891, -79.512338 · 185.1 m
- centro01:23 · [Mapillary 1451133735751689](https://www.mapillary.com/app/?pKey=1451133735751689) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.986369, -79.509394 · 179.5 m

~~~sh
python3 field.py feature w146818755
~~~

## Corredor Sur · w26488139 · CENTRO01

[w26488139](https://www.openstreetmap.org/way/26488139) · 8.978614, -79.516468 · **limited**

**Observación**

OSM v18 maps Corredor Sur as a one-way toll motorway bridge at layer 1. Avenida Balboa Viaducto w82306571 v11 is a separate layer-1 primary bridge. January 2024 frames 24–25 show beam undersides, piers and a lower drive. Frame 26 shows barriers and open spans from the side. Individual supports remain unassigned.

**Contraste**

Frames 24–26 show more than one deck near w82306571. The highway=steps tag on w1294484780 alone cannot place those steps beneath either span.

**Decisión de modelado**

Trace the approaches to each bridge and check ramp w82306605 independently. Check service road w1257548743 for open passage and trace both stair endpoints separately. Hold pier spacing, stair level and clearance pending a matched section. The 9.5 m center estimate gives no deck height.

- centro01:24 · [Mapillary 756035759814157](https://www.mapillary.com/app/?pKey=756035759814157) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.978485, -79.516439 · 14.5 m
- centro01:25 · [Mapillary 835255208661176](https://www.mapillary.com/app/?pKey=835255208661176) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.978774, -79.516582 · 21.7 m
- centro01:26 · [Mapillary 331444513314951](https://www.mapillary.com/app/?pKey=331444513314951) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.978483, -79.516674 · 26.9 m

~~~sh
python3 field.py feature w26488139
~~~

## JW Marriott Panama · w886544488 · CENTRO01

[w886544488](https://www.openstreetmap.org/way/886544488) · 8.975508, -79.506983 · **limited**

**Observación**

OSM v6 tags JW Marriott Panama at 70 levels and 284 m. January 2024 frames 27 and 29 from the south show a partial curved upper profile behind other façades. Western frame 28 shows curved horizontal bands and overlapping towers. The projecting canopy and recessed entrance in frame 29 remain unattributed.

**Contraste**

Frame 29 places a columned entrance at the near right edge, well in front of the curved skyline. Neither southern view connects that entrance to the target footprint.

**Decisión de modelado**

Check only the visible silhouette against south and west views. Match service way w809023537 and intervening building corners before attributing balcony returns or canopy depth. Hold crown, water side, threshold and foundation grade. The 0.1 m display estimate cannot establish ground or tide level.

- centro01:27 · [Mapillary 1120840175690919](https://www.mapillary.com/app/?pKey=1120840175690919) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.974272, -79.507140 · 137.8 m
- centro01:28 · [Mapillary 1748339695639351](https://www.mapillary.com/app/?pKey=1748339695639351) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.975642, -79.508018 · 114.8 m
- centro01:29 · [Mapillary 386084784391249](https://www.mapillary.com/app/?pKey=386084784391249) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.974336, -79.506838 · 130.6 m

~~~sh
python3 field.py feature w886544488
~~~

## Calle Carrasquilla · w179834072 · CURB01

[w179834072](https://www.openstreetmap.org/way/179834072) · 8.998868, -79.516223 · **limited**

**Observación**

CURB01 frame 66 shows a paved apron with a curved curb and a sloped entry. CURB01 frame 67 shows the apron in context with a narrower verge, posts and driveway breaks across the road. The apron may include adjoining service frontage. Dark pavement and shallow pooled water give no drainage alignment.

**Contraste**

CURB01 frame 66 from January 7, 2024 is across the street from the recessed ground frontage and perforated screen. CURB01 frame 67 from January 6 looks along the northeast street axis and shows the same screen and overhang on its right, placing the across-road shot at the same frontage cluster. OSM tags the target as residential asphalt and maps a service way w1287133525 very close to the station.

**Decisión de modelado**

Keep the residential asphalt and separate service geometry. Limit apron interruptions, grass verge and utility cues to the matched edges. Walk both sides past the service mouth to locate the curb breaks, any steps and drain inlets.

- curb01:66 · [Mapillary 290273923706078](https://www.mapillary.com/app/?pKey=290273923706078) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.998971, -79.516152 · 13.8 m
- curb01:67 · [Mapillary 954050923171300](https://www.mapillary.com/app/?pKey=954050923171300) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.998737, -79.516359 · 20.8 m

~~~sh
python3 field.py feature w179834072
~~~

## Avenida Balboa · w26486938 · CURB01

[w26486938](https://www.openstreetmap.org/way/26486938) · 8.975535, -79.517037 · **limited**

**Observación**

CURB01 frame 68 shows a deck edge with a solid barrier. CURB01 frame 69 shows an open under-deck roadway, a raised roadside nose and a sloped paved pedestrian edge. The upper barrier treatment applies only to the elevated corridor. The lower view gives no confirmed stop access or measured clearance.

**Contraste**

CURB01 frame 68 from January 6, 2024 starts southwest of the station and looks along an elevated, barrier-lined curve. CURB01 frame 69 from January 8 approaches from the northeast side of the station and sees traffic below a deck plus a lower crossing ahead. The plan and OSM tags distinguish the target primary, layer 2 motorway w74465912 and layer 1 footway bridge w661149410. Proximity leaves the exact camera lanes and lower crossing identity to verify.

**Decisión de modelado**

Preserve distinct road and footbridge levels and keep the passage below open. Hold island placement, ramp connections and stop shade until a same-side profile ties the ground road to the deck and a pedestrian view traces the lower curb and stair landings.

- curb01:68 · [Mapillary 1106913243720936](https://www.mapillary.com/app/?pKey=1106913243720936) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.975427, -79.517101 · 13.9 m
- curb01:69 · [Mapillary 1298831444124375](https://www.mapillary.com/app/?pKey=1298831444124375) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.975600, -79.516898 · 16.9 m

~~~sh
python3 field.py feature w26486938
~~~

## Avenida Brasil · w265035158 · CURB01

[w265035158](https://www.openstreetmap.org/way/265035158) · 8.984796, -79.513414 · **limited**

**Observación**

CURB01 frame 70 shows a raised median with sparse greenery and a bridge approach at the far side. CURB01 frame 71 shows more of the span underside and a hard median edge. Together they support a separated crossing over the divided approach. Riverbanks, crossing nodes and complete stair routes are outside the clear view.

**Contraste**

Both frames are from January 6, 2024. CURB01 frame 70 is south of the station with an oblique view of a roofed truss and its approach tower. CURB01 frame 71 is northwest of the station and shows the same truss type from near its underside, consistent with looking back toward the crossing. OSM separates the one-way secondary ways, layer 1 footway bridge w1294574500, steps and the nearby Río Matasnillo. The photos identify the pedestrian span in the corridor without picking a precise camera carriageway.

**Decisión de modelado**

Keep the median and tagged footbridge crossing local to this station. Keep road, footbridge and river geometry distinct. Check the two stair landings and median ends from sidewalk height and trace the river crossing separately before placing drainage or grade changes.

- curb01:70 · [Mapillary 2209962119338552](https://www.mapillary.com/app/?pKey=2209962119338552) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.984673, -79.513469 · 14.8 m
- curb01:71 · [Mapillary 1125652418620081](https://www.mapillary.com/app/?pKey=1125652418620081) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.984872, -79.513515 · 13.9 m

~~~sh
python3 field.py feature w265035158
~~~

## Parque Recreativo y Cultural Omar · w204080447 · EDGE01

[w204080447](https://www.openstreetmap.org/way/204080447) · 9.001693, -79.502009 · **hold**

**Observación**

OSM v15 places Parque Omar west of the bend. On 2024-01-06, EDGE01 28 shows red railings on a pale wall at left and EDGE01 29 shows them at right. Vegetation screens the interior. EDGE01 30 shows a split surface road and a roofed gate at right. No view confirms a public opening or raised deck.

**Contraste**

CENTRO01 had no matched interior view. EDGE01 28 and EDGE01 29 place a similar fence on opposite sides of the image along the bend. The white gated frontage in EDGE01 30 could serve a neighboring property.

**Decisión de modelado**

Retain the park outline and mapped paths. Spur w1032391671 meets w179831081 and the lit asphalt circuit w48298501 in plan. Verify access with a continuous street-to-circuit view before adding a gate or public route. Hold slopes and woodland detail.

- edge01:28 · [Mapillary 1470466553505443](https://www.mapillary.com/app/?pKey=1470466553505443) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.001534, -79.501851 · 24.7 m
- edge01:29 · [Mapillary 1468514143763061](https://www.mapillary.com/app/?pKey=1468514143763061) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.001844, -79.501965 · 17.4 m
- edge01:30 · [Mapillary 1860669667686077](https://www.mapillary.com/app/?pKey=1860669667686077) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.001692, -79.501649 · 39.6 m

~~~sh
python3 field.py feature w204080447
~~~

## Calle Ovigildo Herrera Marcucci · w618973203 · LOCAL01

[w618973203](https://www.openstreetmap.org/way/618973203) · 8.991425, -79.506411 · **limited**

**Observación**

LOCAL01 100 and 101 show raised frontage paving, a yellow curb at the blue-frontage access and parked vehicles along the asphalt edge.

**Contraste**

The southward LOCAL01 100 and northward 101 exchange the blue frontage and low brick frontage across the view, matching the mapped street axis. The one-way designation comes from OSM.

**Decisión de modelado**

Model the visible curb return and driveway apron by the blue frontage. Stop before the parked vehicles hide the far curb. Verify pedestrian clear width and the next driveway transition.

- local01:100 · [Mapillary 1367277727269361](https://www.mapillary.com/app/?pKey=1367277727269361) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.991617, -79.506450 · 21.7 m
- local01:101 · [Mapillary 3725384934350333](https://www.mapillary.com/app/?pKey=3725384934350333) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.991136, -79.506351 · 32.6 m

~~~sh
python3 field.py feature w618973203
~~~

## Calle 79 Este · w619186383 · LOCAL01

[w619186383](https://www.openstreetmap.org/way/619186383) · 8.995959, -79.497325 · **limited**

**Observación**

LOCAL01 102 and 103 show asphalt with a pale edge line and a grass strip beside a visible walk. LOCAL01 103 shows a short yellow center mark and a dip before the junction.

**Contraste**

LOCAL01 102 looks along a shaded, nearly straight reach. The opposing estimated heading in 103 shows a rising stop-controlled junction, consistent with the north-side street in the diagram, though the junction identity is provisional.

**Decisión de modelado**

Model the visible grass strip and walk beside the asphalt. Stop at the junction approach. Verify the matched corner, curb ramps and vertical profile before joining paths or setting a drainage grade.

- local01:102 · [Mapillary 1326836392761128](https://www.mapillary.com/app/?pKey=1326836392761128) · [Factoz](https://www.mapillary.com/app/user/Factoz) · 2026-06-27 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.996149, -79.497305 · 21.2 m
- local01:103 · [Mapillary 1689695498951589](https://www.mapillary.com/app/?pKey=1689695498951589) · [Factoz](https://www.mapillary.com/app/user/Factoz) · 2026-06-27 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.995748, -79.497327 · 23.3 m

~~~sh
python3 field.py feature w619186383
~~~

## Boulevard Pacífica · w26486932 · LOCAL01

[w26486932](https://www.openstreetmap.org/way/26486932) · 8.977820, -79.509407 · **limited**

**Observación**

LOCAL01 104 shows a yellow-curbed island nose with a palm. LOCAL01 105 shows light concrete pavement beside the grass separator and a fenced outer frontage.

**Contraste**

LOCAL01 104 looks southeast with the planted separator on the right. LOCAL01 105 looks northwest with it on the left, consistent with the mapped branch. The separator is distinct from the outer frontage, and the two views cannot establish the full extent of the tagged sidewalk.

**Decisión de modelado**

Model the concrete branch with the island taper and keep the frontage edge separate. Stop the island at the visible split. Verify the sidewalk side relative to the OSM way direction and the pedestrian connection around the nose.

- local01:104 · [Mapillary 1166198011181532](https://www.mapillary.com/app/?pKey=1166198011181532) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.978026, -79.509463 · 23.7 m
- local01:105 · [Mapillary 1082455379754178](https://www.mapillary.com/app/?pKey=1082455379754178) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.977657, -79.509282 · 22.6 m

~~~sh
python3 field.py feature w26486932
~~~

## Calle Carrasquilla · w223225987 · LOCAL01

[w223225987](https://www.openstreetmap.org/way/223225987) · 9.000921, -79.514607 · **limited**

**Observación**

LOCAL01 106 shows a broad concrete apron beside the wall. LOCAL01 107 shows a narrower paved strip beside grass, driveway cuts and overhead utility bundles.

**Contraste**

The industrial wall switches from left in northeast-looking LOCAL01 106 to right in southwest-looking 107, matching the mapped block. The sidewalk-both tag has visible support from paved strips, with parking and driveways interrupting the apparent walking line.

**Decisión de modelado**

Use distinct edge treatments for the wall-side apron and narrow walks. Preserve visible driveway interruptions. Stop at the next junction and verify passable connections and curb ramps on both sides.

- local01:106 · [Mapillary 415011911349203](https://www.mapillary.com/app/?pKey=415011911349203) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.000770, -79.514759 · 23.7 m
- local01:107 · [Mapillary 7708211402571505](https://www.mapillary.com/app/?pKey=7708211402571505) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.001140, -79.514493 · 27.2 m

~~~sh
python3 field.py feature w223225987
~~~

## Avenida Central España · w561370254 · LOCAL01

[w561370254](https://www.openstreetmap.org/way/561370254) · 9.005221, -79.510986 · **limited**

**Observación**

LOCAL01 108 shows a shaded paved walk. LOCAL01 109 shows a low orange retaining edge separating the road-side walk from a raised parking forecourt.

**Contraste**

Southwest-looking LOCAL01 108 and northeast-looking 109 exchange the shaded frontage and orange-edged forecourt across the mapped avenue. LOCAL01 108 shows the double yellow divider and dashed lane markings consistent with the tagged two-way arterial.

**Decisión de modelado**

Keep the mapped asphalt cross section and add the visible forecourt retaining edge only along its frontage. Check the parking access breaks and next crossing before extending the edge or walk.

- local01:108 · [Mapillary 263243960131846](https://www.mapillary.com/app/?pKey=263243960131846) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.005349, -79.510817 · 23.4 m
- local01:109 · [Mapillary 1067495011126934](https://www.mapillary.com/app/?pKey=1067495011126934) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.005150, -79.511127 · 17.4 m

~~~sh
python3 field.py feature w561370254
~~~

## Avenida Israel · w372145818 · LOCAL01

[w372145818](https://www.openstreetmap.org/way/372145818) · 8.980590, -79.515844 · **hold**

**Observación**

LOCAL01 110 shows yellow separation lines and a dashed lane line. LOCAL01 111 shows a concrete barrier in side view. Their relation at the pinned way is unresolved.

**Contraste**

LOCAL01 110 looks along a multilane approach toward overhead structures. LOCAL01 111 looks across the carriageway despite the estimated southwest ray. Its barrier and background cannot locate the station or distinguish the mapped primary way from nearby ramps.

**Decisión de modelado**

Keep the pinned way and defer new barriers, crossing geometry and deck grades. Obtain an aligned reverse view and a side view that locate the approach, ramp and overhead structure relative to each other.

- local01:110 · [Mapillary 27248133408186918](https://www.mapillary.com/app/?pKey=27248133408186918) · [Factoz](https://www.mapillary.com/app/user/Factoz) · 2026-06-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.980370, -79.515930 · 26.1 m
- local01:111 · [Mapillary 898934036319468](https://www.mapillary.com/app/?pKey=898934036319468) · [LucaldoAM](https://www.mapillary.com/app/user/LucaldoAM) · 2025-11-03 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.980720, -79.515747 · 17.8 m

~~~sh
python3 field.py feature w372145818
~~~

## Avenida Santa Elena · w179831098 · LOCAL01

[w179831098](https://www.openstreetmap.org/way/179831098) · 8.998575, -79.502602 · **limited**

**Observación**

LOCAL01 112 shows a narrow paved strip and inset grass at a white wall, plus a shallow longitudinal edge channel. LOCAL01 113 gives limited support for the wall-side verge.

**Contraste**

LOCAL01 112 follows the northeast axis between residential walls. LOCAL01 113 broadly follows the reverse axis, with glare obscuring the right edge. The center mark and verge are visible, while the concrete specification comes from OSM.

**Decisión de modelado**

Model the visible northeast-view channel and wall-side grass strip through the clear frontage. Stop where glare hides the edges. Verify channel outlets and driveway crossings before assigning drainage continuity or grades.

- local01:112 · [Mapillary 463459956338878](https://www.mapillary.com/app/?pKey=463459956338878) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.998480, -79.502732 · 17.8 m
- local01:113 · [Mapillary 2694493250707884](https://www.mapillary.com/app/?pKey=2694493250707884) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.998817, -79.502454 · 31.3 m

~~~sh
python3 field.py feature w179831098
~~~

## Calle República de la India · w619186357 · LOCAL01

[w619186357](https://www.openstreetmap.org/way/619186357) · 8.999971, -79.503077 · **limited**

**Observación**

LOCAL01 114 shows a grass verge beside the shaded paved edge. LOCAL01 115 shows a reddish frontage walk across from the green side. No marked cycle facility is visible in this reach.

**Contraste**

The shaded green edge lies left in eastbound-looking LOCAL01 114 and right in the reverse 115, consistent with the mapped green area northwest of the asphalt axis. The mapped interior paths have no visible street tie-in here.

**Decisión de modelado**

Model the visible shaded verge and the opposite frontage walk as distinct edges. Stop at obscured entrances. Verify the nearest public path connection and curb transition before linking either edge to the park paths.

- local01:114 · [Mapillary 1703900836803467](https://www.mapillary.com/app/?pKey=1703900836803467) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.999890, -79.503268 · 22.9 m
- local01:115 · [Mapillary 1669421463811838](https://www.mapillary.com/app/?pKey=1669421463811838) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.000110, -79.502928 · 22.5 m

~~~sh
python3 field.py feature w619186357
~~~

##  · w179816297 · LOCAL01

[w179816297](https://www.openstreetmap.org/way/179816297) · 8.976448, -79.507825 · **limited**

**Observación**

LOCAL01 94 shows a low yellow curb around grass and palms. LOCAL01 95 shows a separate curb along the planted frontage.

**Contraste**

LOCAL01 94 looks into the mapped loop past a planted island. The reciprocal approach in 95 shows a curving curb and tower frontage, with glare obscuring part of the far edge. OSM supplies the one-way loop.

**Decisión de modelado**

Retain the mapped loop and model the visible island curb and frontage return. Stop at the approach mouths. Verify each pedestrian crossing and curb break before extending the sidewalk.

- local01:94 · [Mapillary 1145232529933499](https://www.mapillary.com/app/?pKey=1145232529933499) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.976273, -79.507934 · 22.8 m
- local01:95 · [Mapillary 1559249598257152](https://www.mapillary.com/app/?pKey=1559249598257152) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.976633, -79.507927 · 23.3 m

~~~sh
python3 field.py feature w179816297
~~~

## Avenida República de China · w179816280 · LOCAL01

[w179816280](https://www.openstreetmap.org/way/179816280) · 8.974878, -79.514411 · **limited**

**Observación**

LOCAL01 96 shows a driveway apron at the garage frontage. LOCAL01 97 shows short sloped entrances against the gated side and overhead utility lines.

**Contraste**

The estimated northeast and southwest views follow the mapped residential reach. LOCAL01 96 shows a 2026 garage frontage behind parked cars and a dashboard. LOCAL01 97 shows 2015 gates and overhead wires. The edges are too obscured and the dates too far apart to establish a continuous sidewalk.

**Decisión de modelado**

Retain the tagged asphalt axis and represent visible driveway openings as short frontage transitions. Stop at the occluded edges. Verify current curb continuity and gate locations in a matching opposite view.

- local01:96 · [Mapillary 1931466727516245](https://www.mapillary.com/app/?pKey=1931466727516245) · [Factoz](https://www.mapillary.com/app/user/Factoz) · 2026-06-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.974736, -79.514587 · 24.9 m
- local01:97 · [Mapillary 800763770874837](https://www.mapillary.com/app/?pKey=800763770874837) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-15 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.975011, -79.514261 · 22.1 m

~~~sh
python3 field.py feature w179816280
~~~

## Avenida Nicanor de Obarrio · w382351216 · LOCAL01

[w382351216](https://www.openstreetmap.org/way/382351216) · 8.992343, -79.507978 · **limited**

**Observación**

LOCAL01 98 shows broad transverse crossing bars. LOCAL01 99 shows a curbside walk at the foot of a grassy bank and vehicle accesses on the developed side.

**Contraste**

LOCAL01 98 looks east along the axis toward a marked crossing near a crest. LOCAL01 99 looks west with the grassy bank on the left, consistent with the mapped green parcel south of the road. The different dates and sightlines leave the exact crossing placement uncertain.

**Decisión de modelado**

Retain the tagged one-way asphalt cross section. Model the visible bank-side walk locally and place crossing bars only after matching the junction corners. Verify ramp positions, crest grade and lane-marking continuity.

- local01:98 · [Mapillary 970618389092676](https://www.mapillary.com/app/?pKey=970618389092676) · [Factoz](https://www.mapillary.com/app/user/Factoz) · 2026-06-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.992315, -79.508139 · 18.0 m
- local01:99 · [Mapillary 371702885920119](https://www.mapillary.com/app/?pKey=371702885920119) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.992373, -79.507807 · 19.1 m

~~~sh
python3 field.py feature w382351216
~~~

## Revisión adicional

[w1488463345](https://www.openstreetmap.org/way/1488463345) · The closed OSM coastlines of Isla Oeste (w301023234) and Isla Este (w554936615) enclose land covered by the San Francisco outline r11381034 v16. The marina polygon has boundary contact but no area inside that outline. Its center channel, the neighborhood label point and the private service bridge are in the separate reefs work area. Build island edges independently of the marina. Do not trace the harbor as land or turn the bridge into public access. This is a work allocation, not a claim about census boundaries.



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
