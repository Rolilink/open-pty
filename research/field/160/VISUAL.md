[San Martín](README.md) · [#160](https://github.com/Rolilink/open-pty/issues/160)

# San Martín · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

**Sin tomas verificadas en este corte.** Usa solo los datos cartográficos con sus límites. El trabajo siguiente consiste en conseguir dos vistas públicas compatibles, confirmar la fecha y contrastar al menos una calle, un edificio y un paso peatonal con OSM. Deja la apariencia en espera.

## Comprobación de cobertura · 1 de enero de 2027

El índice de cámaras de trabajo no produjo posiciones dentro del límite de San Martín. Se repitió la consulta de Mapillary con un radio de 240 m en ocho centros de lugar de OpenStreetMap. En siete consultas faltó una capa de imágenes. En Cabobre el resultado fue inconcluso. Esto describe la respuesta de esta muestra. Puede haber imágenes fuera del índice o publicadas después.

| Centro de consulta | Resultado de la revisión |
| --- | --- |
| River Village · [n1602655010](https://www.openstreetmap.org/node/1602655010) | Consulta incompleta |
| Bajo El Piro · [n6766858721](https://www.openstreetmap.org/node/6766858721) | Consulta incompleta |
| Carriazo · [n6767488566](https://www.openstreetmap.org/node/6767488566) | Consulta incompleta |
| La Mesa · [n7527813246](https://www.openstreetmap.org/node/7527813246) | Consulta incompleta |
| Juan Gil · [n7779621729](https://www.openstreetmap.org/node/7779621729) | Consulta incompleta |
| El Valle de San Martín · [n7779621751](https://www.openstreetmap.org/node/7779621751) | Consulta incompleta |
| Cabobre · [n7779621752](https://www.openstreetmap.org/node/7779621752) | Sin coincidencia concluyente |
| San Miguel · [n7779621772](https://www.openstreetmap.org/node/7779621772) | Consulta incompleta |

En Wikimedia Commons se revisaron las coordenadas en ocho sectores. Las cuatro referencias dentro del contorno trataban de fauna. Se descartaron para el estudio vial. Para retomar el trabajo, busca primero dos vistas fechadas de un cruce de La Mesa. Contrasta orientación, margen peatonal y salida del drenaje. Conserva el resultado sin confirmar si la cámara está fuera de la vía.

##  · w1384315630 · CURB01

[w1384315630](https://www.openstreetmap.org/way/1384315630) · 9.225971, -79.255775 · **hold**

**Observación**

Retain the mapped residential spur and outline spacing as plan information. Surface, gates, setbacks from pavement and pedestrian edges are unresolved.

**Contraste**

The OSM v1 residential line meets a road at the south end and bends west at its north end. Scattered building outlines to the east and the separate residential line beyond them do not show how properties connect. The sheet supplies no matched frame.

**Decisión de modelado**

Preserve the tagged centerline and mapped junction. Check from the south junction toward the bend and back from the northern end for surface, entrances, runoff and any turning area.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w1384315630
~~~

## Calle Glady · w721267318 · CURB01

[w721267318](https://www.openstreetmap.org/way/721267318) · 9.173628, -79.258236 · **hold**

**Observación**

Retain the track classification and mapped bends. Stop cover, track surface, retaining edges and any connection across the river are unresolved.

**Contraste**

OSM v1 tags Calle Glady as a track and shows sharp bends. The asphalt and lane tags belong to the nearby tertiary Calle San Martín. The bus platform and Río Pacora are separate mapped features. The sheet supplies no matched frame.

**Decisión de modelado**

Keep the track, tertiary road, platform and river on their tagged alignments. Check the track entrance from Calle San Martín and the bend on the river side for surface transitions, drainage and a walkable link to the stop.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w721267318
~~~

##  · w721298989 · CURB01

[w721298989](https://www.openstreetmap.org/way/721298989) · 9.214709, -79.253382 · **hold**

**Observación**

Keep the mapped bend and branch geometry. Pavement, shoulder, embankments, retaining walls and drainage at the branch remain unresolved.

**Contraste**

The OSM v1 unclassified line bends at the station beside another mapped unclassified line, then reaches a junction to the northeast. The local display terrain varies substantially and gives no surveyed carriageway profile. The sheet supplies no matched frame.

**Decisión de modelado**

Keep the tagged alignment and use only confirmed OSM node connections. Check upslope and downslope from the branch, then look across the road at the bend for runoff and any cut or fill.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w721298989
~~~

## Para de buses N°1 Juan Gil · n6767131737 · EAST01

[n6767131737](https://www.openstreetmap.org/node/6767131737) · 9.174052, -79.258729 · **hold**

**Observación**

The v1 bus stop and platform node plots near the Calle San Martín bend, about 7 m from w147076700, which is tagged two-way. The 150 m display-grade sample spans an estimated 52.2–61.6 m.

**Contraste**

The public_transport=platform node lies about 7 m from two-way w147076700. That distance is to the mapped line and cannot locate a curb at the bend.

**Decisión de modelado**

Keep the node fixed and check connections to w147076700 and w721267318 separately. Hold the boarding side, shelter, crossing and verge slope. The 52.2–61.6 m range spans 150 m.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature n6767131737
~~~

##  · w147076695 · EAST01

[w147076695](https://www.openstreetmap.org/way/147076695) · 9.152277, -79.292745 · **hold**

**Observación**

The v2 tertiary way is tagged bridge=yes, layer=5, two lanes and asphalt. The plan shows a road crossing a water line. Río Cabobre w831070967 is nearby.

**Contraste**

OSM v2 bridge=yes and layer=5 establish vertical ordering only. The 41.2 m center sample gives no deck elevation or clearance.

**Decisión de modelado**

Preserve the span above the channel. Verify the crossed waterway against w831070967 and approach joins to w147076700 and w147076705. Hold deck slope, bank heights, piers and clearance.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w147076695
~~~

## Parque de La Mesa · w833367839 · EAST01

[w833367839](https://www.openstreetmap.org/way/833367839) · 9.174948, -79.271104 · **hold**

**Observación**

The v1 park polygon has a rounded west edge, roads around its perimeter and a separate gray outline across the road to the east. The 150 m display-grade sample spans an estimated 102.3–106.3 m.

**Contraste**

OSM v1 leisure=park follows the rounded west edge. The eastern road separates the park from the gray outline, whose use is unresolved.

**Decisión de modelado**

Keep the park polygon and surrounding streets separate. Check boundary path endpoints before adding access. Hold interior paths, amenities, planting and grade breaks.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w833367839
~~~

## C.E.B.G. La Mesa · w833373103 · EAST01

[w833373103](https://www.openstreetmap.org/way/833373103) · 9.177915, -79.273080 · **hold**

**Observación**

The v1 school area has an angled outline beside mapped roads. w693787267 is tagged residential. Estimated display grade spans 108.5–111.2 m across the 150 m sample.

**Contraste**

OSM v1 amenity=school supports the angled site outline. The highway=residential tag on w693787267 gives no gate position.

**Decisión de modelado**

Retain the site boundary and separate road alignments. Hold entrances, rooflines, steps and local grading until a connecting path and frontage are verified.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w833373103
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
