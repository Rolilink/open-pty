[La Exposición o Calidonia](README.md) · [#139](https://github.com/Rolilink/open-pty/issues/139)

# La Exposición o Calidonia · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Club De Yates y Pesca · w466745407 · CENTRO01

[w466745407](https://www.openstreetmap.org/way/466745407) · 8.969923, -79.526873 · **hold**

**Observación**

Club De Yates y Pesca is a mapped marina beside Golfo de Panamá r9486459. The plan shows a water edge and nearby service way w1584169946. Their proximity leaves the dock entrance and public route unresolved.

**Contraste**

OSM v16 tags leisure=marina and seamark:type=harbour. The cropped area has no matched frame to locate structures or access.

**Decisión de modelado**

Retain the marina extent and check coastline w834011716 separately from the service way. Hold clubhouse, docks, spans, path access and water level. The 0.3 m center estimate cannot set a quay height.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w466745407
~~~

## Estación Marañón · w1285239590 · CENTRO01

[w1285239590](https://www.openstreetmap.org/way/1285239590) · 8.961701, -79.539030 · **limited**

**Observación**

Frame 0 shows a shallow projecting canopy over a raised curbside platform. Reverse frame 1 and 2022 frame 2 show canopy edges and louvered walls beside bus lanes. OSM v3 maps a bus station and w553563480 a one-way concrete service road.

**Contraste**

Frames 0–1 show overhangs above bus-side edges from opposite ends. The visible 10 in frame 2 from February 2022 cannot locate Puerta 7 at n13120449185.

**Decisión de modelado**

Check canopy underside, recessed screens and curb relief against the January 2024 views. Keep the station area distinct from one-way w553563480. Hold gate numbering, curb heights and pedestrian links until matched.

- centro01:0 · [Mapillary 1331659298236771](https://www.mapillary.com/app/?pKey=1331659298236771) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.961436, -79.539372 · 47.7 m
- centro01:1 · [Mapillary 487361023733105](https://www.mapillary.com/app/?pKey=487361023733105) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.961936, -79.538626 · 51.5 m
- centro01:2 · [Mapillary 465898488532247](https://www.mapillary.com/app/?pKey=465898488532247) · [serafin123](https://www.mapillary.com/app/user/serafin123) · 2022-02-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.961534, -79.539155 · 23.0 m

~~~sh
python3 field.py feature w1285239590
~~~

## Avenida Balboa Viaducto · w384071175 · CENTRO01

[w384071175](https://www.openstreetmap.org/way/384071175) · 8.960229, -79.538845 · **limited**

**Observación**

January 2024 frames 3–4 show a divided elevated road with concrete barriers beside a slotted building façade. Frame 5 is too blurred to assign a pier. Both w384071175 v14 and w74465919 v25 are two-lane one-way trunk bridges at layer 1. The target has foot=no.

**Contraste**

The bearings in frames 3–4 point toward the selected center and cannot establish travel direction on either of the two nearby oneway=yes bridges.

**Decisión de modelado**

Trace each deck to its own endpoints and check w556870432 separately. Keep Calle 23 Este w146990453 free of false joins and exclude foot routing on the target. Hold pier positions, deck elevations, clearance and any extension of these observations to seaward spans.

- centro01:3 · [Mapillary 1020491952765173](https://www.mapillary.com/app/?pKey=1020491952765173) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.960152, -79.538738 · 14.6 m
- centro01:4 · [Mapillary 1516661165600334](https://www.mapillary.com/app/?pKey=1516661165600334) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.960251, -79.538966 · 13.5 m
- centro01:5 · [Mapillary 7745047315533295](https://www.mapillary.com/app/?pKey=7745047315533295) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.960038, -79.538870 · 21.3 m

~~~sh
python3 field.py feature w384071175
~~~

## Hospital del Niño · w1307997344 · CENTRO01

[w1307997344](https://www.openstreetmap.org/way/1307997344) · 8.970566, -79.531304 · **hold**

**Observación**

OSM v2 records a hospital building under construction with 16 tagged levels, distinct from the construction area w1283072523. January 2024 frames 6 and 8 show planting, a possible crane and low frontage. February 2025 frame 7 shows a fenced, tree-lined sidewalk. None securely identifies the hospital façade or entrance.

**Contraste**

Frames 6–8 are 109–148 m from the center. Trees obscure the target, and the 2025 sidewalk view cannot establish whether the crane in frame 6 served this site.

**Decisión de modelado**

Keep the tagged footprint and levels. Trace Calle 38 w28878128 separately from ramp w74465903 and layer-1 footbridge w696991675. Hold current completion, door, sidewalk connection and threshold grade pending clear frontage and oblique views.

- centro01:6 · [Mapillary 3728496017472043](https://www.mapillary.com/app/?pKey=3728496017472043) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-11 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.970180, -79.530016 · 147.9 m
- centro01:7 · [Mapillary 1712768426120500](https://www.mapillary.com/app/?pKey=1712768426120500) · [macarrizo05](https://www.mapillary.com/app/user/macarrizo05) · 2025-02-19 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.969362, -79.531323 · 133.2 m
- centro01:8 · [Mapillary 932588875251480](https://www.mapillary.com/app/?pKey=932588875251480) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.969666, -79.530910 · 108.6 m

~~~sh
python3 field.py feature w1307997344
~~~

## Calle 26 Este · w265166492 · CURB01

[w265166492](https://www.openstreetmap.org/way/265166492) · 8.965639, -79.541633 · **hold**

**Observación**

CURB01 frame 54 shows parking beside paved frontage and closely spaced masonry and plaster buildings. CURB01 frame 55 shows a sloping corner apron and a utility pole from the side approach. Neither pins a current curb transition to the selected way.

**Contraste**

CURB01 frame 54 from October 2026 approaches the bend from the northwest, consistent with the line toward the station. CURB01 frame 55 from November 2015 approaches from the south near the Calle N junction. Its tower and rising right-hand apron give a different frontage with no clear match in frame 54. The date gap also leaves present continuity unresolved. OSM tags the target as one-way tertiary asphalt and Calle N as a separate one-way residential way.

**Decisión de modelado**

Keep the tagged asphalt alignment and mapped paths separate. Hold curb returns, frontage variation and drainage details. Obtain a current view from each arm of the bend, with the corners and both curb lines in view.

- curb01:54 · [Mapillary 941354525368830](https://www.mapillary.com/app/?pKey=941354525368830) · [edward](https://www.mapillary.com/app/user/edward) · 2026-10-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.965778, -79.541867 · 30.0 m
- curb01:55 · [Mapillary 486844212735546](https://www.mapillary.com/app/?pKey=486844212735546) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.965535, -79.541637 · 11.5 m

~~~sh
python3 field.py feature w265166492
~~~

## Calle 23 Este · w265036286 · CURB01

[w265036286](https://www.openstreetmap.org/way/265036286) · 8.962220, -79.540425 · **hold**

**Observación**

CURB01 frame 56 supports a plausible deck-level barrier. CURB01 frame 57 supports a road below a deck, a raised island edge and a separate crossing structure in the background. Neither fixes ground curb details, signal controls or rail alignment to the target station.

**Contraste**

CURB01 frame 56 from June 2026 is east of the station and shows travel lanes beside a concrete barrier. CURB01 frame 57 from January 2024 is northwest of the station and shows travel lanes beside a pier island beneath a deck. Opposing station bearings fit the corridor but nearby parallel links and decks leave the exact camera ways unresolved. OSM shows the two-lane one-way secondary target, the adjacent layer 1 viaduct w556860656 and the separate link w605025235.

**Decisión de modelado**

Retain the OSM target, tagged bridge layer, link and pedestrian nodes as distinct objects. Keep under-deck space open. Hold new details until a side view ties deck and pier to the ways and a ground-level walk shows crossings, signals and sidewalk edges.

- curb01:56 · [Mapillary 988714437406993](https://www.mapillary.com/app/?pKey=988714437406993) · [Factoz](https://www.mapillary.com/app/user/Factoz) · 2026-06-28 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.962162, -79.540319 · 13.4 m
- curb01:57 · [Mapillary 2383716971817711](https://www.mapillary.com/app/?pKey=2383716971817711) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.962303, -79.540501 · 12.5 m

~~~sh
python3 field.py feature w265036286
~~~

## Avenida Simón Bolívar · w265048834 · CURB01

[w265048834](https://www.openstreetmap.org/way/265048834) · 8.978315, -79.537222 · **limited**

**Observación**

CURB01 frame 58 shows a grass divider along the open reach. CURB01 frame 59 shows a narrow raised divider under or near the deck and a planted slope beyond it. The pair supports local edge variation and vertical separation. The opposite carriageway and exact transition remain plausible alternatives for the photographed edges.

**Contraste**

Both views are from January 7, 2024. CURB01 frame 58 lies nearly on the arterial axis and shows an open divided roadway. CURB01 frame 59 is west of the station and looks obliquely across a roadway beneath a supported deck. The difference fits the nearby cross-axis Martín Sosa bridge w29426333 at layer 1. OSM tags the target as a three-lane one-way primary, with another carriageway, links and a nearby ditch.

**Decisión de modelado**

Keep the carriageways, bridge and tagged ditch separate. Limit divider treatments to verified segments. Take a side view of both arterial approaches and a curb-level view tracing the divider and ditch outlet before placing transitions or runoff details.

- curb01:58 · [Mapillary 994057188436796](https://www.mapillary.com/app/?pKey=994057188436796) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.978438, -79.537205 · 13.7 m
- curb01:59 · [Mapillary 1116284246269110](https://www.mapillary.com/app/?pKey=1116284246269110) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.978260, -79.537331 · 13.5 m

~~~sh
python3 field.py feature w265048834
~~~

## Club De Yates y Pesca · w466745407 · EDGE01

[w466745407](https://www.openstreetmap.org/way/466745407) · 8.970745, -79.529072 · **hold**

**Observación**

OSM v16 outlines the Club de Yates y Pesca marina beside the gulf. On 2024-01-06, EDGE01 25 shows a sign support on a grass island, EDGE01 26 a tree-lined surface road and EDGE01 27 a curbed fork. None identifies a club entrance or confirms a bridge deck.

**Contraste**

CENTRO01 had no matched marina view. Glare obscures the overhead sign in EDGE01 25. Trees in EDGE01 26 and EDGE01 27 block a clear match to docks or a clubhouse.

**Decisión de modelado**

Keep coastline w834011716, paths and service way w1584169946 separate from layer-1 footbridge w300746742. Hold dock access and quay levels pending paired street and waterfront views showing the same boundary.

- edge01:25 · [Mapillary 1155912518941722](https://www.mapillary.com/app/?pKey=1155912518941722) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.970935, -79.529475 · 49.1 m
- edge01:26 · [Mapillary 1583731662359066](https://www.mapillary.com/app/?pKey=1583731662359066) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.971181, -79.529339 · 56.5 m
- edge01:27 · [Mapillary 254435154370092](https://www.mapillary.com/app/?pKey=254435154370092) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.970684, -79.529613 · 59.8 m

~~~sh
python3 field.py feature w466745407
~~~

## Lotería · n5208805273 · EDGE01

[n5208805273](https://www.openstreetmap.org/node/5208805273) · 8.968417, -79.535316 · **hold**

**Observación**

On 2024-01-06, EDGE01 79 and EDGE01 80 show surface traffic and trees partly masking the curbs. EDGE01 81 shows parked vehicles behind fencing beside a driveway. OSM v4 tags Lotería as a wheelchair-accessible subway station. No signed stair or lift is identifiable. The older Line 1 CSV point lies 144.1 m horizontally from the station node and gives no entrance location.

**Contraste**

CENTRO01 0–2 show Marañón bus facilities. EDGE01 80 adds a zebra crossing and EDGE01 81 a fenced vehicle lot. Neither establishes a public approach to Lotería.

**Decisión de modelado**

Keep the station fixed, stop positions separate and Línea 1 tunnels at layer -2 below the street. Add no route through the lot. Verify a signed entrance and step-free connection in continuous views from the Calle 33 curb.

- edge01:79 · [Mapillary 1580685232658580](https://www.mapillary.com/app/?pKey=1580685232658580) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.968188, -79.535415 · 27.6 m
- edge01:80 · [Mapillary 3801382146805947](https://www.mapillary.com/app/?pKey=3801382146805947) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.968552, -79.535207 · 19.2 m
- edge01:81 · [Mapillary 680029940964440](https://www.mapillary.com/app/?pKey=680029940964440) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.968290, -79.535419 · 18.0 m

~~~sh
python3 field.py feature n5208805273
~~~

## Calle Juan Antonio Guisado · w179816316 · LOCAL01

[w179816316](https://www.openstreetmap.org/way/179816316) · 8.974444, -79.537683 · **limited**

**Observación**

Use LOCAL01 72 for the visible asphalt bend and the narrow verge against the fence on the approach right. Exclude the signal and frontage in 73 from this reach.

**Contraste**

LOCAL01 72 looks northwest into a left bend consistent with the orange residential way. The southeast ray for 73 starts near the junction, but the signal and blue wall do not tie that fixed view to the bend. The captures are from different years.

**Decisión de modelado**

Follow the pinned bend with a narrow verge at the visible fence. stop where the fence edge becomes obscured and verify pedestrian continuity and the signal approach from the corner.

- local01:72 · [Mapillary 1804130540626794](https://www.mapillary.com/app/?pKey=1804130540626794) · [edward](https://www.mapillary.com/app/user/edward) · 2026-10-14 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.974287, -79.537587 · 20.4 m
- local01:73 · [Mapillary 1407348790332407](https://www.mapillary.com/app/?pKey=1407348790332407) · [edward](https://www.mapillary.com/app/user/edward) · 2025-08-27 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.974822, -79.538037 · 57.0 m

~~~sh
python3 field.py feature w179816316
~~~

## Avenida Cuba · w619834153 · LOCAL01

[w619834153](https://www.openstreetmap.org/way/619834153) · 8.968723, -79.536400 · **limited**

**Observación**

LOCAL01 75 shows a zebra crossing at its approach and 74 shows shade from a projecting shop awning along the block.

**Contraste**

LOCAL01 74 northeast and 75 southwest follow the orange axis. The same shop frontage switches sides, supporting the match to the tagged three-lane one-way asphalt reach. Parked vehicles obscure curb use.

**Decisión de modelado**

Place the crossing at the visible junction once its ends are tied to the mapped corners. Keep the awning clear of the pedestrian edge and verify both curb ramps before adding them.

- local01:74 · [Mapillary 1439503813359583](https://www.mapillary.com/app/?pKey=1439503813359583) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.968540, -79.536520 · 24.2 m
- local01:75 · [Mapillary 284498894648238](https://www.mapillary.com/app/?pKey=284498894648238) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.968891, -79.536324 · 20.3 m

~~~sh
python3 field.py feature w619834153
~~~

## Avenida Martín Sosa · w148286766 · LOCAL01

[w148286766](https://www.openstreetmap.org/way/148286766) · 8.977359, -79.534941 · **limited**

**Observación**

LOCAL01 76 supports a deck above the asphalt and a visible roadside stair on the approach right. LOCAL01 77 is useful for the near blue frontage only.

**Contraste**

LOCAL01 76 east-southeast shows the span ahead at the purple crossing, while 77 west-northwest shows a blue structure at the near edge. These fit opposing approaches on the tagged two-way road, but the 2024 crop does not confirm the full span seen in 2026.

**Decisión de modelado**

Keep an open road passage under the mapped crossing and locate only the visible stair approach. Hold the opposite landing and verify both supports, deck clearance and approach grades with side views.

- local01:76 · [Mapillary 834584652773822](https://www.mapillary.com/app/?pKey=834584652773822) · [edward](https://www.mapillary.com/app/user/edward) · 2026-06-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.977438, -79.535133 · 22.9 m
- local01:77 · [Mapillary 356979623787350](https://www.mapillary.com/app/?pKey=356979623787350) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.977240, -79.534748 · 24.9 m

~~~sh
python3 field.py feature w148286766
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
