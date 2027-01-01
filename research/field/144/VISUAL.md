[Pueblo Nuevo](README.md) · [#144](https://github.com/Rolilink/open-pty/issues/144)

# Pueblo Nuevo · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Estrella Azul ¦ Pueblo Nuevo · w926876832 · CENTRO01

[w926876832](https://www.openstreetmap.org/way/926876832) · 9.021821, -79.511627 · **hold**

**Observación**

Estrella Azul is mapped as industrial land with a factory use. Service way w1326084940 is listed 5 m away. The supplied sample leaves building footprints, roof forms, perimeter treatment and access conditions visually unresolved.

**Contraste**

OSM v8 records landuse=industrial and industrial=factory. The panel has no matched frame, and highway=service on w1326084940 gives no gate location.

**Decisión de modelado**

Retain the mapped land-use boundary and existing service topology. Hold building massing, yard grade, walls, gates and access links until matched roof and perimeter views locate them.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w926876832
~~~

## La Gran Estación · w179141175 · CENTRO01

[w179141175](https://www.openstreetmap.org/way/179141175) · 9.026855, -79.506264 · **limited**

**Observación**

OSM v8 maps a two-level retail mall wrapping around a long open center. On 7 January 2024, frames 52 and 54 show opposing oblique views along a low frontage with repeating columns, a projecting upper edge and deep shaded bays. Frame 53 from the west on 21 May 2026 shows an elevated structure and roadside retail whose connection to the mall is uncertain.

**Contraste**

Frames 52 and 54 both lie on the eastern side of the long wing. The west-side view in 53 cannot carry their bay pattern across the central opening to the other wing.

**Decisión de modelado**

Preserve the open center. Match the eastern corners and w1262641498 before assigning soffits or recessed bays. Hold western frontage details, roof profile, entrance links and any remodel date. Keep bus station w553907998 distinct from the mall and rail infrastructure.

- centro01:52 · [Mapillary 1042294064191751](https://www.mapillary.com/app/?pKey=1042294064191751) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.026321, -79.505608 · 93.2 m
- centro01:53 · [Mapillary 27580628548294049](https://www.mapillary.com/app/?pKey=27580628548294049) · [edward](https://www.mapillary.com/app/user/edward) · 2026-05-21 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.026870, -79.507758 · 164.3 m
- centro01:54 · [Mapillary 224787537371584](https://www.mapillary.com/app/?pKey=224787537371584) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.028036, -79.506269 · 130.6 m

~~~sh
python3 field.py feature w179141175
~~~

## P.H. San Roque · w1342708632 · CENTRO01

[w1342708632](https://www.openstreetmap.org/way/1342708632) · 9.006511, -79.510427 · **limited**

**Observación**

OSM v2 tags an apartment building with 36 building levels. January 2024 frames 55 and 57 show a slender pale shaft with strong vertical ribs and repeated horizontal edges. Frame 56 from the southeast shows stacked balcony-like projections above a lower frontage with framed openings at left and stepped slabs, exposed undersides and recessed bays at right. The split between mapped volumes remains unresolved.

**Contraste**

Frame 56 distinguishes the open slab stack on the right from the framed block on the left. The 0 m proximity of w1342708633 does not establish which footprint owns either part.

**Decisión de modelado**

Check the shaft silhouette in 55 and 57 and the slab returns in 56. Reconcile the two outlines and w1219562116 before joining the base or extending balcony details. Hold rear relief, metric height and the count of residential floors.

- centro01:55 · [Mapillary 1408278406731230](https://www.mapillary.com/app/?pKey=1408278406731230) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.005509, -79.510642 · 113.4 m
- centro01:56 · [Mapillary 1479632355949394](https://www.mapillary.com/app/?pKey=1479632355949394) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.006081, -79.510009 · 66.1 m
- centro01:57 · [Mapillary 416344447873109](https://www.mapillary.com/app/?pKey=416344447873109) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.005799, -79.510319 · 79.7 m

~~~sh
python3 field.py feature w1342708632
~~~

## Parque Hato Pintado · w496262615 · CENTRO01

[w496262615](https://www.openstreetmap.org/way/496262615) · 9.010687, -79.512297 · **limited**

**Observación**

OSM v7 maps a park. On 7 January 2024, frame 58 shows steps rising from the street into shade between low side walls. Frame 60 shows a grassy bank under mature trees. Frame 59 shows a wall beside pavement that appears to climb. Its boundary and the route beyond the steps are unresolved.

**Contraste**

Frames 58 and 60 establish local relief from the northwest, but 59 looks along a different stretch of road. The 44.5–56.3 m terrain sample range cannot measure the stair rise.

**Decisión de modelado**

Retain the park outline and pinned ground. Match the stair foot and wall ends to Calle los Coquillos w179835865 before locating them. Hold grading, landing height, interior path links and step-free access pending a measured profile and a continuous view.

- centro01:58 · [Mapillary 401620982388645](https://www.mapillary.com/app/?pKey=401620982388645) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.011204, -79.512795 · 79.2 m
- centro01:59 · [Mapillary 1417853788866583](https://www.mapillary.com/app/?pKey=1417853788866583) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.011609, -79.512323 · 102.0 m
- centro01:60 · [Mapillary 1127327798522319](https://www.mapillary.com/app/?pKey=1127327798522319) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.011391, -79.512602 · 84.8 m

~~~sh
python3 field.py feature w496262615
~~~

## Avenida 3 A Norte · w380094523 · CURB01

[w380094523](https://www.openstreetmap.org/way/380094523) · 8.999741, -79.521564 · **limited**

**Observación**

CURB01 frames 84 and 85 support staggered paved forecourts and driveway breaks with localized tree and eave shade. The broad parking edges and nearby service way w1345305165 do not establish a continuous sidewalk. Cars conceal curb faces and steps. The mapped drain and signal lie away from this frontage detail.

**Contraste**

On 2024-01-06, CURB01 frame 84 looks along the near north-south axis with the large tree at left and crowded hardstand at right. CURB01 frame 85 puts the tree at right and shows open parking approaches at left. The tree and frontages switching sides fit opposing views of the selected station. The marked asphalt corridor fits residential w380094523 v9. Camera orientation is separate from the tagged two-lane one-way operation.

**Decisión de modelado**

Vary only visible apron breaks and shade in this reach while retaining the tagged carriageway and service access. Walk each side past the tree, driveway openings and next junction to trace public path continuity and record any steps or curb cuts.

- curb01:84 · [Mapillary 1933386377114395](https://www.mapillary.com/app/?pKey=1933386377114395) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.999849, -79.521547 · 12.0 m
- curb01:85 · [Mapillary 484497593928481](https://www.mapillary.com/app/?pKey=484497593928481) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.999519, -79.521531 · 24.8 m

~~~sh
python3 field.py feature w380094523
~~~

## Avenida 12 de Octubre · w908251265 · CURB01

[w908251265](https://www.openstreetmap.org/way/908251265) · 9.016065, -79.517235 · **limited**

**Observación**

Keep the ground-level crossing approach visible in CURB01 frame 86 distinct from the elevated structures. CURB01 frame 87 shows the far verge and utility line but leaves the crossing's receiving landing out of clear view. Nearby w1282532050 and n9684249539 establish mapped features without proving curb ramps, signal control or station access.

**Contraste**

On 2024-01-07, CURB01 frame 86 looks westward toward the elevated line with painted crossing bars and a near path edge. CURB01 frame 87 looks eastward across lanes toward a long reddish frontage and grass verge, with the viaduct toward the left. The deck shifts as expected across the turning approach, consistent with primary one-way w908251265 v8 meeting the Transístmica. The examples register Línea 1 w1434617274 as bridge layer 2 and nearby covered steps w1325507531. The precise paint-to-node match remains uncertain.

**Decisión de modelado**

Preserve the mapped crossing, sidewalk and rail layers. Restrict frontage cues to the visible corners. Check both crossing landings and the turn from sidewalk height, then trace any stair or station connection with a separate view under the deck. Hold dimensions, ramp and signal details.

- curb01:86 · [Mapillary 768725468381522](https://www.mapillary.com/app/?pKey=768725468381522) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.016104, -79.517121 · 13.2 m
- curb01:87 · [Mapillary 410904524719416](https://www.mapillary.com/app/?pKey=410904524719416) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.016022, -79.517341 · 12.6 m

~~~sh
python3 field.py feature w908251265
~~~

## Calle La Pulida · w623167657 · CURB01

[w623167657](https://www.openstreetmap.org/way/623167657) · 9.013972, -79.507830 · **limited**

**Observación**

CURB01 frames 88 and 89 support a short raised roadside edge above a lower frontage, with a rougher, partly shaded opposite margin and overhead utilities. The hill reads in both directions. Wall function and ends, walking continuity, grade and runoff outlets remain unresolved.

**Contraste**

On 2024-01-07, CURB01 frame 88 looks east to northeast up the road with the pale wall and stepped tower podium on the right. CURB01 frame 89 looks back downhill with the same wall and podium on the left. The reversed frontage and double centerline fit the secondary asphalt approach at v3. OSM puts the bridge on separate w860197886 v2 over Quebrada Santa Elena west of the station. The wall in either view gives no deck extent or water level.

**Decisión de modelado**

Keep approach and tagged bridge separate and retain the stream alignment. Limit a low-wall cue to the matched approach and hold any structural interpretation. Check the wall ends and service mouth on foot, then get a side view showing both banks and the deck before extending any barrier. Leave the tower and bridge for individual review.

- curb01:88 · [Mapillary 1386480705401396](https://www.mapillary.com/app/?pKey=1386480705401396) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.013948, -79.507955 · 13.9 m
- curb01:89 · [Mapillary 336631586141463](https://www.mapillary.com/app/?pKey=336631586141463) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.014057, -79.507757 · 12.4 m

~~~sh
python3 field.py feature w623167657
~~~

## Estrella Azul ¦ Pueblo Nuevo · w926876832 · EDGE01

[w926876832](https://www.openstreetmap.org/way/926876832) · 9.020044, -79.510052 · **hold**

**Observación**

OSM v8 maps Estrella Azul as industrial land with factory use. On 2024-01-07, EDGE01 34 shows a low wall with red railing and a separate canopy across the bend. EDGE01 35 shows a white wall and fencing on the right. EDGE01 36 looks across the junction toward a grassy strip and mast. Walls and vegetation screen the yard. Building identity and access remain unresolved.

**Contraste**

CENTRO01 had no matched photo. The repeated mast and roadside wall in EDGE01 34, EDGE01 35 and EDGE01 36 help align the bend. They do not identify the factory or place an opening on its boundary.

**Decisión de modelado**

Keep the land-use polygon and mapped surface roads separate. Infer no deck or yard level from estimated terrain. Seek an overhead view covering the full boundary and a continuous street-level photo tying any gate to the service way before adding factory geometry or access.

- edge01:34 · [Mapillary 1019960946129884](https://www.mapillary.com/app/?pKey=1019960946129884) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.019854, -79.510166 · 24.4 m
- edge01:35 · [Mapillary 2364792730377587](https://www.mapillary.com/app/?pKey=2364792730377587) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.020076, -79.509862 · 21.2 m
- edge01:36 · [Mapillary 2279801262417255](https://www.mapillary.com/app/?pKey=2279801262417255) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.019690, -79.509942 · 41.0 m

~~~sh
python3 field.py feature w926876832
~~~

## Calle 1era · w179835840 · LOCAL01

[w179835840](https://www.openstreetmap.org/way/179835840) · 9.011415, -79.512510 · **limited**

**Observación**

LOCAL01 158 shows a sloping planted bank beyond the road edge. Frame 159 supports the bank-side tree canopy and shows an opposite view up the road.

**Contraste**

LOCAL01 158 faces northeast with the grassy bank on its right. Frame 159 faces southwest with a shaded grassy edge on its left, consistent with the southeast green parcel on the OSM v15 diagram. Lighting limits the surface check.

**Decisión de modelado**

Shape the planted bank along the visible southeast edge using the pinned terrain as the base. Stop at the ends hidden by trees and check its tie-in and any public path at the adjacent junction.

- local01:158 · [Mapillary 298376499919045](https://www.mapillary.com/app/?pKey=298376499919045) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.011340, -79.512639 · 16.4 m
- local01:159 · [Mapillary 3279151872380754](https://www.mapillary.com/app/?pKey=3279151872380754) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.011531, -79.512437 · 15.2 m

~~~sh
python3 field.py feature w179835840
~~~

## Calle La Pulida · w623167660 · LOCAL01

[w623167660](https://www.openstreetmap.org/way/623167660) · 9.013249, -79.509650 · **limited**

**Observación**

LOCAL01 160 shows transverse white bars on its approach. Frame 161 shows the right-hand curb return and a paved corner beside a white wall.

**Contraste**

LOCAL01 160 looks east and 161 west toward the OSM v9 side-street junction. Both show dark pavement and double yellow center markings consistent with the tagged secondary asphalt road. The white bars in 160 lack an equally clear reverse view.

**Decisión de modelado**

Add the visible approach bars and corner curb return within the sampled junction. Verify the marking layout, opposite curb ramp and any cycle crossing from a side-on view before connecting the pedestrian route.

- local01:160 · [Mapillary 1511760282887720](https://www.mapillary.com/app/?pKey=1511760282887720) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.013217, -79.509857 · 23.1 m
- local01:161 · [Mapillary 1634278600752200](https://www.mapillary.com/app/?pKey=1634278600752200) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.013330, -79.509485 · 20.2 m

~~~sh
python3 field.py feature w623167660
~~~

##  · w82306601 · LOCAL01

[w82306601](https://www.openstreetmap.org/way/82306601) · 9.000341, -79.521365 · **hold**

**Observación**

LOCAL01 162 supports a curved curb and paved footway beside the left wall. Frame 163 leaves the opposite approach and any change since 2015 unresolved.

**Contraste**

LOCAL01 162 looks east past a left corner consistent with the OSM v6 grid and shows a dashed lane divider on dark pavement. The 2015 fixed frame 163 is largely blocked by a vehicle and shows frontage without a clear westward sightline to the station.

**Decisión de modelado**

Keep the OSM one-way layout as the base. Limit any curb refinement to the visible return in 162 and verify the other corner and lane continuity from a clear view west along the way.

- local01:162 · [Mapillary 948764140228827](https://www.mapillary.com/app/?pKey=948764140228827) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.000303, -79.521566 · 22.5 m
- local01:163 · [Mapillary 512578243456865](https://www.mapillary.com/app/?pKey=512578243456865) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.000337, -79.520859 · 55.7 m

~~~sh
python3 field.py feature w82306601
~~~

## Carretera Transístmica · w555297608 · LOCAL01

[w555297608](https://www.openstreetmap.org/way/555297608) · 9.019036, -79.516933 · **limited**

**Observación**

LOCAL01 164 shows the cap and roadway opening beneath it. Frame 165 shows the pier base inside the planted strip and a separate paved edge by the buildings.

**Contraste**

LOCAL01 164 looks south-southeast and 165 north-northeast along the viaduct axis. Both show the concrete deck over a planted pier strip beside the traffic lanes, consistent with the parallel purple line in OSM v22. The reverse view alone cannot assign every lane to the one-way way.

**Decisión de modelado**

Model the visible deck and pier strip as separate from the road grade. Stop at the shown pier group and check the carriageway assignment, pier positions and deck clearance in a side view.

- local01:164 · [Mapillary 1366990250589958](https://www.mapillary.com/app/?pKey=1366990250589958) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.019221, -79.516972 · 20.9 m
- local01:165 · [Mapillary 1579822436207388](https://www.mapillary.com/app/?pKey=1579822436207388) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.018826, -79.516997 · 24.2 m

~~~sh
python3 field.py feature w555297608
~~~

## Avenida Fernández de Córdoba · w1264283462 · LOCAL01

[w1264283462](https://www.openstreetmap.org/way/1264283462) · 9.002110, -79.520097 · **limited**

**Observación**

LOCAL01 166 shows a hard frontage apron beside the curb. Frame 167 shows white stripes at the west-side mouth and a transverse line on the main road.

**Contraste**

LOCAL01 166 looks south with the long wall on the right. Frame 167 looks north with the same frontage on the left and a side opening consistent with the west-side junction in OSM v2. The roadway is consistent with a two-way multilane reach.

**Decisión de modelado**

Model the paved apron and the visible west-side curb opening with its markings. Stop the crossing treatment at the visible paint and verify its endpoints and curb ramps from the opposite corner.

- local01:166 · [Mapillary 1016975809853621](https://www.mapillary.com/app/?pKey=1016975809853621) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.002314, -79.520106 · 22.6 m
- local01:167 · [Mapillary 323135184059973](https://www.mapillary.com/app/?pKey=323135184059973) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.001869, -79.520087 · 26.7 m

~~~sh
python3 field.py feature w1264283462
~~~

## Avenida Fernández de Córdoba · w386249709 · LOCAL01

[w386249709](https://www.openstreetmap.org/way/386249709) · 9.004983, -79.520239 · **limited**

**Observación**

LOCAL01 168 and 169 show a broad hard-paved forecourt along the west frontage, with recessed entries and vehicle access. Pedestrian continuity across the forecourt is unclear.

**Contraste**

LOCAL01 168 looks south with the orange frontage on the right. Frame 169 looks north with it on the left, placing it west of the OSM v7 road. The views support the road alignment but leave the parallel purple feature's vertical relationship unresolved.

**Decisión de modelado**

Model the visible setback and forecourt apron within that frontage. Stop at its ends and check the pedestrian line through the driveways and the rail layer independently before adding geometry.

- local01:168 · [Mapillary 1532477137542359](https://www.mapillary.com/app/?pKey=1532477137542359) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.005192, -79.520261 · 23.2 m
- local01:169 · [Mapillary 1863162130813754](https://www.mapillary.com/app/?pKey=1863162130813754) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.004767, -79.520242 · 23.9 m

~~~sh
python3 field.py feature w386249709
~~~

## Avenida Fernández de Córdoba · w1264268716 · LOCAL01

[w1264268716](https://www.openstreetmap.org/way/1264268716) · 9.019824, -79.510235 · **limited**

**Observación**

LOCAL01 170 shows a single yellow center marking and a painted curb beside the fence. Frame 171 shows a raised paved edge on the building side and palms at the bend.

**Contraste**

LOCAL01 170 looks east with the fenced grounds on the left and lower building on the right. Frame 171 faces west-northwest with those edges reversed, fitting the OSM v8 bend. The dark surface in both views leaves the concrete tag unconfirmed.

**Decisión de modelado**

Follow the visible bend with the fence-side curb and building-side paved strip. Stop before the unseen continuation and check the pavement material, entrance transition and drainage at the low edge.

- local01:170 · [Mapillary 1074937454060839](https://www.mapillary.com/app/?pKey=1074937454060839) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.019780, -79.510431 · 22.1 m
- local01:171 · [Mapillary 798864942214612](https://www.mapillary.com/app/?pKey=798864942214612) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.019783, -79.510059 · 19.9 m

~~~sh
python3 field.py feature w1264268716
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
