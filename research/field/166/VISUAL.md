[Victoriano Lorenzo](README.md) · [#166](https://github.com/Rolilink/open-pty/issues/166)

# Victoriano Lorenzo · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Calle 16 · w623142754 · CURB01

[w623142754](https://www.openstreetmap.org/way/623142754) · 9.025531, -79.500785 · **limited**

**Observación**

CURB01 frames 24 and 25 support a wall-side grass verge, low rail and driveway interruption at the sample, with an open, shaded opposite edge. Pole positions and overhead lines provide local orientation cues. Sidewalk continuity and driveway accessibility are unverified.

**Contraste**

Both are from 2024-01-07. CURB01 frame 24 is oblique with the dark wall and low yellow rail on the left, showing a paved driveway break. CURB01 frame 25 looks more along the road, with a matching wall and rail on the right and tree shade on the opposite side. The reversal is consistent with opposite views of the south frontage along the east-west v12 asphalt secondary. The nearby service way w1351614544 does not identify the visible driveway by itself.

**Decisión de modelado**

Place the verge and breaks only along the matched wall frontage. Check both edges on foot through the next driveway and mapped path. Confirm curb transitions and drainage before joining any pedestrian surfaces.

- curb01:24 · [Mapillary 335808599448670](https://www.mapillary.com/app/?pKey=335808599448670) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.025612, -79.500722 · 11.4 m
- curb01:25 · [Mapillary 2043989649292732](https://www.mapillary.com/app/?pKey=2043989649292732) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.025612, -79.500917 · 17.1 m

~~~sh
python3 field.py feature w623142754
~~~

## Carretera Transístmica · w1328255083 · CURB01

[w1328255083](https://www.openstreetmap.org/way/1328255083) · 9.029461, -79.506708 · **limited**

**Observación**

CURB01 frames 26 and 27 support distinct street and overhead rail levels and a local pedestrian edge at the station approach. Línea 1 w1434622069 and station w581769337 carry layer 2. The images leave exact walking width, curb cuts and stair landings unresolved.

**Contraste**

CURB01 frame 26 (2024-01-07) looks toward the station with the elevated rail on the left and a curbside pedestrian strip on the right. CURB01 frame 27 (2024-01-05) reverses the rail to the right and exposes the shop-side walking edge on the left. The reversal fits the same side of the rail corridor. Street-view perspective and traffic obscure the boundary with the parallel carriageway. The selected v1 way is a two-lane one-way primary and w1328255080 is tagged with three lanes.

**Decisión de modelado**

Keep the tagged carriageways, rail layer and station separate. Limit curb treatment to the matched shop-side reach after checking which way owns it. Obtain a transverse view through a pier and a walking view of the crossing and stair foot to verify clearances and connections.

- curb01:26 · [Mapillary 3626849674297054](https://www.mapillary.com/app/?pKey=3626849674297054) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.029337, -79.506707 · 13.8 m
- curb01:27 · [Mapillary 1413687762604170](https://www.mapillary.com/app/?pKey=1413687762604170) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.029595, -79.506663 · 15.5 m

~~~sh
python3 field.py feature w1328255083
~~~

## Vía Ricardo Joaquín Alfaro · w1379418132 · CURB01

[w1379418132](https://www.openstreetmap.org/way/1379418132) · 9.031314, -79.508443 · **hold**

**Observación**

CURB01 frames 28 and 29 support planted separation somewhere in this cross section. Neither securely assigns that edge to the selected way, shows a continuous sidewalk, or ties shade to the mapped bus stop.

**Contraste**

CURB01 frame 28 (2024-01-07) looks roughly west-northwest along the corridor, with elevated works on the left and trees by a parallel paved frontage on the right. CURB01 frame 29 (2024-01-06) looks obliquely north across pavement and a grassy separator. Its foreground may belong to a parallel carriageway or link. The v1 three-lane one-way primary, w153743213 service road and layer-1 Línea 2 are distinct OSM objects.

**Decisión de modelado**

Retain the tagged primary, service and rail topology and the mapped stop and steps. Hold new median and curb geometry pending a view across all parallel lines at the footbridge landing and an along-road view showing where the service lane branches.

- curb01:28 · [Mapillary 3626284594263051](https://www.mapillary.com/app/?pKey=3626284594263051) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.031245, -79.508334 · 14.2 m
- curb01:29 · [Mapillary 2224169811259685](https://www.mapillary.com/app/?pKey=2224169811259685) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.031146, -79.508546 · 21.8 m

~~~sh
python3 field.py feature w1379418132
~~~

## Avenida Domingo Díaz · w29425444 · LOCAL01

[w29425444](https://www.openstreetmap.org/way/29425444) · 9.028867, -79.495845 · **limited**

**Observación**

LOCAL01 36 and 37 support a curved elevated deck on individual piers alongside the road, with a concrete separator beside traffic.

**Contraste**

The deck is on the right looking east in LOCAL01 36 and on the left looking west in 37, consistent with the purple alignment south of the selected asphalt carriageway. The opposing virtual views and traffic obscure the full cross-section, so the lane count comes from OSM v48.

**Decisión de modelado**

Keep road, separator and elevated deck distinct through the visible curve. Preserve open space between supports and protect existing transit geometry. Check a side view for pier placement and clearance before changing the deck.

- local01:36 · [Mapillary 1525465184845983](https://www.mapillary.com/app/?pKey=1525465184845983) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.028944, -79.496051 · 24.2 m
- local01:37 · [Mapillary 1183613949463881](https://www.mapillary.com/app/?pKey=1183613949463881) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.028923, -79.495677 · 19.5 m

~~~sh
python3 field.py feature w29425444
~~~

##  · w1262648401 · LOCAL01

[w1262648401](https://www.openstreetmap.org/way/1262648401) · 9.030330, -79.500852 · **limited**

**Observación**

LOCAL01 38 supports a low yellow rail-side barrier and a curb return at the visible opening. LOCAL01 39 supports a separate gated frontage edge, with the link between the two views unresolved.

**Contraste**

LOCAL01 38 looks west with the elevated deck on the right, and 39 looks southeast with it on the left. Both fit a local frontage south of the purple rail alignment, but the oblique ray in 39 approaches from another alignment and cannot confirm the short living-street connection by itself.

**Decisión de modelado**

Use the visible barrier and curb return as local details where tied to the mapped reach. Stop at the opening. Check both endpoint approaches before joining paths or placing a crossing under the deck.

- local01:38 · [Mapillary 3243390905957878](https://www.mapillary.com/app/?pKey=3243390905957878) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.030387, -79.500651 · 23.0 m
- local01:39 · [Mapillary 444016178174630](https://www.mapillary.com/app/?pKey=444016178174630) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.030484, -79.501000 · 23.5 m

~~~sh
python3 field.py feature w1262648401
~~~

## Carretera Transístmica · w559463923 · LOCAL01

[w559463923](https://www.openstreetmap.org/way/559463923) · 9.033773, -79.505423 · **limited**

**Observación**

LOCAL01 40 and 41 support a transverse truss above the roadway and a separate longitudinal deck above a curbed pier strip.

**Contraste**

LOCAL01 40 looks north beneath a transverse truss with the longitudinal deck to the left, fitting the purple crossing and adjacent rail in the diagram. LOCAL01 41 looks southeast past a deck pier with a truss ahead. The offsets and different capture dates leave the exact crossing and support match uncertain.

**Decisión de modelado**

Keep the truss, viaduct and tagged roadway as separate layers and preserve open travel space below. Stop at the visible crossing structure. Verify its mapped attachment points, support bases and clearance from a side view before modifying any transit asset.

- local01:40 · [Mapillary 1683183832969456](https://www.mapillary.com/app/?pKey=1683183832969456) · [edward](https://www.mapillary.com/app/user/edward) · 2026-06-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.033532, -79.505455 · 27.0 m
- local01:41 · [Mapillary 1022712145852325](https://www.mapillary.com/app/?pKey=1022712145852325) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.033980, -79.505523 · 25.4 m

~~~sh
python3 field.py feature w559463923
~~~

## Paraiso · w684868253 · SM01

[w684868253](https://www.openstreetmap.org/way/684868253) · 9.029957, -79.498791 · **limited**

**Observación**

OSM v9 places Paraiso station on layer 1 beside layer 2 rail w684868237 and platform w684887077. In January 2024, frame 35 looks under the elevated structure and a transverse link. Frame 36 shows the curved translucent roof, a projecting enclosed volume and columns beside the roadway. Frame 37 gives only a partial view of the roadside slope and wall.

**Contraste**

Frame 37 faces a grassy slope and wall between columns. It cannot establish excavation, wall function or the station’s rear profile.

**Decisión de modelado**

Preserve the station outline and distinguish roof, projecting volume, supports and open road space. Verify the transverse link against the stadium side. Hold landing positions, unseen ends, earthworks and dimensions. Check w1258747171 and w1258747173 at w44821544 separately near Las Colinas before linking them to Paraiso.

- sm01:35 · [Mapillary 2560791497453886](https://www.mapillary.com/app/?pKey=2560791497453886) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.029766, -79.498041 · 85.1 m
- sm01:36 · [Mapillary 1198549134884634](https://www.mapillary.com/app/?pKey=1198549134884634) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.030436, -79.499352 · 81.3 m
- sm01:37 · [Mapillary 1836570430089228](https://www.mapillary.com/app/?pKey=1836570430089228) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.030229, -79.499495 · 83.1 m

~~~sh
python3 field.py feature w684868253
~~~

## Línea 2 · w1053790584 · SM01

[w1053790584](https://www.openstreetmap.org/way/1053790584) · 9.030677, -79.506382 · **hold**

**Observación**

OSM v4 tags w1053790584 as railway=subway, service=yard, bridge=yes and layer=1, with name=Línea 1 y Línea 2 and name:es=Línea 2. The January 2024 views show crossing soffits in 38, round piers in 39 and a deck beside a guarded road in 40. Which structure carries this way remains unresolved.

**Contraste**

Frames 38–39 overlap several decks in shadow. Frame 40 shows an adjacent span but no identifiable yard tie-in. Both the yard way and road bridge w29425185 carry layer=1.

**Decisión de modelado**

Retain the mapped yard alignment independently of layer 2 Línea 1 w1257873220 and the highway. Check S1 ownership and trace both rail tie-ins before assigning piers, clearances or joins. Keep the held station geometry untouched.

- sm01:38 · [Mapillary 3637446816517024](https://www.mapillary.com/app/?pKey=3637446816517024) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.030806, -79.506394 · 14.4 m
- sm01:39 · [Mapillary 3331615350315632](https://www.mapillary.com/app/?pKey=3331615350315632) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.030574, -79.506317 · 13.4 m
- sm01:40 · [Mapillary 8401546379862272](https://www.mapillary.com/app/?pKey=8401546379862272) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.030753, -79.506222 · 19.6 m

~~~sh
python3 field.py feature w1053790584
~~~

## Hospital Integrado San Miguel Arcángel · w1282926119 · SM01

[w1282926119](https://www.openstreetmap.org/way/1282926119) · 9.032179, -79.508656 · **limited**

**Observación**

Frames 41 and 43 show canopied raised access with railings, supports and open bays. Frame 42 shows lawn, screening vegetation and partly hidden buildings. A truss appears in both 2024 and 2025 views.

**Contraste**

Frames 41 and 43 resolve stacked walkway edges, railings and shade roofs. Vegetation in 42 obscures the buildings behind them. The v6 emergency=yes tag applies to the site.

**Decisión de modelado**

Keep the hospital perimeter. Compare the 2024 side views with the 2025 underpass view for the walkway turns, canopy gaps and road opening. Trace w1258747181 and steps w1309922320 separately from service way w153744396. Hold the road identity beneath the span, wing outlines, emergency doors and step-free continuity.

- sm01:41 · [Mapillary 599759432972798](https://www.mapillary.com/app/?pKey=599759432972798) · [macarrizo05](https://www.mapillary.com/app/user/macarrizo05) · 2025-02-19 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.031467, -79.508666 · 78.8 m
- sm01:42 · [Mapillary 435492632608247](https://www.mapillary.com/app/?pKey=435492632608247) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.031556, -79.509503 · 115.8 m
- sm01:43 · [Mapillary 812559783737737](https://www.mapillary.com/app/?pKey=812559783737737) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.031439, -79.508959 · 88.4 m

~~~sh
python3 field.py feature w1282926119
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
