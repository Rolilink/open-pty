[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#138](https://github.com/Rolilink/open-pty/issues/138) → [#175](https://github.com/Rolilink/open-pty/issues/175)

# Caimitillo

Panamá · [r11479836](https://www.openstreetmap.org/relation/11479836) v16 · 17 barrios urbanos y 53 lugares adicionales · 33 de 70 con pista de ubicación

[2,739 puntos](objects.csv) · [144 manzanas](blocks.csv) · [1,817 trazas](streets.csv) · [29 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#175`. En el archivo descomprimido entra en `areas/138/175/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Caimitillo](../maps/districts/175.webp)

Según el INEC hay 9,934 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 700 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Trace the shoreline of Lago Alajuela and the road to Nuevo Caimitillo. Distinguish seasonal water and forest edges. Flag areas beyond the modeled terrain.

### Secuencia

Flag the northern terrain coverage gap first and keep missing elevations null. Trace the Nuevo Caimitillo road through both bridge approaches, separating deck, banks and drainage. At Puerto Corotu, use the January 2024 views for the landing context and keep the observed waterline dated. Retain mapped quarry and park boundaries while holding their visual details.

### Revisión independiente

Frame 28 shows markings beyond the near rails, but their position relative to the deck end is uncertain. Frames 29–31 cover one day at Puerto Corotu. Keep seasonal levels unresolved and preserve nulls outside the display grid.

### A pie de calle

Overhead utilities recur in these views, while street edges differ. Manantial has curbs interrupted by yard approaches, the unnamed residential junction has a paved apron and a separate corner drainage clue, and the track sample has a grassy gap beside an unsealed parallel strip. Limit curb and driveway variation to matched frontages. Verify both ends of the unnamed lines from within them.

### Límites y casos especiales

NORTH01 had no Cantera Norte photo. EDGE01 adds the western roadside edge. Both plans crop the quarry polygon, leaving the full perimeter and working limits unverified.

### Primeras tareas verificables

- [ ] Audit the two shared path and stream nodes in cells (138, -275) and (143, -273). Trace the path to both banks at each node and require evidence of ford, bridge or interruption before allowing traversal. [w1071163579](https://www.openstreetmap.org/way/1071163579) · [w1079894926](https://www.openstreetmap.org/way/1079894926)
- [ ] Audit the mapped feature associated by name with Urbanización San Lorenzo for residential route continuity. Record highway tags, shared nodes, ends and any explicit sidewalk or access tags on connected ways. Leave barrio extent and untagged pedestrian links unresolved. [w834481569](https://www.openstreetmap.org/way/834481569)
- [ ] Use the Empedrado Colonial point in cell (-23, -364) as a northern terrain coverage probe. Report valid versus missing samples around the point and the nearest valid grid edge. Accept no zero-filled samples or mesh faces spanning missing data. Keep DSM values distinct from ground estimates. [n7573314711](https://www.openstreetmap.org/node/7573314711)
- [ ] Audit Lago Alajuela's mapped reservoir shoreline in paired cross-sections. Record coverage and grade continuity on both banks, keep one continuous water surface across tile seams, and hold a fixed seasonal waterline or elevation until supported by dated evidence. [r1236001](https://www.openstreetmap.org/relation/1236001)

### Continuidad entre equipos

- **Change of work area along the same way** · 73 · `Sw1493378004-3` · [#173](https://github.com/Rolilink/open-pty/issues/173), [#175](https://github.com/Rolilink/open-pty/issues/175). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 73 · `Tn11694981140` · [#174](https://github.com/Rolilink/open-pty/issues/174), [#175](https://github.com/Rolilink/open-pty/issues/175). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 65 · `J1026979129` · [#158](https://github.com/Rolilink/open-pty/issues/158), [#175](https://github.com/Rolilink/open-pty/issues/175). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 14 · `LX02472` · [#173](https://github.com/Rolilink/open-pty/issues/173), [#175](https://github.com/Rolilink/open-pty/issues/175). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J1026979129
~~~

## Parques y vegetación

Hay 19 entradas municipales de 2022 para este corregimiento. La comparación se hizo por nombre. Revisa la fecha, accesos y límites en fuentes actuales. Las jornadas de plantación orientan la selección de especies. Confirma el estado actual de cada ejemplar por separado.

[Inventario de parques y jornadas de plantación](GREEN.md) · [Dirección de Gestión Ambiental](https://www.datosabiertos.gob.pa/dataset/alcaldia-de-panama-mupa-direccion-de-gestion-ambiental) · CC0

~~~sh
python3 field.py park 175 --all
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#634](https://github.com/Rolilink/open-pty/issues/634) | Barriada Los Pinos | Caimitillo Centro · `b2-3271` | [n7789753211](https://www.openstreetmap.org/node/7789753211) | [w622468068](https://www.openstreetmap.org/way/622468068) · 45 m |
| [#635](https://github.com/Rolilink/open-pty/issues/635) | Caimitillo | Caimitillo Centro · `b2-3272` | [n6281079600](https://www.openstreetmap.org/node/6281079600) | [w365764309](https://www.openstreetmap.org/way/365764309) · 192 m |
| [#636](https://github.com/Rolilink/open-pty/issues/636) | Caimitillo Centro | Caimitillo Centro · `b2-3273` | [gn10180026](https://www.geonames.org/10180026/) | [w592536698](https://www.openstreetmap.org/way/592536698) · 20 m |
| [#637](https://github.com/Rolilink/open-pty/issues/637) | El Laguito | Caimitillo Centro · `b2-3274` | Por ubicar | — |
| [#638](https://github.com/Rolilink/open-pty/issues/638) | Guarumal | Caimitillo Centro · `b2-3275` | [n7792742699](https://www.openstreetmap.org/node/7792742699) | — |
| [#639](https://github.com/Rolilink/open-pty/issues/639) | Los Bendecidos | Caimitillo Centro · `b2-3276` | Por ubicar | — |
| [#640](https://github.com/Rolilink/open-pty/issues/640) | Nuevo Jerusalén | Caimitillo Centro · `b2-3277` | Por ubicar | — |
| [#641](https://github.com/Rolilink/open-pty/issues/641) | Nuevo México No.1 | Caimitillo Centro · `b2-3278` | Por ubicar | — |
| [#642](https://github.com/Rolilink/open-pty/issues/642) | Nuevo México No.2 | Caimitillo Centro · `b2-3279` | Por ubicar | — |
| [#643](https://github.com/Rolilink/open-pty/issues/643) | San Antonio | Caimitillo Centro · `b2-3280` | [n7789753212](https://www.openstreetmap.org/node/7789753212) | — |
| [#644](https://github.com/Rolilink/open-pty/issues/644) | Villa Ecológica | Caimitillo Centro · `b2-3281` | Por ubicar | — |
| [#645](https://github.com/Rolilink/open-pty/issues/645) | Altos de Las Cumbres | Ciudad El Amanecer · `b2-3284` | Por ubicar | — |
| [#646](https://github.com/Rolilink/open-pty/issues/646) | Ciudad El Amanecer | Ciudad El Amanecer · `b2-3285` | [gn12245817](https://www.geonames.org/12245817/) | [w622471857](https://www.openstreetmap.org/way/622471857) · 178 m |
| [#647](https://github.com/Rolilink/open-pty/issues/647) | Las Praderas de San Lorenzo | Las Praderas de San Lorenzo · `b2-3289` | [gn12245818](https://www.geonames.org/12245818/) | — |
| [#648](https://github.com/Rolilink/open-pty/issues/648) | Urbanización San Lorenzo | Urbanización San Lorenzo · `b2-3293` | [w834481569](https://www.openstreetmap.org/way/834481569) | — |
| [#649](https://github.com/Rolilink/open-pty/issues/649) | Cumbre Azul | Cumbre Azul · `b2-3297` | Por ubicar | — |
| [#650](https://github.com/Rolilink/open-pty/issues/650) | Villas de Cumbre Azul | Cumbre Azul · `b2-3298` | Por ubicar | — |
| [#1401](https://github.com/Rolilink/open-pty/issues/1401) | Agua Fría | Agua Fría · `p3-east-785` | Por ubicar | — |
| [#1402](https://github.com/Rolilink/open-pty/issues/1402) | Altos de Cerro Azul (parte) | Altos de Cerro Azul · `p3-east-786` | Por ubicar | — |
| [#1403](https://github.com/Rolilink/open-pty/issues/1403) | Altos de La Albina | Altos de La Albina · `p3-east-787` | Por ubicar | — |
| [#1404](https://github.com/Rolilink/open-pty/issues/1404) | Altos de Utivé (parte) | Altos de Utivé · `p3-east-788` | Por ubicar | — |
| [#1405](https://github.com/Rolilink/open-pty/issues/1405) | Altos del Vigía | Altos del Vigía · `p3-east-789` | [gn12275565](https://www.geonames.org/12275565/) | — |
| [#1406](https://github.com/Rolilink/open-pty/issues/1406) | Ancore Purú | Ancore Purú · `p3-east-790` | Por ubicar | — |
| [#1407](https://github.com/Rolilink/open-pty/issues/1407) | Boquerón Abajo (parte) | Boquerón Abajo · `p3-east-791` | Por ubicar | — |
| [#1408](https://github.com/Rolilink/open-pty/issues/1408) | Cabecera de Quebrada Tranquilla | Cabecera de Quebrada Tranquilla · `p3-east-792` | Por ubicar | — |
| [#1409](https://github.com/Rolilink/open-pty/issues/1409) | Cabecera de Río Piedra | Cabecera de Río Piedra · `p3-east-793` | Por ubicar | — |
| [#1410](https://github.com/Rolilink/open-pty/issues/1410) | Calle del Idaan | Calle del Idaan · `p3-east-795` | Por ubicar | — |
| [#1411](https://github.com/Rolilink/open-pty/issues/1411) | Calle del Idaan No.2 | Calle del Idaan No.2 · `p3-east-796` | Por ubicar | — |
| [#1412](https://github.com/Rolilink/open-pty/issues/1412) | Calzada Larga | Calzada Larga · `p3-east-797` | [n7792737336](https://www.openstreetmap.org/node/7792737336) | [w834824158](https://www.openstreetmap.org/way/834824158) · 177 m |
| [#1413](https://github.com/Rolilink/open-pty/issues/1413) | Candelaria Arriba | Candelaria Arriba · `p3-east-798` | Por ubicar | — |
| [#1414](https://github.com/Rolilink/open-pty/issues/1414) | Cerro Bachiche (parte) | Cerro Bachiche · `p3-east-799` | Por ubicar | — |
| [#1415](https://github.com/Rolilink/open-pty/issues/1415) | Comunidad Emberá o Dos Sesenta | Comunidad Emberá o Dos Sesenta · `p3-east-801` | [gn12247865](https://www.geonames.org/12247865/) · variante | — |
| [#1416](https://github.com/Rolilink/open-pty/issues/1416) | El Pantanal | El Pantanal · `p3-east-803` | [gn12247950](https://www.geonames.org/12247950/) | — |
| [#1417](https://github.com/Rolilink/open-pty/issues/1417) | El Triángulo o El Piñal (parte) | El Triángulo o El Piñal · `p3-east-804` | Por ubicar | — |
| [#1418](https://github.com/Rolilink/open-pty/issues/1418) | Emberá Purú | Emberá Purú · `p3-east-805` | [gn13449662](https://www.geonames.org/13449662/) | — |
| [#1419](https://github.com/Rolilink/open-pty/issues/1419) | Filo de Mamey | Filo de Mamey · `p3-east-806` | [gn12275537](https://www.geonames.org/12275537/) | — |
| [#1420](https://github.com/Rolilink/open-pty/issues/1420) | La Bonga Ó 260 | La Bonga Ó 260 · `p3-east-807` | Por ubicar | — |
| [#1421](https://github.com/Rolilink/open-pty/issues/1421) | La Laguna o El Tecal (parte) | La Laguna o El Tecal · `p3-east-808` | Por ubicar | — |
| [#1422](https://github.com/Rolilink/open-pty/issues/1422) | La Palmita | La Palmita · `p3-east-809` | Por ubicar | — |
| [#1423](https://github.com/Rolilink/open-pty/issues/1423) | La Policía | La Policía · `p3-east-810` | [gn12250113](https://www.geonames.org/12250113/) | — |
| [#1424](https://github.com/Rolilink/open-pty/issues/1424) | La Puente | La Puente · `p3-east-813` | Por ubicar | — |
| [#1425](https://github.com/Rolilink/open-pty/issues/1425) | La Puente Arriba | La Puente Arriba · `p3-east-814` | [gn12247952](https://www.geonames.org/12247952/) | — |
| [#1426](https://github.com/Rolilink/open-pty/issues/1426) | La Reforma | La Reforma · `p3-east-815` | [gn12247938](https://www.geonames.org/12247938/) | — |
| [#1427](https://github.com/Rolilink/open-pty/issues/1427) | La Venta | La Venta · `p3-east-816` | [gn3705994](https://www.geonames.org/3705994/) | — |
| [#1428](https://github.com/Rolilink/open-pty/issues/1428) | Las Albinas | Las Albinas · `p3-east-817` | [n7792737301](https://www.openstreetmap.org/node/7792737301) | — |
| [#1429](https://github.com/Rolilink/open-pty/issues/1429) | Llano Bonito | Llano Bonito · `p3-east-819` | [gn12247937](https://www.geonames.org/12247937/) | [w720573290](https://www.openstreetmap.org/way/720573290) · 59 m |
| [#1430](https://github.com/Rolilink/open-pty/issues/1430) | Los Portales | Los Portales · `p3-east-820` | Por ubicar | — |
| [#1431](https://github.com/Rolilink/open-pty/issues/1431) | Mauro o Santa Librada | Mauro o Santa Librada · `p3-east-821` | Por ubicar | — |
| [#1432](https://github.com/Rolilink/open-pty/issues/1432) | Nuevo Caimitillo | Nuevo Caimitillo · `p3-east-822` | [n6281079599](https://www.openstreetmap.org/node/6281079599) | [w1257885953](https://www.openstreetmap.org/way/1257885953) · 95 m |
| [#1433](https://github.com/Rolilink/open-pty/issues/1433) | Paraná Purú o Pueblo Maquenque | Paraná Purú o Pueblo Maquenque · `p3-east-823` | [gn12247942](https://www.geonames.org/12247942/) · variante | — |
| [#1434](https://github.com/Rolilink/open-pty/issues/1434) | Peluca | Peluca · `p3-east-824` | Por ubicar | — |
| [#1435](https://github.com/Rolilink/open-pty/issues/1435) | Piñal del Río | Piñal del Río · `p3-east-825` | Por ubicar | — |
| [#1436](https://github.com/Rolilink/open-pty/issues/1436) | Purú Biakirú o Pueblo Bonito | Purú Biakirú o Pueblo Bonito · `p3-east-826` | Por ubicar | — |
| [#1437](https://github.com/Rolilink/open-pty/issues/1437) | Quebrada Ancha No.2 | Quebrada Ancha No.2 · `p3-east-827` | Por ubicar | — |
| [#1438](https://github.com/Rolilink/open-pty/issues/1438) | Quebrada Benítez | Quebrada Benítez · `p3-east-828` | [gn3702283](https://www.geonames.org/3702283/) | — |
| [#1439](https://github.com/Rolilink/open-pty/issues/1439) | Quebrada Cucharita | Quebrada Cucharita · `p3-east-829` | Por ubicar | — |
| [#1440](https://github.com/Rolilink/open-pty/issues/1440) | Quebrada Cándido | Quebrada Cándido · `p3-east-830` | [gn12250114](https://www.geonames.org/12250114/) | — |
| [#1441](https://github.com/Rolilink/open-pty/issues/1441) | Quebrada Fea | Quebrada Fea · `p3-east-831` | [gn12247864](https://www.geonames.org/12247864/) | — |
| [#1442](https://github.com/Rolilink/open-pty/issues/1442) | Quebrada Mono Congo | Quebrada Mono Congo · `p3-east-832` | Por ubicar | — |
| [#1443](https://github.com/Rolilink/open-pty/issues/1443) | Quebrada oscura | Quebrada oscura · `p3-east-833` | [gn3702157](https://www.geonames.org/3702157/) | — |
| [#1444](https://github.com/Rolilink/open-pty/issues/1444) | Quebrada Peña Blanca | Quebrada Peña Blanca · `p3-east-834` | [gn12247860](https://www.geonames.org/12247860/) | — |
| [#1445](https://github.com/Rolilink/open-pty/issues/1445) | Quebrada San Antonio | Quebrada San Antonio · `p3-east-835` | Por ubicar | — |
| [#1446](https://github.com/Rolilink/open-pty/issues/1446) | Quebrada San Francisco | Quebrada San Francisco · `p3-east-836` | [gn3702138](https://www.geonames.org/3702138/) | — |
| [#1447](https://github.com/Rolilink/open-pty/issues/1447) | Quebrada Tranquilla | Quebrada Tranquilla · `p3-east-837` | [gn3702129](https://www.geonames.org/3702129/) | — |
| [#1448](https://github.com/Rolilink/open-pty/issues/1448) | Río Indio | Río Indio · `p3-east-838` | [w833609332](https://www.openstreetmap.org/way/833609332) | — |
| [#1449](https://github.com/Rolilink/open-pty/issues/1449) | San Cristóbal | San Cristóbal · `p3-east-839` | [gn10180064](https://www.geonames.org/10180064/) | — |
| [#1450](https://github.com/Rolilink/open-pty/issues/1450) | San Juan de Pequení | San Juan de Pequení · `p3-east-840` | [gn10180061](https://www.geonames.org/10180061/) | — |
| [#1451](https://github.com/Rolilink/open-pty/issues/1451) | Santa Librada (parte) | Santa Librada · `p3-east-841` | [gn13449655](https://www.geonames.org/13449655/) | — |
| [#1452](https://github.com/Rolilink/open-pty/issues/1452) | Tusipono | Tusipono · `p3-east-842` | [gn12247943](https://www.geonames.org/12247943/) | — |
| [#1453](https://github.com/Rolilink/open-pty/issues/1453) | Victoriano Lorenzo | Victoriano Lorenzo · `p3-east-844` | [gn10180003](https://www.geonames.org/10180003/) | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 700 | `height` 0 · `levels` 15 · `facade` 0 · `roof` 0 · `roof_detail` 0 |
| Volúmenes parciales | `part` | 0 | Sin registros |
| Vías | `road` | 840 | `width` 0 · `paving` 37 · `lanes` 3 · `pedestrian` 1 · `pedestrian_width` 0 · `bicycle` 0 · `lighting` 0 · `directions` 82 · `width_paving_lanes` 0 · `none` 803 · `partial_view` 7 · `held_view` 3 |
| Ramales | `ramp` | 0 | Sin registros |
| Recorridos a pie | `walk` | 35 | `width` 0 · `paving` 0 · `accessible` 0 · `lighting` 0 |
| Escaleras | `stairs` | 0 | Sin registros |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 14 | `vertical` 12 · `width` 0 · `lighting` 0 · `protection` 0 · `partial_view` 1 |
| Túneles | `tunnel` | 6 | `vertical` 6 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 1 | `crossing` 1 · `signal` 0 · `accessible` 0 · `lighting` 0 |
| Señales luminosas | `signal` | 0 | Sin registros |
| Transporte público | `transit` | 1 | `transport` 0 · `accessible` 0 · `lighting` 0 |
| Parques y deporte | `park-sport` | 13 | `park` 13 · `accessible` 0 · `lighting` 0 |
| Vegetación | `vegetation` | 13 | `green` 12 · `trees` 0 |
| Red hídrica | `water` | 969 | `drain` 965 · `width` 0 · `vertical` 6 |
| Industria | `industry` | 8 | `roof` 0 · `height` 0 · `levels` 0 · `construction` 0 · `held_view` 1 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 109 unidades con posibles cubiertas, 34 que requieren un recorrido de borde, 1 para revisar el uso de suelo y 0 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
