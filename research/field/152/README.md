[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#135](https://github.com/Rolilink/open-pty/issues/135) → [#152](https://github.com/Rolilink/open-pty/issues/152)

# Veracruz

Arraiján · [r11364567](https://www.openstreetmap.org/relation/11364567) v13 · 36 barrios urbanos y 6 lugares adicionales · 16 de 42 con pista de ubicación

[2,472 puntos](objects.csv) · [136 manzanas](blocks.csv) · [1,230 trazas](streets.csv) · [20 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#152`. En el archivo descomprimido entra en `areas/135/152/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Veracruz](../maps/districts/152.webp)

Según el INEC hay 6,655 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 709 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Check Howard, Panamá Pacífico, Farfán and the shore road toward Veracruz. Separate authorized routes, airport surfaces, port boundaries and mangroves.

### Secuencia

Start with mapped road, drainage and rail topology, keeping service roads distinct from runway and apron polygons and industrial land use distinct from mapped woodland. Audit residential crossings and sidewalk approaches before connecting pedestrian routes. Use the dated frames to identify construction cues and missing views. Preserve pinned terrain and keep estimated ground separate from engineered grades. Hold unverified entrances, access and finished structures.

### Revisión independiente

Frame 47 predates 45–46 by about 18 months. Frames 48–50 document works near two stop positions. The samples cannot resolve present structures, platform access or engineered grades.

### A pie de calle

Vegetation meets the roadside across these samples, with open grass and palms on the Poinciana approach and at Hendrikson, and dense woody growth at Farfán. Scope open verges and wooded edges to the individual reaches. Check side-road corners, ditch and path continuity, and the separation between the Farfán roadway and the waterside track.

### Límites y casos especiales

CANAL01 had no matched photo for either site. EDGE01 adds eastern roadside views. The plans crop both outlines and the rays only point toward selected edges. Neither site has a verified entrance or deck elevation.

### Primeras tareas verificables

- [ ] Audit each tagged marked, uncontrolled crossing separately. Accept a pedestrian link only if it meets the mapped carriageway and both sidewalk or verge approaches are confirmed. Hold curb ramps and crossing details pending views. [n10853527922](https://www.openstreetmap.org/node/10853527922) · [n10853527923](https://www.openstreetmap.org/node/10853527923)
- [ ] Check Calle 10 where it intersects the Quebrada in plan. Trace the road grade and channel on both sides. Accept a crossing treatment only when evidence distinguishes culvert, bridge or ford and confirms how road and flow continue through it. [w42497469](https://www.openstreetmap.org/way/42497469) · [w859080645](https://www.openstreetmap.org/way/859080645)
- [ ] Audit the mapped path intersection with Río Farfán from both banks. Preserve the stream and hold cross-bank routing unless the path approaches and physical crossing are matched. Compare profiles using pinned terrain as context for relief only. [w1311369797](https://www.openstreetmap.org/way/1311369797) · [w859081850](https://www.openstreetmap.org/way/859081850)
- [ ] Check the Venado Drop Zone polygon for classification conflicts. Keep its military land use and grassland tags distinct from any independently mapped road, runway or apron. Accept the audit when every overlapping surface retains its own source class and public routing requires separate access evidence. [w1451070530](https://www.openstreetmap.org/way/1451070530)

### Continuidad entre equipos

- **Interchange spanning teams** · 5 · `CR1261994013` · [#151](https://github.com/Rolilink/open-pty/issues/151), [#152](https://github.com/Rolilink/open-pty/issues/152). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Change of work area along the same way** · 39 · `Sw1070056036-9` · [#150](https://github.com/Rolilink/open-pty/issues/150), [#151](https://github.com/Rolilink/open-pty/issues/151), [#152](https://github.com/Rolilink/open-pty/issues/152). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 55 · `Tn1608169336` · [#151](https://github.com/Rolilink/open-pty/issues/151), [#152](https://github.com/Rolilink/open-pty/issues/152). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 33 · `J11734615501` · [#151](https://github.com/Rolilink/open-pty/issues/151), [#152](https://github.com/Rolilink/open-pty/issues/152). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 63 · `LX00296` · [#150](https://github.com/Rolilink/open-pty/issues/150), [#152](https://github.com/Rolilink/open-pty/issues/152). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J11734615501
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#1347](https://github.com/Rolilink/open-pty/issues/1347) | Altos de La Roca | Veracruz · `b2-4110` | [gn12242715](https://www.geonames.org/12242715/) | — |
| [#1348](https://github.com/Rolilink/open-pty/issues/1348) | Altos del Chumical | Veracruz · `b2-4111` | Por ubicar | — |
| [#1349](https://github.com/Rolilink/open-pty/issues/1349) | Barriada Alto de Miramar | Veracruz · `b2-4112` | [gn12242711](https://www.geonames.org/12242711/) | — |
| [#1350](https://github.com/Rolilink/open-pty/issues/1350) | Barriada Esperanza No.2 | Veracruz · `b2-4113` | Por ubicar | — |
| [#1351](https://github.com/Rolilink/open-pty/issues/1351) | Barriada Los Pinos | Veracruz · `b2-4114` | [gn12242751](https://www.geonames.org/12242751/) | — |
| [#1352](https://github.com/Rolilink/open-pty/issues/1352) | Barriada Bello Horizonte | Veracruz · `b2-4115` | [gn12242706](https://www.geonames.org/12242706/) | — |
| [#1353](https://github.com/Rolilink/open-pty/issues/1353) | Barriada Bello Horizonte No.2 | Veracruz · `b2-4116` | Por ubicar | — |
| [#1354](https://github.com/Rolilink/open-pty/issues/1354) | Barriada Cancún | Veracruz · `b2-4117` | [gn12242705](https://www.geonames.org/12242705/) | — |
| [#1355](https://github.com/Rolilink/open-pty/issues/1355) | Barriada Nueva Esperanza | Veracruz · `b2-4118` | Por ubicar | — |
| [#1356](https://github.com/Rolilink/open-pty/issues/1356) | Barriada Panamá | Veracruz · `b2-4121` | [gn11398369](https://www.geonames.org/11398369/) | — |
| [#1357](https://github.com/Rolilink/open-pty/issues/1357) | Charco Macho | Veracruz · `b2-4122` | [gn12242753](https://www.geonames.org/12242753/) | — |
| [#1358](https://github.com/Rolilink/open-pty/issues/1358) | Chumical | Veracruz · `b2-4123` | [n4413934130](https://www.openstreetmap.org/node/4413934130) | — |
| [#1359](https://github.com/Rolilink/open-pty/issues/1359) | Costa del Sol | Veracruz · `b2-4124` | [gn12242712](https://www.geonames.org/12242712/) | — |
| [#1360](https://github.com/Rolilink/open-pty/issues/1360) | El Realengo | Veracruz · `b2-4125` | Por ubicar | — |
| [#1361](https://github.com/Rolilink/open-pty/issues/1361) | El Triunfo | Veracruz · `b2-4126` | Por ubicar | — |
| [#1362](https://github.com/Rolilink/open-pty/issues/1362) | Koskuna | Veracruz · `b2-4127` | Por ubicar | — |
| [#1363](https://github.com/Rolilink/open-pty/issues/1363) | La Represa | Veracruz · `b2-4128` | [gn12242713](https://www.geonames.org/12242713/) | — |
| [#1364](https://github.com/Rolilink/open-pty/issues/1364) | La Victoria | Veracruz · `b2-4129` | Por ubicar | — |
| [#1365](https://github.com/Rolilink/open-pty/issues/1365) | Majagual | Veracruz · `b2-4130` | Por ubicar | — |
| [#1366](https://github.com/Rolilink/open-pty/issues/1366) | Veracruz | Veracruz · `b2-4131` | [n4413934109](https://www.openstreetmap.org/node/4413934109) | — |
| [#1367](https://github.com/Rolilink/open-pty/issues/1367) | Howard | Howard · `b2-4135` | [n7770555644](https://www.openstreetmap.org/node/7770555644) | — |
| [#1368](https://github.com/Rolilink/open-pty/issues/1368) | Residencial Howard | Howard · `b2-4136` | Por ubicar | — |
| [#1369](https://github.com/Rolilink/open-pty/issues/1369) | Villas de Howard | Howard · `b2-4137` | [n7770555643](https://www.openstreetmap.org/node/7770555643) | — |
| [#1370](https://github.com/Rolilink/open-pty/issues/1370) | Bosques del Pacífico | Panamá Pacífico · `b2-4141` | [n7770555660](https://www.openstreetmap.org/node/7770555660) | — |
| [#1371](https://github.com/Rolilink/open-pty/issues/1371) | Explora | Panamá Pacífico · `b2-4142` | [w1584745874](https://www.openstreetmap.org/way/1584745874) · variante | — |
| [#1372](https://github.com/Rolilink/open-pty/issues/1372) | Madeira | Panamá Pacífico · `b2-4143` | Por ubicar | — |
| [#1373](https://github.com/Rolilink/open-pty/issues/1373) | Palmía - Woodlands | Panamá Pacífico · `b2-4144` | Por ubicar | — |
| [#186](https://github.com/Rolilink/open-pty/issues/186) | Panamá Pacífico | Panamá Pacífico · `b2-4145` | [n3024856944](https://www.openstreetmap.org/node/3024856944) | [w623106708](https://www.openstreetmap.org/way/623106708) · 75 m |
| [#1374](https://github.com/Rolilink/open-pty/issues/1374) | Parterre | Panamá Pacífico · `b2-4146` | Por ubicar | — |
| [#1375](https://github.com/Rolilink/open-pty/issues/1375) | P.H. Midrise | Panamá Pacífico · `b2-4147` | Por ubicar | — |
| [#1376](https://github.com/Rolilink/open-pty/issues/1376) | P.H. SF1 | Panamá Pacífico · `b2-4148` | Por ubicar | — |
| [#1377](https://github.com/Rolilink/open-pty/issues/1377) | P.H. SF2 | Panamá Pacífico · `b2-4149` | Por ubicar | — |
| [#1378](https://github.com/Rolilink/open-pty/issues/1378) | P.H. SF3 | Panamá Pacífico · `b2-4150` | Por ubicar | — |
| [#1379](https://github.com/Rolilink/open-pty/issues/1379) | Residencial P.H. Nativa | Panamá Pacífico · `b2-4151` | Por ubicar | — |
| [#1380](https://github.com/Rolilink/open-pty/issues/1380) | River Valley | Panamá Pacífico · `b2-4152` | [w1285212689](https://www.openstreetmap.org/way/1285212689) | — |
| [#1381](https://github.com/Rolilink/open-pty/issues/1381) | The Westin | Playa Bonita · `b2-4156` | Por ubicar | — |
| [#1569](https://github.com/Rolilink/open-pty/issues/1569) | Altos de Buena Fe | Altos de Buena Fe · `p3-west-67` | Por ubicar | — |
| [#1570](https://github.com/Rolilink/open-pty/issues/1570) | Altos de Howard | Altos de Howard · `p3-west-68` | Por ubicar | — |
| [#1571](https://github.com/Rolilink/open-pty/issues/1571) | Altos del Tecal | Altos del Tecal · `p3-west-69` | Por ubicar | — |
| [#1572](https://github.com/Rolilink/open-pty/issues/1572) | Cerro Cabra Abajo | Cerro Cabra Abajo · `p3-west-70` | Por ubicar | — |
| [#1573](https://github.com/Rolilink/open-pty/issues/1573) | Cerro Cabra No.1 | Cerro Cabra No.1 · `p3-west-71` | Por ubicar | — |
| [#1574](https://github.com/Rolilink/open-pty/issues/1574) | Los Laureles | Los Laureles · `p3-west-73` | Por ubicar | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 709 | `height` 3 · `levels` 463 · `facade` 1 · `roof` 105 · `roof_detail` 0 |
| Volúmenes parciales | `part` | 3 | `height` 1 · `levels` 3 · `facade` 0 · `roof` 1 |
| Vías | `road` | 873 | `width` 0 · `paving` 43 · `lanes` 32 · `pedestrian` 3 · `pedestrian_width` 0 · `bicycle` 2 · `lighting` 0 · `directions` 152 · `width_paving_lanes` 0 · `none` 816 · `held_view` 1 · `partial_view` 4 |
| Ramales | `ramp` | 20 | `width` 0 · `paving` 1 · `lanes` 4 · `directions` 18 · `vertical` 2 |
| Recorridos a pie | `walk` | 190 | `width` 1 · `paving` 12 · `accessible` 0 · `lighting` 0 |
| Escaleras | `stairs` | 0 | Sin registros |
| Bicicletas | `cycle` | 4 | `width` 0 · `paving` 4 · `directions` 0 · `lighting` 0 |
| Puentes | `bridge` | 16 | `vertical` 16 · `width` 0 · `lighting` 0 · `protection` 0 · `partial_view` 1 |
| Túneles | `tunnel` | 44 | `vertical` 44 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 41 | `crossing` 40 · `signal` 0 · `accessible` 0 · `lighting` 0 |
| Señales luminosas | `signal` | 0 | Sin registros |
| Transporte público | `transit` | 3 | `transport` 3 · `accessible` 0 · `lighting` 0 · `partial_view` 1 |
| Parques y deporte | `park-sport` | 60 | `park` 60 · `accessible` 0 · `lighting` 0 |
| Vegetación | `vegetation` | 56 | `green` 35 · `trees` 1 |
| Red hídrica | `water` | 159 | `drain` 104 · `width` 0 · `vertical` 41 |
| Industria | `industry` | 74 | `roof` 0 · `height` 0 · `levels` 23 · `construction` 3 · `held_view` 1 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 88 unidades con posibles cubiertas, 25 que requieren un recorrido de borde, 6 para revisar el uso de suelo y 17 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
