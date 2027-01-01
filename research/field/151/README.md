[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#135](https://github.com/Rolilink/open-pty/issues/135) → [#151](https://github.com/Rolilink/open-pty/issues/151)

# Arraiján Centro

Arraiján · [r11491018](https://www.openstreetmap.org/relation/11491018) v19 · 63 barrios urbanos y 9 lugares adicionales · 24 de 72 con pista de ubicación

[2,491 puntos](objects.csv) · [189 manzanas](blocks.csv) · [1,347 trazas](streets.csv) · [32 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#151`. En el archivo descomprimido entra en `areas/135/151/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Arraiján Centro](../maps/districts/151.webp)

Según el INEC hay 12,198 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 574 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Follow both western approaches from the Canal to Arraiján Centro. Test the Interamericana and Vía Centenario at bends and grade changes. Retain forest outside mapped built footprints.

### Secuencia

Start with separate directed drives from Arraiján Centro across Puente Centenario, checking both approaches, bank transitions and forested cuts. Then check Interamericana connections and the Panamá Pacífico interchange at deck and ground level. Refine the local bridge from opposing views. Keep January 2024 viaduct construction dated and hold unresolved geometry and clearances where photos or surface elevations cannot establish them.

### Revisión independiente

Frame 35 lies on the parallel alignment and 43–44 look across an interchange. Assigning barriers or abutments by proximity risks merging decks. Display grades cannot resolve openings below them.

### A pie de calle

Treat grade and pedestrian edges reach by reach. The town approach has covered frontage and a fenced green edge, the Bethel approaches show sloping grass, and the Cedro photos show the motorway. Preserve mapped road, steps and bridge layers, and keep motorway edge details off residential ways. Check current curb continuity and the grade breaks from both ends before setting edge details.

### Primeras tareas verificables

- [ ] Use the existing Centenario corridor to drive each direction from Arraiján Centro to the far bank. Check directed joins, pavement grade through bends and both bridge approaches, and separate the deck from water and roads below. Inspect forest at tile seams for gaps and intrusion into the roadway. [w1262628878](https://www.openstreetmap.org/way/1262628878) · [w1262628879](https://www.openstreetmap.org/way/1262628879) · [w1262628880](https://www.openstreetmap.org/way/1262628880) · [r11508397](https://www.openstreetmap.org/relation/11508397)
- [ ] Audit the residential street and track at their separate Río Bique plan crossings. Compare shared nodes, tags and longitudinal terrain sections at both banks. Hold each crossing type until evidence distinguishes a bridge, culvert, ford or disconnected ends. [w623573610](https://www.openstreetmap.org/way/623573610) · [w810557997](https://www.openstreetmap.org/way/810557997) · [w835872414](https://www.openstreetmap.org/way/835872414)
- [ ] Check the transition between tagged concrete stairs in cell (-119, 12). Trace the actual landings and preserve the layer 1 stair segment. Verify foot continuity at both ends and keep the stepped route out of the step-free network. [w1262659147](https://www.openstreetmap.org/way/1262659147) · [w1262659148](https://www.openstreetmap.org/way/1262659148)
- [ ] Audit the service road against the Cuarto Puente construction alignment in cell (-57, 18). Check shared nodes and a side profile before assigning a level. Acceptance requires no turn onto the construction way and a hold on unresolved clearance. [w1263935210](https://www.openstreetmap.org/way/1263935210) · [w1548631775](https://www.openstreetmap.org/way/1548631775)

### Continuidad entre equipos

- **Interchange spanning teams** · 5 · `CR1261994013` · [#151](https://github.com/Rolilink/open-pty/issues/151), [#152](https://github.com/Rolilink/open-pty/issues/152). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Change of work area along the same way** · 48 · `Sw1070056036-20` · [#150](https://github.com/Rolilink/open-pty/issues/150), [#151](https://github.com/Rolilink/open-pty/issues/151). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 76 · `Tn1608169336` · [#151](https://github.com/Rolilink/open-pty/issues/151), [#152](https://github.com/Rolilink/open-pty/issues/152). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 36 · `J11734615501` · [#151](https://github.com/Rolilink/open-pty/issues/151), [#152](https://github.com/Rolilink/open-pty/issues/152). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 57 · `LX00301` · [#150](https://github.com/Rolilink/open-pty/issues/150), [#151](https://github.com/Rolilink/open-pty/issues/151), [#152](https://github.com/Rolilink/open-pty/issues/152). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J11734615501
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#1285](https://github.com/Rolilink/open-pty/issues/1285) | Alto Bonito | Arraiján · `b2-3851` | [n4410770308](https://www.openstreetmap.org/node/4410770308) | — |
| [#1286](https://github.com/Rolilink/open-pty/issues/1286) | Altos de Las Acacias | Arraiján · `b2-3852` | Por ubicar | — |
| [#1287](https://github.com/Rolilink/open-pty/issues/1287) | Altos del Paraíso | Arraiján · `b2-3853` | Por ubicar | — |
| [#189](https://github.com/Rolilink/open-pty/issues/189) | Arraiján | Arraiján · `b2-3854` | [n4410707963](https://www.openstreetmap.org/node/4410707963) | — |
| [#1288](https://github.com/Rolilink/open-pty/issues/1288) | Bajo Las Palmas | Arraiján · `b2-3855` | Por ubicar | — |
| [#1289](https://github.com/Rolilink/open-pty/issues/1289) | Barriada Altos de Villa del Sol | Arraiján · `b2-3856` | Por ubicar | — |
| [#1290](https://github.com/Rolilink/open-pty/issues/1290) | Barriada Altos del Lago | Arraiján · `b2-3857` | Por ubicar | — |
| [#1291](https://github.com/Rolilink/open-pty/issues/1291) | Barriada El Cristal | Arraiján · `b2-3858` | [n4410702687](https://www.openstreetmap.org/node/4410702687) | — |
| [#1292](https://github.com/Rolilink/open-pty/issues/1292) | Barriada El Gringo | Arraiján · `b2-3859` | Por ubicar | — |
| [#1293](https://github.com/Rolilink/open-pty/issues/1293) | Barriada Paraíso | Arraiján · `b2-3860` | Por ubicar | — |
| [#1294](https://github.com/Rolilink/open-pty/issues/1294) | Barriada 26 de Diciembre | Arraiján · `b2-3861` | [n4410702686](https://www.openstreetmap.org/node/4410702686) | — |
| [#1295](https://github.com/Rolilink/open-pty/issues/1295) | Barriada 28 de Noviembre | Arraiján · `b2-3862` | [n4410737108](https://www.openstreetmap.org/node/4410737108) | — |
| [#1296](https://github.com/Rolilink/open-pty/issues/1296) | Barriada 7 de Septiembre | Arraiján · `b2-3863` | [n4410792025](https://www.openstreetmap.org/node/4410792025) | — |
| [#1297](https://github.com/Rolilink/open-pty/issues/1297) | Barriada Boo Yala | Arraiján · `b2-3864` | Por ubicar | — |
| [#1298](https://github.com/Rolilink/open-pty/issues/1298) | Barriada Canaán | Arraiján · `b2-3865` | Por ubicar | — |
| [#1299](https://github.com/Rolilink/open-pty/issues/1299) | Barriada Cruz de Oro | Arraiján · `b2-3866` | [n4410789807](https://www.openstreetmap.org/node/4410789807) | — |
| [#1300](https://github.com/Rolilink/open-pty/issues/1300) | Barriada La Libertad | Arraiján · `b2-3867` | [w623562616](https://www.openstreetmap.org/way/623562616) | — |
| [#1301](https://github.com/Rolilink/open-pty/issues/1301) | Barriada La Paz | Arraiján · `b2-3868` | [gn12241950](https://www.geonames.org/12241950/) | [w623562627](https://www.openstreetmap.org/way/623562627) · 0 m |
| [#1302](https://github.com/Rolilink/open-pty/issues/1302) | Barriada Las Nubes | Arraiján · `b2-3869` | [n4410737110](https://www.openstreetmap.org/node/4410737110) | — |
| [#1303](https://github.com/Rolilink/open-pty/issues/1303) | Barriada Las Sardinas | Arraiján · `b2-3870` | [gn3706211](https://www.geonames.org/3706211/) · variante | — |
| [#1304](https://github.com/Rolilink/open-pty/issues/1304) | Barriada Las Vegas | Arraiján · `b2-3871` | Por ubicar | — |
| [#1305](https://github.com/Rolilink/open-pty/issues/1305) | Barriada Loma del Río | Arraiján · `b2-3872` | [n7802074515](https://www.openstreetmap.org/node/7802074515) | — |
| [#1306](https://github.com/Rolilink/open-pty/issues/1306) | Barriada Los Pinos | Arraiján · `b2-3873` | Por ubicar | — |
| [#1307](https://github.com/Rolilink/open-pty/issues/1307) | Barriada Thatcher | Arraiján · `b2-3874` | Por ubicar | — |
| [#1308](https://github.com/Rolilink/open-pty/issues/1308) | Barriada Valle del Sol | Arraiján · `b2-3875` | [gn12242724](https://www.geonames.org/12242724/) · variante | — |
| [#1309](https://github.com/Rolilink/open-pty/issues/1309) | Barrio Paso Real | Arraiján · `b2-3876` | Por ubicar | — |
| [#1310](https://github.com/Rolilink/open-pty/issues/1310) | Barrio San Nicolás | Arraiján · `b2-3877` | Por ubicar | — |
| [#1311](https://github.com/Rolilink/open-pty/issues/1311) | Barrio Talamanca | Arraiján · `b2-3878` | Por ubicar | — |
| [#1312](https://github.com/Rolilink/open-pty/issues/1312) | Boo Yala | Arraiján · `b2-3879` | Por ubicar | — |
| [#1313](https://github.com/Rolilink/open-pty/issues/1313) | Boo Yala Chiquito | Arraiján · `b2-3880` | Por ubicar | — |
| [#1314](https://github.com/Rolilink/open-pty/issues/1314) | Castillo de Oro | Arraiján · `b2-3881` | Por ubicar | — |
| [#1315](https://github.com/Rolilink/open-pty/issues/1315) | Cuatro Torres | Arraiján · `b2-3882` | Por ubicar | — |
| [#1316](https://github.com/Rolilink/open-pty/issues/1316) | El Cerrito o Los Cerritos | Arraiján · `b2-3885` | Por ubicar | — |
| [#1317](https://github.com/Rolilink/open-pty/issues/1317) | El Tecal | Arraiján · `b2-3886` | [gn12242725](https://www.geonames.org/12242725/) | — |
| [#1318](https://github.com/Rolilink/open-pty/issues/1318) | El Valle de Las Rosas | Arraiján · `b2-3887` | Por ubicar | — |
| [#1319](https://github.com/Rolilink/open-pty/issues/1319) | Huerto del Edén | Arraiján · `b2-3888` | Por ubicar | — |
| [#1320](https://github.com/Rolilink/open-pty/issues/1320) | La Cascada | Arraiján · `b2-3889` | [gn12241948](https://www.geonames.org/12241948/) | — |
| [#1321](https://github.com/Rolilink/open-pty/issues/1321) | La Polvareda | Arraiján · `b2-3890` | [n4410707962](https://www.openstreetmap.org/node/4410707962) | [w623840426](https://www.openstreetmap.org/way/623840426) · 38 m |
| [#1322](https://github.com/Rolilink/open-pty/issues/1322) | La Veranera | Arraiján · `b2-3891` | Por ubicar | — |
| [#1323](https://github.com/Rolilink/open-pty/issues/1323) | Los Laureles | Arraiján · `b2-3892` | Por ubicar | — |
| [#1324](https://github.com/Rolilink/open-pty/issues/1324) | Peña Blanca | Arraiján · `b2-3893` | Por ubicar | — |
| [#1325](https://github.com/Rolilink/open-pty/issues/1325) | Residencial La Arboleda | Arraiján · `b2-3894` | Por ubicar | — |
| [#1326](https://github.com/Rolilink/open-pty/issues/1326) | San Agustín (parte) | Arraiján · `b2-3895` | [gn3701584](https://www.geonames.org/3701584/) | [w624098863](https://www.openstreetmap.org/way/624098863) · 151 m |
| [#1327](https://github.com/Rolilink/open-pty/issues/1327) | Urbanización La Hacienda | Arraiján · `b2-3896` | Por ubicar | — |
| [#1328](https://github.com/Rolilink/open-pty/issues/1328) | Urbanización Los Cortijos | Arraiján · `b2-3897` | Por ubicar | — |
| [#1329](https://github.com/Rolilink/open-pty/issues/1329) | Burunga (parte) | Burunga · `b2-3901` | [n11806783081](https://www.openstreetmap.org/node/11806783081) | — |
| [#1330](https://github.com/Rolilink/open-pty/issues/1330) | Cáceres | Cáceres · `b2-3905` | [gn3713535](https://www.geonames.org/3713535/) | [w877636303](https://www.openstreetmap.org/way/877636303) · 47 m |
| [#1331](https://github.com/Rolilink/open-pty/issues/1331) | Urbanización La Lomita | Cáceres · `b2-3906` | Por ubicar | — |
| [#1332](https://github.com/Rolilink/open-pty/issues/1332) | Villas El Carrizal | Cáceres · `b2-3907` | Por ubicar | — |
| [#1333](https://github.com/Rolilink/open-pty/issues/1333) | 11 de Octubre | El Llano u 11 de Octubre · `b2-3911` | [n4410737111](https://www.openstreetmap.org/node/4410737111) | — |
| [#1334](https://github.com/Rolilink/open-pty/issues/1334) | Barriada Aires del Llano | El Llano u 11 de Octubre · `b2-3912` | Por ubicar | — |
| [#1335](https://github.com/Rolilink/open-pty/issues/1335) | El Llano | El Llano u 11 de Octubre · `b2-3913` | [gn11398377](https://www.geonames.org/11398377/) | [w443640464](https://www.openstreetmap.org/way/443640464) · 109 m |
| [#1336](https://github.com/Rolilink/open-pty/issues/1336) | La Cantera | El Llano u 11 de Octubre · `b2-3914` | [n4410770309](https://www.openstreetmap.org/node/4410770309) | — |
| [#1337](https://github.com/Rolilink/open-pty/issues/1337) | Las Acacias | El Llano u 11 de Octubre · `b2-3915` | Por ubicar | — |
| [#1338](https://github.com/Rolilink/open-pty/issues/1338) | Puerta de Los Ángeles | El Llano u 11 de Octubre · `b2-3916` | Por ubicar | — |
| [#1339](https://github.com/Rolilink/open-pty/issues/1339) | Residencial Aires de Las Acacias | El Llano u 11 de Octubre · `b2-3917` | Por ubicar | — |
| [#1340](https://github.com/Rolilink/open-pty/issues/1340) | Urbanización Valle del Níspero | El Llano u 11 de Octubre · `b2-3918` | Por ubicar | — |
| [#1341](https://github.com/Rolilink/open-pty/issues/1341) | Vista Bella | El Llano u 11 de Octubre · `b2-3919` | [gn12241936](https://www.geonames.org/12241936/) | [w443637528](https://www.openstreetmap.org/way/443637528) · 147 m |
| [#1342](https://github.com/Rolilink/open-pty/issues/1342) | Vista Bella Village | El Llano u 11 de Octubre · `b2-3920` | Por ubicar | — |
| [#1343](https://github.com/Rolilink/open-pty/issues/1343) | Cantón de Cáceres | Las Colinas de Cáceres · `b2-3924` | Por ubicar | — |
| [#1344](https://github.com/Rolilink/open-pty/issues/1344) | Cáceres Hill | Las Colinas de Cáceres · `b2-3925` | Por ubicar | — |
| [#1345](https://github.com/Rolilink/open-pty/issues/1345) | Las Colinas de Cáceres | Las Colinas de Cáceres · `b2-3926` | [n4410785309](https://www.openstreetmap.org/node/4410785309) | — |
| [#1346](https://github.com/Rolilink/open-pty/issues/1346) | Tucan Country Club And Resort | Rodman · `b2-3930` | Por ubicar | — |
| [#1560](https://github.com/Rolilink/open-pty/issues/1560) | Cerro Cabra No.2 | Cerro Cabra No.2 · `p3-west-17` | Por ubicar | — |
| [#1561](https://github.com/Rolilink/open-pty/issues/1561) | El Valle de La Mina (parte) | El Valle de La Mina · `p3-west-20` | Por ubicar | — |
| [#1562](https://github.com/Rolilink/open-pty/issues/1562) | Finca Sangrilla | Finca Sangrilla · `p3-west-21` | Por ubicar | — |
| [#1563](https://github.com/Rolilink/open-pty/issues/1563) | Finca Villa Villa | Finca Villa Villa · `p3-west-22` | Por ubicar | — |
| [#1564](https://github.com/Rolilink/open-pty/issues/1564) | La Mina (parte) | La Mina · `p3-west-23` | Por ubicar | — |
| [#1565](https://github.com/Rolilink/open-pty/issues/1565) | Loma de Piedra | Loma de Piedra · `p3-west-25` | [n4410781965](https://www.openstreetmap.org/node/4410781965) | [w623840459](https://www.openstreetmap.org/way/623840459) · 150 m |
| [#1566](https://github.com/Rolilink/open-pty/issues/1566) | Monte Claro (parte) | Monte Claro · `p3-west-26` | Por ubicar | — |
| [#1567](https://github.com/Rolilink/open-pty/issues/1567) | Quebrada Rica | Quebrada Rica · `p3-west-27` | [gn12241938](https://www.geonames.org/12241938/) | — |
| [#1568](https://github.com/Rolilink/open-pty/issues/1568) | Vista Al Mar | Vista Al Mar · `p3-west-29` | Por ubicar | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 574 | `height` 6 · `levels` 156 · `facade` 0 · `roof` 1 · `roof_detail` 0 |
| Volúmenes parciales | `part` | 1 | `height` 0 · `levels` 1 · `facade` 0 · `roof` 0 |
| Vías | `road` | 1,152 | `width` 0 · `paving` 150 · `lanes` 101 · `pedestrian` 2 · `pedestrian_width` 0 · `bicycle` 20 · `lighting` 0 · `directions` 194 · `width_paving_lanes` 0 · `none` 985 · `partial_view` 9 · `held_view` 4 |
| Ramales | `ramp` | 82 | `width` 0 · `paving` 47 · `lanes` 22 · `directions` 80 · `vertical` 9 |
| Recorridos a pie | `walk` | 49 | `width` 0 · `paving` 4 · `accessible` 0 · `lighting` 0 |
| Escaleras | `stairs` | 15 | `width` 0 · `accessible` 0 · `paving` 3 · `protection` 3 · `vertical` 5 |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 49 | `vertical` 49 · `width` 0 · `lighting` 0 · `protection` 1 · `partial_view` 4 |
| Túneles | `tunnel` | 27 | `vertical` 27 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 0 | Sin registros |
| Señales luminosas | `signal` | 1 | `signal` 1 · `accessible` 0 · `lighting` 0 |
| Transporte público | `transit` | 20 | `transport` 18 · `accessible` 0 · `lighting` 0 |
| Parques y deporte | `park-sport` | 28 | `park` 28 · `accessible` 0 · `lighting` 2 |
| Vegetación | `vegetation` | 132 | `green` 101 · `trees` 1 |
| Red hídrica | `water` | 136 | `drain` 85 · `width` 0 · `vertical` 21 |
| Industria | `industry` | 22 | `roof` 0 · `height` 2 · `levels` 2 · `construction` 1 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 184 unidades con posibles cubiertas, 3 que requieren un recorrido de borde, 1 para revisar el uso de suelo y 1 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
