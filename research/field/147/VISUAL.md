[San Felipe](README.md) · [#147](https://github.com/Rolilink/open-pty/issues/147)

# San Felipe · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Basílica Metropolitana Santa María la Antigua · w140348509 · CANAL01

[w140348509](https://www.openstreetmap.org/way/140348509) · 8.952648, -79.535356 · **limited**

**Observación**

OSM v19 records two levels and roof:colour=#bf5f3c. In June 2026, frame 0 shows a long pale wall with high narrow windows and a recessed arched opening on the right. Frame 2 looks along the street toward a tower. The July 2020 crop in 1 shows masonry arches, a projecting base and a pale return.

**Contraste**

Frame 0 resolves one large arched opening on the right. The tower ahead in 2 cannot be assigned to the basilica or to a specific opposite frontage.

**Decisión de modelado**

Match the base and corner in 1 to the plaza edge before checking the arch reveal against 0. Keep the left-hand balconies in 0 separate. Hold the full front and tower profiles.

- canal01:0 · [Mapillary 1509218057608266](https://www.mapillary.com/app/?pKey=1509218057608266) · [edward](https://www.mapillary.com/app/user/edward) · 2026-06-15 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.952335, -79.535060 · 47.6 m
- canal01:1 · [Mapillary 827835778133228](https://www.mapillary.com/app/?pKey=827835778133228) · [stephanieev](https://www.mapillary.com/app/user/stephanieev) · 2020-07-15 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.952801, -79.534854 · 57.8 m
- canal01:2 · [Mapillary 1526386432518274](https://www.mapillary.com/app/?pKey=1526386432518274) · [edward](https://www.mapillary.com/app/user/edward) · 2026-06-15 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.952550, -79.534987 · 42.1 m

~~~sh
python3 field.py feature w140348509
~~~

## Iglesia San Francisco de Asís · w157401241 · CANAL01

[w157401241](https://www.openstreetmap.org/way/157401241) · 8.953190, -79.532939 · **limited**

**Observación**

OSM v11 records two levels. In January 2024, frame 5 shows a tower at right with projecting arch surrounds and recessed openings along the same street edge. Trees and haze obscure 3. Frame 4 looks across a planted court with several frontages.

**Contraste**

Frame 5 shows arches on both sides of the street. The projecting canopy on the left could be confused with the tower-side bays on the right.

**Decisión de modelado**

Match the right-hand return to Avenida B and check the existing church model for recesses in an oblique view. Hold exact depths, the cropped tower top and the court wing until its boundary with Palacio Bolívar is clear.

- canal01:3 · [Mapillary 265643209975495](https://www.mapillary.com/app/?pKey=265643209975495) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.953100, -79.533566 · 69.6 m
- canal01:4 · [Mapillary 398782199172678](https://www.mapillary.com/app/?pKey=398782199172678) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.952769, -79.532834 · 48.0 m
- canal01:5 · [Mapillary 901389361494019](https://www.mapillary.com/app/?pKey=901389361494019) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.952984, -79.532820 · 26.3 m

~~~sh
python3 field.py feature w157401241
~~~

## Paseo de Las Bovedas · w669450977 · CANAL01

[w669450977](https://www.openstreetmap.org/way/669450977) · 8.949691, -79.531792 · **limited**

**Observación**

OSM v4 records one building level and layer=1. The June 2017 views show brick paving, parapets and steps in 6–7 and a weathered wall with recessed arched openings beside a planted court in 8. Their vertical relationship remains unresolved.

**Contraste**

Frames 6–7 and 8 lack a common visible landing that would establish the court's level relative to the parapet walk.

**Decisión de modelado**

Retain the footprint and check both ends of w112727134 against the walk and court in section. Hold the stair connection and all heights. Neither incline=up nor the 0 m display samples establish the rise.

- canal01:6 · [Mapillary 1115179015662356](https://www.mapillary.com/app/?pKey=1115179015662356) · [karenm1012](https://www.mapillary.com/app/user/karenm1012) · 2017-06-23 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.949557, -79.532075 · 34.5 m
- canal01:7 · [Mapillary 612843899671823](https://www.mapillary.com/app/?pKey=612843899671823) · [karenm1012](https://www.mapillary.com/app/user/karenm1012) · 2017-06-23 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.949321, -79.532085 · 52.2 m
- canal01:8 · [Mapillary 811316193129870](https://www.mapillary.com/app/?pKey=811316193129870) · [karenm1012](https://www.mapillary.com/app/user/karenm1012) · 2017-06-23 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.949940, -79.531933 · 31.6 m

~~~sh
python3 field.py feature w669450977
~~~

## Plaza de la Independencia · w1571507728 · CANAL01

[w1571507728](https://www.openstreetmap.org/way/1571507728) · 8.952494, -79.534738 · **hold**

**Observación**

OSM v1 records Plaza de la Independencia as place=square and leisure=park, also called Plaza Catedral. The 2026 views in 9 and 11 show balconies and street paving. The 2024 view in 10 shows part of an arched corner. Interior surfaces and routes remain unverified.

**Contraste**

Frames 9 and 11 face building fronts, and blur in 10 obscures the corner. The nearby classification of r18211487 alone does not establish a path through the square.

**Decisión de modelado**

Retain the square boundary. Check relation members and entrance nodes before routing. Hold interior paving, planting, stairs and curb transitions until views connect the entrances to the interior.

- canal01:9 · [Mapillary 27208836052100761](https://www.mapillary.com/app/?pKey=27208836052100761) · [edward](https://www.mapillary.com/app/user/edward) · 2026-06-15 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.952128, -79.534648 · 41.6 m
- canal01:10 · [Mapillary 3670035459992239](https://www.mapillary.com/app/?pKey=3670035459992239) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.953188, -79.534656 · 77.3 m
- canal01:11 · [Mapillary 1786346912775354](https://www.mapillary.com/app/?pKey=1786346912775354) · [edward](https://www.mapillary.com/app/user/edward) · 2026-06-15 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.952265, -79.534498 · 36.6 m

~~~sh
python3 field.py feature w1571507728
~~~

## Calle 11 Oeste · w387444164 · CURB01

[w387444164](https://www.openstreetmap.org/way/387444164) · 8.952107, -79.538028 · **limited**

**Observación**

CURB01 frames 102 and 103 support stone paving at the junction and a candidate localized curb return. The yellow paint, frontage assignment and sidewalk continuity along the target remain uncertain.

**Contraste**

CURB01 frame 102 (2024-01-06) looks toward the northward opening from near the south junction and shows reddish paving, but blur and a vehicle obscure the curb. CURB01 frame 103 (2024-01-07) looks across from the west and clearly shows a raised corner walk and a yellow curb return beside close-set frontages. The paving agrees with OSM v4's one-way residential paving-stone way, but the clearer curb could wrap onto the adjoining frontage.

**Decisión de modelado**

Keep the tagged centerline and surface. Hold the exact curb placement and paint limits until a clear along-way view from north of the junction and a side-on view tie the return to the target.

- curb01:102 · [Mapillary 334067656140643](https://www.mapillary.com/app/?pKey=334067656140643) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.951934, -79.537996 · 19.4 m
- curb01:103 · [Mapillary 1717121808787443](https://www.mapillary.com/app/?pKey=1717121808787443) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.952046, -79.538160 · 16.0 m

~~~sh
python3 field.py feature w387444164
~~~

## Avenida Pablo Arosemena · w147110511 · CURB01

[w147110511](https://www.openstreetmap.org/way/147110511) · 8.955063, -79.536502 · **limited**

**Observación**

Use CURB01 frame 105 for the plaza-side curb and separated park edge at this station. CURB01 frame 104 corroborates the corridor divider. The example stop is tagged without a shelter, and neither frame establishes stop shade or a cycle connection here.

**Contraste**

CURB01 frame 104 (2024-01-06) shows a planted divider and the green edge on the left in a hazy view. CURB01 frame 105 (2024-01-07) shows the bank, steps and roadside posts on the right, consistent with the northbound approach from the roundabout. The reversed park side makes frame 104 plausible on the opposing carriageway. OSM v14 tags a one-way tertiary, with a separate opposing way and nearby plaza steps, cycle way and stop.

**Decisión de modelado**

Keep the carriageways and mapped plaza paths separate. Limit post and curb treatment to the confirmed frontage. Check from both ends of this carriageway and take a plaza-side view of the steps, crossing and stop before joining their edges.

- curb01:104 · [Mapillary 1858910357919371](https://www.mapillary.com/app/?pKey=1858910357919371) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.955195, -79.536505 · 14.5 m
- curb01:105 · [Mapillary 1067973741091739](https://www.mapillary.com/app/?pKey=1067973741091739) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.954970, -79.536591 · 14.2 m

~~~sh
python3 field.py feature w147110511
~~~

## Calle Central · w179808016 · CURB01

[w179808016](https://www.openstreetmap.org/way/179808016) · 8.951637, -79.532329 · **limited**

**Observación**

CURB01 frames 106 and 107 support a paving-stone street with close-set frontages and locally raised pedestrian edges. Their sightlines leave the curb continuity around the entrance and the nearby tagged step and ramp arrangement unresolved.

**Contraste**

CURB01 frames 106 and 107 (both 2024-01-06) look along the north-south leg from opposite ends. A pale masonry frontage and blue frontage swap sides, and both views show reddish paving. Frame 106 is hazier and shows the pale frontage's narrow edge at close range. Frame 107 shows the projecting entrance and a partly screened curb. OSM v9 tags one-way tertiary with paving stones and lists separate nearby sidewalk and step features.

**Decisión de modelado**

Keep paving stones and constrain any raised-edge treatment to the photographed leg. Check both corners and the entrance from pedestrian height, including a view across the street to locate curb breaks. Leave mapped steps and shoreline on their own geometry.

- curb01:106 · [Mapillary 1459130278323675](https://www.mapillary.com/app/?pKey=1459130278323675) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.951754, -79.532345 · 13.1 m
- curb01:107 · [Mapillary 974227897247434](https://www.mapillary.com/app/?pKey=974227897247434) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.951480, -79.532327 · 17.4 m

~~~sh
python3 field.py feature w179808016
~~~

## Calle 5a Oeste · w147097594 · LOCAL01

[w147097594](https://www.openstreetmap.org/way/147097594) · 8.952528, -79.534486 · **limited**

**Observación**

LOCAL01 198 shows reddish carriageway pavers and a raised curb beneath the projecting balconies on the east frontage. LOCAL01 199 shows plaza shade, with the street-to-plaza transition obscured.

**Contraste**

LOCAL01 198 looks north along the mapped plaza edge and shows pavers consistent with OSM v13. The older 199 looks southeast across a tree-shaded corner, with parked vehicles hiding the curb at the study point. The two views cannot establish a change in the crossing.

**Decisión de modelado**

Use pavers and a distinct frontage sidewalk only along the clearly visible east edge. Preserve the plaza paths and landmark geometry. Stop at the corner and verify the plaza-side curb, ramp and crossing in a current view.

- local01:198 · [Mapillary 2394184897730911](https://www.mapillary.com/app/?pKey=2394184897730911) · [edward](https://www.mapillary.com/app/user/edward) · 2026-06-15 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.952298, -79.534492 · 25.4 m
- local01:199 · [Mapillary 319963532873742](https://www.mapillary.com/app/?pKey=319963532873742) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.952707, -79.534656 · 27.2 m

~~~sh
python3 field.py feature w147097594
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
