[El Chorrillo](README.md) · [#148](https://github.com/Rolilink/open-pty/issues/148)

# El Chorrillo · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Viaducto Torrijos-Carter · w1582477200 · CANAL01

[w1582477200](https://www.openstreetmap.org/way/1582477200) · 8.945741, -79.545928 · **hold**

**Observación**

OSM v1 tags a layer-1 viaduct with start_date 2024-02. The plan shows its mapped structure crossing the shore, near road ways w1222549183 and w1222549184, both tagged foot=no. No reviewed photo.

**Contraste**

The local records confirm bridge=viaduct on the v1 outline and bridge=yes, layer=1 and foot=no on both w1222549183 v6 and w1222549184 v7.

**Decisión de modelado**

Keep both one-way axes and check for duplicate deck surfaces. Apply foot=no to those roads only. Hold separate pedestrian links, supports and deck heights until side and approach views establish them. The 0 m display grade cannot set clearance.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w1582477200
~~~

## Estadio Maracaná · w502976062 · CANAL01

[w502976062](https://www.openstreetmap.org/way/502976062) · 8.945818, -79.549520 · **hold**

**Observación**

OSM v8 tags a soccer stadium. The plan shows a broad, slightly bowed perimeter with stepped corners, paths and green polygons along its edges. Nearby footbridge w516962671 is layer 1. No reviewed photo.

**Contraste**

The v8 leisure=stadium and sport=soccer tags support the site use. The stepped perimeter alone cannot locate stands or gates.

**Decisión de modelado**

Preserve the perimeter and mapped paths. Check bridge endpoints before routing to the stadium. Hold roof, stands, gates and grade transitions for matched views.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w502976062
~~~

## Embarcadeo Chorrillo · w759631124 · CANAL01

[w759631124](https://www.openstreetmap.org/way/759631124) · 8.945286, -79.548228 · **hold**

**Observación**

OSM v5 maps a short oblique pier at the shoreline. The brief lists service way w759838630 within 0.2 m of the selected location. No matched view establishes how the way meets the pier or who can use it.

**Contraste**

The 0.2 m reported for highway=service way w759838630 is a proximity figure. It cannot establish a gap or a shared landing node.

**Decisión de modelado**

Preserve the pier and coast outlines. Check endpoint IDs and access tags before joining routes. Hold barriers, landing geometry and platform height above water.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w759631124
~~~

## Centro Comercial El Chorrillo · r18074646 · CANAL01

[r18074646](https://www.openstreetmap.org/relation/18074646) · 8.951187, -79.544656 · **limited**

**Observación**

OSM v2 maps a retail building with two tagged levels and a recess on the south side. On 6 January 2024, 12 shows a yellow band at left, 13 a gray wall with a raised end, and 14 a projecting multicolored fascia at left. Blur interrupts the curb line and the frontage matches remain tentative.

**Contraste**

The v2 tags building=retail and building:levels=2 describe the building as a whole. Frames 12–14 cannot establish retail use on both floors or tie all three faces to one corner.

**Decisión de modelado**

Preserve the plan recess. Match its returns to the service road and distinguish the orange frontage across the street in 14. Hold fascia depth, entrances, sidewalk continuity and roof form.

- canal01:12 · [Mapillary 1554538968432896](https://www.mapillary.com/app/?pKey=1554538968432896) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.951007, -79.545024 · 45.2 m
- canal01:13 · [Mapillary 1929503840802157](https://www.mapillary.com/app/?pKey=1929503840802157) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.951641, -79.545447 · 100.4 m
- canal01:14 · [Mapillary 751523197177787](https://www.mapillary.com/app/?pKey=751523197177787) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.951097, -79.545481 · 91.4 m

~~~sh
python3 field.py feature r18074646
~~~

## Prospero Piñel · w555281612 · CURB01

[w555281612](https://www.openstreetmap.org/way/555281612) · 8.951064, -79.541298 · **hold**

**Observación**

CURB01 frames 108 and 109 show wet pavement and irregular margins around the intersection. Assignment of those margins and any drainage or sidewalk gap to Prospero Piñel is unresolved.

**Contraste**

CURB01 frames 108 and 109 (both 2024-01-06) look roughly southeast and northwest across the station, close to the axis of intersecting Calle 18 Oeste. Frame 108 shows a wet uneven corner and a grassy opening. Frame 109 shows vehicles along a broken vegetated margin with overhead lines. Both views could be on Calle 18 Oeste, which is also tagged asphalt. The target is the west-southwest to east-northeast one-way residential way in OSM v11.

**Decisión de modelado**

Keep the tagged asphalt, direction and junction geometry. Hold photo-derived edge changes. Look along Prospero Piñel from both sides of Calle 18 Oeste and take an oblique corner view showing which curb belongs to each way.

- curb01:108 · [Mapillary 369676136105626](https://www.mapillary.com/app/?pKey=369676136105626) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.951161, -79.541349 · 12.0 m
- curb01:109 · [Mapillary 1018194536406022](https://www.mapillary.com/app/?pKey=1018194536406022) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.950925, -79.541216 · 17.8 m

~~~sh
python3 field.py feature w555281612
~~~

## Avenida A · w555281617 · CURB01

[w555281617](https://www.openstreetmap.org/way/555281617) · 8.951215, -79.547461 · **limited**

**Observación**

CURB01 frames 110 and 111 support a dated work-zone exception at the east junction. Curb completion and placement on the selected way remain unresolved.

**Contraste**

CURB01 frame 110 (2026-06-10) approaches from near the east end and shows roadworks and a rough corner. CURB01 frame 111 (2026-07-08) approaches the same apartment corner from farther northeast, with a paved running surface and a pale new-looking edge beside disturbed ground. The shared corner ties the views to the junction, while the later curb may be on the approach leg. OSM v2 still specifies two-way, two-lane asphalt tertiary and maps a nearby elevated footway separately.

**Decisión de modelado**

Keep tagged asphalt and two-way topology. Hold permanent work-zone details, continuous curb changes and any pedestrian links inferred from the bridge. Get post-work views west along Avenida A from the junction and back toward it, with both sidewalk returns visible.

- curb01:110 · [Mapillary 1318508556769557](https://www.mapillary.com/app/?pKey=1318508556769557) · [edward](https://www.mapillary.com/app/user/edward) · 2026-06-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.951270, -79.547137 · 36.2 m
- curb01:111 · [Mapillary 27363213703340783](https://www.mapillary.com/app/?pKey=27363213703340783) · [edward](https://www.mapillary.com/app/user/edward) · 2026-07-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.951472, -79.547162 · 43.4 m

~~~sh
python3 field.py feature w555281617
~~~

## Calle 13 Oeste · w555281614 · CURB01

[w555281614](https://www.openstreetmap.org/way/555281614) · 8.950393, -79.538839 · **hold**

**Observación**

CURB01 frame 112 is historical evidence for a formed concrete edge at the probable reach. CURB01 frame 113 is evidence of a different-looking waterfront approach and leaves current conditions at the gate line unresolved.

**Contraste**

CURB01 frame 112 (2020-07-15) looks south along a concrete-looking reach with a raised edge, gate line and mature shade, consistent with the target axis and OSM v5's two-way residential concrete tag. CURB01 frame 113 (2024-01-06) looks northeast from the southwest waterfront approach and shows bare ground and rubble without a matching gate or street edge. Its offset and the mapped service way leave the affiliation uncertain.

**Decisión de modelado**

Keep the concrete road and separate service way as mapped. Hold the older gate, curb and shade treatment and the newer bare-ground treatment. Check from the north and from the bend with the gate and service-road junction in view.

- curb01:112 · [Mapillary 291897989195100](https://www.mapillary.com/app/?pKey=291897989195100) · [stephanieev](https://www.mapillary.com/app/user/stephanieev) · 2020-07-15 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.950552, -79.538812 · 17.9 m
- curb01:113 · [Mapillary 2094256970938450](https://www.mapillary.com/app/?pKey=2094256970938450) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.949903, -79.539285 · 73.0 m

~~~sh
python3 field.py feature w555281614
~~~

## Estadio Maracaná · w502976062 · EDGE01

[w502976062](https://www.openstreetmap.org/way/502976062) · 8.946439, -79.549018 · **limited**

**Observación**

Estadio Maracaná has a blue and white patterned wall with an open band beneath a canopy on spaced posts along part of its north edge. EDGE01 41 (2024-01-07) shows a curb, planted strip and a separate raised span at left. Parked vehicles obscure parts of the base in EDGE01 40 (2024-01-07) and EDGE01 42 (2024-01-06). No gate is confirmed at the selected point.

**Contraste**

EDGE01 40 and EDGE01 42 show the same wall and roofline through glare. EDGE01 41 shows the open gap and supports from the other direction. All three face the same side, so the earlier caution against roofing the whole outline stands.

**Decisión de modelado**

Retain the OSM v8 site and paths. Limit wall and canopy detail to the visible stretch. Keep the layer 1 footbridge w516962671 above the road surface. Check a side view of its landing and clearance and an opposite-side view of stands and gates before adding connections.

- edge01:40 · [Mapillary 1449744638979629](https://www.mapillary.com/app/?pKey=1449744638979629) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.946597, -79.548845 · 25.8 m
- edge01:41 · [Mapillary 1176538239995650](https://www.mapillary.com/app/?pKey=1176538239995650) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.946614, -79.549172 · 25.8 m
- edge01:42 · [Mapillary 1123867135490167](https://www.mapillary.com/app/?pKey=1123867135490167) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.946611, -79.548972 · 19.7 m

~~~sh
python3 field.py feature w502976062
~~~

## Avenida A · w618628605 · LOCAL01

[w618628605](https://www.openstreetmap.org/way/618628605) · 8.950929, -79.544175 · **limited**

**Observación**

LOCAL01 200 and 201 show an open central travel strip flanked by curbside parking in the captured conditions. Portions of the frontage walk are visible beside the orange block.

**Contraste**

The orange and blue blocks swap sides between LOCAL01 200 eastbound and 201 westbound, consistent with the mapped alignment. Wet asphalt fits OSM v6. Parked vehicles and blur conceal the edges, and the views cannot resolve how the tagged three lanes are allocated.

**Decisión de modelado**

Keep asphalt through the matched block and leave lane-striping and parking-bay geometry pending. Stop the frontage-walk detail where parked vehicles hide the curb. Check clear views of both edges and lane markings before assigning the cross-section.

- local01:200 · [Mapillary 1173601177005036](https://www.mapillary.com/app/?pKey=1173601177005036) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.950975, -79.544349 · 19.9 m
- local01:201 · [Mapillary 8482663001761129](https://www.mapillary.com/app/?pKey=8482663001761129) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.950985, -79.544014 · 18.7 m

~~~sh
python3 field.py feature w618628605
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
