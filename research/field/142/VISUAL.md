[Curundú](README.md) · [#142](https://github.com/Rolilink/open-pty/issues/142)

# Curundú · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Estadio Juan D. Arosemena · w550798044 · CENTRO01

[w550798044](https://www.openstreetmap.org/way/550798044) · 8.970068, -79.542028 · **hold**

**Observación**

OSM v11 maps baseball stadium grounds. In January 2024, frame 30 from the southeast shows a grassy bank rising to fencing, a light mast and part of a roofed structure. Frame 31 from the east shows a painted wall. Frame 32 from the south-southeast shows an opening beside exposed earth. The use of that opening is unresolved.

**Contraste**

The electrical-services lettering in 31 identifies advertising on a wall. It cannot identify the occupier or tie the opening in 32 to the stadium.

**Decisión de modelado**

Retain the stadium boundary. Hold stand geometry, bank dimensions and any public route from w1309120899 until a current view ties the opening and structure to the grounds.

- centro01:30 · [Mapillary 1783352658831590](https://www.mapillary.com/app/?pKey=1783352658831590) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.969504, -79.541467 · 87.7 m
- centro01:31 · [Mapillary 1410709192900429](https://www.mapillary.com/app/?pKey=1410709192900429) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.970346, -79.540848 · 133.3 m
- centro01:32 · [Mapillary 390688260643217](https://www.mapillary.com/app/?pKey=390688260643217) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.969170, -79.541817 · 101.9 m

~~~sh
python3 field.py feature w550798044
~~~

## Avenida Simón Bolívar · w29426469 · CENTRO01

[w29426469](https://www.openstreetmap.org/way/29426469) · 8.988380, -79.532933 · **limited**

**Observación**

OSM v10 marks a one-way, two-lane concrete primary bridge at layer 1 with foot=no. Parallel w29426474 v14 is also a layer-1 bridge. Frame 33 shows beams and piers above a lower road and grass island in January 2024. Barriers in 34 (May 2026) and 35 (January 2024) remain unassigned to a specific carriageway.

**Contraste**

Frame 33 shows the underside, while 34 and 35 look along traffic. Neither their camera points nor the nearby crossing listing establishes the level of n1865365475.

**Decisión de modelado**

Trace each deck through its own approaches and ramp joins. Check the lower road stays open. Verify the parent ways and level of n1865365475 before routing, exclude pedestrians from w29426469 and hold pier spacing, barrier placement and clearance. The 22.7 m display grade is an estimate.

- centro01:33 · [Mapillary 1021303335635135](https://www.mapillary.com/app/?pKey=1021303335635135) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.988491, -79.532985 · 13.5 m
- centro01:34 · [Mapillary 995196262866701](https://www.mapillary.com/app/?pKey=995196262866701) · [edward](https://www.mapillary.com/app/user/edward) · 2026-05-21 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.988238, -79.532852 · 18.1 m
- centro01:35 · [Mapillary 361859400206268](https://www.mapillary.com/app/?pKey=361859400206268) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.988440, -79.532778 · 18.2 m

~~~sh
python3 field.py feature w29426469
~~~

## Almacenadoras Kinte, S.A. · w1569313978 · CENTRO01

[w1569313978](https://www.openstreetmap.org/way/1569313978) · 8.977712, -79.538244 · **hold**

**Observación**

OSM v2 marks industrial warehouse land use. Frame 37 shows a low shed and fenced yard behind a raised roadside edge. Frames 36 and 38 show guardrails, trees and grassy relief obscuring the site.

**Contraste**

Frame 37 shows fencing and a low roof, but the screened views in 36 and 38 cannot tie that roof to the landuse=industrial polygon. The separate shop node n5417471507 supplies no building outline.

**Decisión de modelado**

Keep the industrial boundary and mapped service line w1351980077. Hold shed ownership, retaining height and any gate link until the road junction and fence return can be matched.

- centro01:36 · [Mapillary 1293349541585335](https://www.mapillary.com/app/?pKey=1293349541585335) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.978255, -79.537867 · 73.0 m
- centro01:37 · [Mapillary 1156762648968823](https://www.mapillary.com/app/?pKey=1156762648968823) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.977423, -79.537535 · 84.2 m
- centro01:38 · [Mapillary 1354293341916984](https://www.mapillary.com/app/?pKey=1354293341916984) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.977937, -79.537396 · 96.5 m

~~~sh
python3 field.py feature w1569313978
~~~

## Fenacota · w383896901 · CENTRO01

[w383896901](https://www.openstreetmap.org/way/383896901) · 8.989242, -79.533710 · **limited**

**Observación**

OSM v3 tags Fenacota as a six-level commercial building. January 2024 frames 39 and 41 show yellow window bands on flanking volumes, a narrow blue center and offset roof edges. The center appears set back. Frame 40 from the northeast shows a dark side wall above a separate-looking low frontage, with the base screened.

**Contraste**

Frames 39 and 41 show the same color breaks from eastern positions. The blue strip alone cannot establish how far the center sits behind the yellow bays.

**Decisión de modelado**

Compare the quick model's roof steps and bay returns against 39 and 41, then check the side corner in 40. Keep the fuel canopy and low shops separate. Hold exact recess depth, rear face, height and access from w1281329161.

- centro01:39 · [Mapillary 353153120857398](https://www.mapillary.com/app/?pKey=353153120857398) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.989258, -79.533278 · 47.5 m
- centro01:40 · [Mapillary 1104638147230868](https://www.mapillary.com/app/?pKey=1104638147230868) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.989490, -79.533390 · 44.5 m
- centro01:41 · [Mapillary 1165399701316797](https://www.mapillary.com/app/?pKey=1165399701316797) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.989105, -79.533120 · 66.6 m

~~~sh
python3 field.py feature w383896901
~~~

## Avenida Simón Bolívar · w619827993 · CURB01

[w619827993](https://www.openstreetmap.org/way/619827993) · 8.982488, -79.536369 · **hold**

**Observación**

CURB01 frames 72 and 73 support a divided roadway with locally different planting. The selected curb, mapped crossing approaches and signal hardware are unresolved. Backlight and traffic hide the edge in CURB01 frame 73.

**Contraste**

On 2024-01-07, CURB01 frame 72 looks obliquely across a narrow grass median toward a paved frontage. CURB01 frame 73 looks down the corridor past a greener separator under backlight. The westward sight line in the first view and southward view in the second fit the divided corridor, but no shared curb corner fixes either view to the selected three-lane one-way primary way v7 versus the nearby primary link. The OSM examples confirm signal node n3907052260 v3 independently of what the photos resolve.

**Decisión de modelado**

Keep the tagged carriageway, link, mapped paths, crossings and signals at their own locations. Hold photo-based curb or median edits at the station. Get a near-side view along the target and a view back from the signal or link mouth with both edges visible.

- curb01:72 · [Mapillary 1254488655497876](https://www.mapillary.com/app/?pKey=1254488655497876) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.982375, -79.536267 · 16.7 m
- curb01:73 · [Mapillary 962344748710353](https://www.mapillary.com/app/?pKey=962344748710353) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.982635, -79.536312 · 17.4 m

~~~sh
python3 field.py feature w619827993
~~~

## Calle 61 Oeste · w701400745 · CURB01

[w701400745](https://www.openstreetmap.org/way/701400745) · 8.993073, -79.534292 · **limited**

**Observación**

Give the Calle 61 mouth the curved curb and localized grass nose seen in CURB01 frames 74 and 75. Keep the fence and overhead utility corridor as approach cues. The span in CURB01 frame 75 leaves its landings and the nearby stop's shelter unresolved. The example tags bicycle=no on the adjoining arterial way only.

**Contraste**

CURB01 frame 74 on 2024-01-07 shows a side branch opening to the right by a shaded fence and a curb following the curve. CURB01 frame 75 on 2024-01-06 shows the mouth to the left around a pointed grass island, looking north along the arterial toward an overhead span. The swapped mouth and northward approach in the second view fit the westward bend and southern camera position on the plan. Both road views include adjacent w385918354 v14, so the arterial markings belong separately from residential one-way w701400745 v3.

**Decisión de modelado**

Limit the curb return and planting treatment to the mapped mouth. Keep footway bridge w1257914396, the tagged steps and La Locería I stop separate. Walk from the fence-side path to the island and photograph curb cuts, drainage, bridge landings and shade at the stop before joining any paths.

- curb01:74 · [Mapillary 352999874263680](https://www.mapillary.com/app/?pKey=352999874263680) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.993163, -79.534210 · 13.4 m
- curb01:75 · [Mapillary 1976329966118112](https://www.mapillary.com/app/?pKey=1976329966118112) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.992870, -79.534256 · 22.8 m

~~~sh
python3 field.py feature w701400745
~~~

## Avenida Nacional · w605025240 · CURB01

[w605025240](https://www.openstreetmap.org/way/605025240) · 8.970011, -79.539610 · **limited**

**Observación**

Use CURB01 frames 76 and 77 to distinguish the local paved frontage from the arterial across a narrow green separator. Slab overhangs and a partly obstructed building edge are visible. The two views leave the walkable strip, curb access at each end and current frontage condition unresolved.

**Contraste**

On 2024-01-06, CURB01 frame 76 looks across a grass strip toward a concrete frontage with projecting slabs. CURB01 frame 77 looks obliquely along the same frontage on the right, with the strip receding beside the marked carriageway. The slab face, boarded base and strip line up with the northwest building edge and parallel roads on the plan. The through lanes fit the nearby primary w146990454 v13. The selected v4 is separately tagged residential and one-way.

**Decisión de modelado**

Retain both OSM lines. Confine the separator cue to the matched frontage and leave gaps and curb cuts pending a walk along both ends. Keep the distinctive slab building out of procedural variation. Photograph the apron edge and its tie-ins from the residential way.

- curb01:76 · [Mapillary 1967358773679423](https://www.mapillary.com/app/?pKey=1967358773679423) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.969901, -79.539587 · 12.4 m
- curb01:77 · [Mapillary 1493291131594681](https://www.mapillary.com/app/?pKey=1493291131594681) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.970039, -79.539425 · 20.5 m

~~~sh
python3 field.py feature w605025240
~~~

## Avenida Luis Clement · w82106779 · LOCAL01

[w82106779](https://www.openstreetmap.org/way/82106779) · 8.972528, -79.540323 · **limited**

**Observación**

LOCAL01 116 and 117 show a raised yellow curb and paved walk along the east warehouse frontage. In 117 the curb turns away beside a pole base.

**Contraste**

LOCAL01 116 looks roughly north with the blue warehouse on the right. In 117 it is on the left, consistent with the opposing rays on v23. Both show asphalt and a dashed lane divider. The opposing camera headings do not establish travel direction.

**Decisión de modelado**

Build the east curb and walk through the visible frontage and round the visible curb return. Keep the pinned one-way tag. Verify whether the return is a driveway or side street and check the curb drop and walk width before extending it.

- local01:116 · [Mapillary 1637009767082928](https://www.mapillary.com/app/?pKey=1637009767082928) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.972323, -79.540346 · 22.8 m
- local01:117 · [Mapillary 1799594397195999](https://www.mapillary.com/app/?pKey=1799594397195999) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.972782, -79.540231 · 29.9 m

~~~sh
python3 field.py feature w82106779
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
