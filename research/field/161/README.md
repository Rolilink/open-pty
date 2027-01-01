[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#136](https://github.com/Rolilink/open-pty/issues/136) → [#161](https://github.com/Rolilink/open-pty/issues/161)

# Las Garzas

Panamá · [r11378525](https://www.openstreetmap.org/relation/11378525) v5 · 48 barrios urbanos y 13 lugares adicionales · 23 de 61 con pista de ubicación

[2,139 puntos](objects.csv) · [241 manzanas](blocks.csv) · [1,256 trazas](streets.csv) · [24 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#161`. En el archivo descomprimido entra en `areas/136/161/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Las Garzas](../maps/districts/161.webp)

Según el INEC hay 12,841 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 470 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Trace the Pan-American approach, Río Chico and outer subdivisions. Check wetlands and any road or river crossing at the model edge.

### Secuencia

Start with Panamericana carriageways, mapped footways and crossing nodes, then test whether the retail service approach actually connects. Keep planting observations local to the photographed streets. Review residential endpoints and drainage before grading. Preserve protected-area limits and tagged bridge separation, and use the pinned surface model only as relief context while site identity, water levels and engineered grades remain unresolved.

### Revisión independiente

Frames 54–56 place the cameras 125–135 m from the retail center. The rays give bearings to the target and cannot identify a façade. Frames 57–59 span 2024–2025 and leave the canopy's association with the platform unresolved.

### A pie de calle

Planted strips recur on the broad approach roads. The wall-side verge and small trees in the first pair differ from the arterial's open shoulder and overhead utilities and from the outer grid's grass strips and intermittent paved edges. Apply cues only to confirmed approaches. Verify connector mouths, curb returns, walking gaps and stop access before assigning station details.

### Primeras tareas verificables

- [ ] Check both marked uncontrolled crossing nodes against footway endpoints and the one-way trunk link. Accept a walking route only where mapped links span each carriageway and any ramp encountered. Hold refuge, ramp and marking details pending a matched curbside view. [n9977600975](https://www.openstreetmap.org/node/9977600975) · [n9977600981](https://www.openstreetmap.org/node/9977600981) · [w1089183845](https://www.openstreetmap.org/way/1089183845)
- [ ] Audit the shared river node on the unpaved residential way. Preserve the mapped approach and verify routing creates no cross-river connection from that node alone. Hold ford, bridge and bank grading until both approaches and the riverbed are visible. [w1031004768](https://www.openstreetmap.org/way/1031004768) · [w603137813](https://www.openstreetmap.org/way/603137813)
- [ ] Check both layer -1 canal culverts against the mapped track. Accept if canal continuity survives under both plan intersections and the track acquires no junction with the drainage lines. Hold mouths, invert heights and track grade pending views of both sides. [w1277635668](https://www.openstreetmap.org/way/1277635668) · [w1277635671](https://www.openstreetmap.org/way/1277635671) · [w631884066](https://www.openstreetmap.org/way/631884066)
- [ ] Compare the tagged mangrove polygons and Río Viejo water relation with the pinned display terrain at the model edge. Check adjacent tile seams for raised water or broken banks. Keep water and mangrove masks distinct and hold grade edits until bank and water references resolve the surface returns. [w1279219667](https://www.openstreetmap.org/way/1279219667) · [w1279217016](https://www.openstreetmap.org/way/1279217016) · [r10853024](https://www.openstreetmap.org/relation/10853024)

### Continuidad entre equipos

- **Change of work area along the same way** · 4 · `Sw1454375273-3` · [#159](https://github.com/Rolilink/open-pty/issues/159), [#161](https://github.com/Rolilink/open-pty/issues/161). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 12 · `Tr9486459` · [#139](https://github.com/Rolilink/open-pty/issues/139), [#141](https://github.com/Rolilink/open-pty/issues/141), [#146](https://github.com/Rolilink/open-pty/issues/146), [#148](https://github.com/Rolilink/open-pty/issues/148), [#149](https://github.com/Rolilink/open-pty/issues/149), [#150](https://github.com/Rolilink/open-pty/issues/150), [#151](https://github.com/Rolilink/open-pty/issues/151), [#161](https://github.com/Rolilink/open-pty/issues/161). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 7 · `J13337935448` · [#159](https://github.com/Rolilink/open-pty/issues/159), [#161](https://github.com/Rolilink/open-pty/issues/161). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 2 · `LX06586` · [#159](https://github.com/Rolilink/open-pty/issues/159), [#161](https://github.com/Rolilink/open-pty/issues/161). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J13337935448
~~~

## Parques y vegetación

Hay 5 entradas municipales de 2022 para este corregimiento. La comparación se hizo por nombre. Revisa la fecha, accesos y límites en fuentes actuales. Las jornadas de plantación orientan la selección de especies. Confirma el estado actual de cada ejemplar por separado.

[Inventario de parques y jornadas de plantación](GREEN.md) · [Dirección de Gestión Ambiental](https://www.datosabiertos.gob.pa/dataset/alcaldia-de-panama-mupa-direccion-de-gestion-ambiental) · CC0

~~~sh
python3 field.py park 161 --all
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#1181](https://github.com/Rolilink/open-pty/issues/1181) | Barriada 4 de Noviembre | Barriada Mireya · `b2-3304` | Por ubicar | — |
| [#1182](https://github.com/Rolilink/open-pty/issues/1182) | Barriada 8 de Diciembre | Barriada Mireya · `b2-3305` | [gn12280079](https://www.geonames.org/12280079/) | — |
| [#1183](https://github.com/Rolilink/open-pty/issues/1183) | Barriada Arnulfo Escalona | Barriada Mireya · `b2-3306` | [gn12280078](https://www.geonames.org/12280078/) | [w246045488](https://www.openstreetmap.org/way/246045488) · 1 m |
| [#1184](https://github.com/Rolilink/open-pty/issues/1184) | Barriada Balbina | Barriada Mireya · `b2-3307` | Por ubicar | — |
| [#1185](https://github.com/Rolilink/open-pty/issues/1185) | Barriada Brisas del Río | Barriada Mireya · `b2-3308` | [gn12280080](https://www.geonames.org/12280080/) | — |
| [#1186](https://github.com/Rolilink/open-pty/issues/1186) | Barriada El Nazareno | Barriada Mireya · `b2-3309` | [gn12280077](https://www.geonames.org/12280077/) | — |
| [#1187](https://github.com/Rolilink/open-pty/issues/1187) | Barriada Hugo Espadafora | Barriada Mireya · `b2-3310` | Por ubicar | — |
| [#1188](https://github.com/Rolilink/open-pty/issues/1188) | Barriada La Virgen de La Candelaria | Barriada Mireya · `b2-3311` | Por ubicar | — |
| [#1189](https://github.com/Rolilink/open-pty/issues/1189) | Barriada Mireya | Barriada Mireya · `b2-3312` | [n7779694043](https://www.openstreetmap.org/node/7779694043) | — |
| [#1190](https://github.com/Rolilink/open-pty/issues/1190) | Brisas de Israel | Barriada Mireya · `b2-3313` | Por ubicar | — |
| [#1191](https://github.com/Rolilink/open-pty/issues/1191) | Ciudad de Dios | Barriada Mireya · `b2-3314` | Por ubicar | — |
| [#1192](https://github.com/Rolilink/open-pty/issues/1192) | Nuevo Renacimiento | Barriada Mireya · `b2-3315` | Por ubicar | — |
| [#1193](https://github.com/Rolilink/open-pty/issues/1193) | Pacora Gardens | Barriada Mireya · `b2-3316` | [w833387106](https://www.openstreetmap.org/way/833387106) | — |
| [#1194](https://github.com/Rolilink/open-pty/issues/1194) | Urbanización Las Garzas | Barriada Mireya · `b2-3317` | [gn12280081](https://www.geonames.org/12280081/) | — |
| [#1195](https://github.com/Rolilink/open-pty/issues/1195) | Urbanización Las Garzas No.2 | Barriada Mireya · `b2-3318` | Por ubicar | — |
| [#1196](https://github.com/Rolilink/open-pty/issues/1196) | Villa Esther | Barriada Mireya · `b2-3319` | Por ubicar | — |
| [#1197](https://github.com/Rolilink/open-pty/issues/1197) | Las Garzas | Las Garzas · `b2-3323` | [n7779694072](https://www.openstreetmap.org/node/7779694072) | — |
| [#1198](https://github.com/Rolilink/open-pty/issues/1198) | Brisas de Tanara | Los Lagos · `b2-3327` | Por ubicar | — |
| [#1199](https://github.com/Rolilink/open-pty/issues/1199) | Los Bosques de Pacora I | Los Lagos · `b2-3328` | [w1480449017](https://www.openstreetmap.org/way/1480449017) | — |
| [#1200](https://github.com/Rolilink/open-pty/issues/1200) | Los Bosques de Pacora II | Los Lagos · `b2-3331` | [w1480449018](https://www.openstreetmap.org/way/1480449018) | — |
| [#1201](https://github.com/Rolilink/open-pty/issues/1201) | Los Lagos | Los Lagos · `b2-3332` | [n7779694074](https://www.openstreetmap.org/node/7779694074) | [w622353284](https://www.openstreetmap.org/way/622353284) · 172 m |
| [#1202](https://github.com/Rolilink/open-pty/issues/1202) | Altos de Paso Blanco | Paso Blanco · `b2-3336` | Por ubicar | — |
| [#1203](https://github.com/Rolilink/open-pty/issues/1203) | Dos Mares | Paso Blanco · `b2-3337` | Por ubicar | — |
| [#1204](https://github.com/Rolilink/open-pty/issues/1204) | La Bendición | Paso Blanco · `b2-3338` | Por ubicar | — |
| [#1205](https://github.com/Rolilink/open-pty/issues/1205) | Paso Blanco | Paso Blanco · `b2-3339` | [n7779694044](https://www.openstreetmap.org/node/7779694044) | — |
| [#1206](https://github.com/Rolilink/open-pty/issues/1206) | Alto de Las Torres | Paso Blanco No.2 · `b2-3343` | Por ubicar | — |
| [#1207](https://github.com/Rolilink/open-pty/issues/1207) | Eben-Ezer | Paso Blanco No.2 · `b2-3344` | Por ubicar | — |
| [#1208](https://github.com/Rolilink/open-pty/issues/1208) | Lagos del Naranjal | Paso Blanco No.2 · `b2-3345` | Por ubicar | — |
| [#1209](https://github.com/Rolilink/open-pty/issues/1209) | Paso Blanco No.2 | Paso Blanco No.2 · `b2-3346` | [n7779694073](https://www.openstreetmap.org/node/7779694073) · variante | — |
| [#1210](https://github.com/Rolilink/open-pty/issues/1210) | Paso Blanco No.3 | Paso Blanco No.2 · `b2-3347` | Por ubicar | — |
| [#1211](https://github.com/Rolilink/open-pty/issues/1211) | San Francisco | Paso Blanco No.2 · `b2-3348` | Por ubicar | — |
| [#1212](https://github.com/Rolilink/open-pty/issues/1212) | San Patricio | Paso Blanco No.2 · `b2-3349` | Por ubicar | — |
| [#1213](https://github.com/Rolilink/open-pty/issues/1213) | Montemadero I | Residencial La Foresta · `b2-3353` | Por ubicar | — |
| [#1214](https://github.com/Rolilink/open-pty/issues/1214) | Montemadero II | Residencial La Foresta · `b2-3354` | [w993762017](https://www.openstreetmap.org/way/993762017) · variante | — |
| [#1215](https://github.com/Rolilink/open-pty/issues/1215) | Montemadero III | Residencial La Foresta · `b2-3355` | [w1578294267](https://www.openstreetmap.org/way/1578294267) · variante | — |
| [#1216](https://github.com/Rolilink/open-pty/issues/1216) | Montemadero IV | Residencial La Foresta · `b2-3356` | [w1578294265](https://www.openstreetmap.org/way/1578294265) · variante | — |
| [#1217](https://github.com/Rolilink/open-pty/issues/1217) | Montemadero V | Residencial La Foresta · `b2-3357` | [w1578294266](https://www.openstreetmap.org/way/1578294266) · variante | — |
| [#1218](https://github.com/Rolilink/open-pty/issues/1218) | Viñedo | Residencial La Foresta · `b2-3358` | Por ubicar | — |
| [#1219](https://github.com/Rolilink/open-pty/issues/1219) | Ciudad del Este | Río Chico Urbano · `b2-3362` | [w1476334293](https://www.openstreetmap.org/way/1476334293) | — |
| [#1220](https://github.com/Rolilink/open-pty/issues/1220) | Haciendas de San Antonio | Río Chico Urbano · `b2-3363` | Por ubicar | — |
| [#1221](https://github.com/Rolilink/open-pty/issues/1221) | Pacora Home | Río Chico Urbano · `b2-3364` | [w1290140072](https://www.openstreetmap.org/way/1290140072) | [w1063321175](https://www.openstreetmap.org/way/1063321175) · 64 m |
| [#1222](https://github.com/Rolilink/open-pty/issues/1222) | Pacora Park | Río Chico Urbano · `b2-3365` | [w1290140074](https://www.openstreetmap.org/way/1290140074) | [w1063321154](https://www.openstreetmap.org/way/1063321154) · 100 m |
| [#1223](https://github.com/Rolilink/open-pty/issues/1223) | Pacora Village | Río Chico Urbano · `b2-3366` | [w1290140070](https://www.openstreetmap.org/way/1290140070) | [w147561758](https://www.openstreetmap.org/way/147561758) · 190 m |
| [#1224](https://github.com/Rolilink/open-pty/issues/1224) | Quintas del Este | Río Chico Urbano · `b2-3367` | [w1476334283](https://www.openstreetmap.org/way/1476334283) | — |
| [#1225](https://github.com/Rolilink/open-pty/issues/1225) | Residencial Alborán | Río Chico Urbano · `b2-3368` | [w1290140073](https://www.openstreetmap.org/way/1290140073) | [w1063321164](https://www.openstreetmap.org/way/1063321164) · 26 m |
| [#1226](https://github.com/Rolilink/open-pty/issues/1226) | Residencial Villa Blanca | Río Chico Urbano · `b2-3369` | [w1290140071](https://www.openstreetmap.org/way/1290140071) | — |
| [#1227](https://github.com/Rolilink/open-pty/issues/1227) | Río Chico Urbano | Río Chico Urbano · `b2-3370` | Por ubicar | — |
| [#1228](https://github.com/Rolilink/open-pty/issues/1228) | Villas de San José | Río Chico Urbano · `b2-3371` | Por ubicar | — |
| [#1530](https://github.com/Rolilink/open-pty/issues/1530) | Alto del Nance (parte) | Alto del Nance · `p3-east-848` | Por ubicar | — |
| [#1531](https://github.com/Rolilink/open-pty/issues/1531) | Buena Vista No.2 | Buena Vista No.2 · `p3-east-850` | Por ubicar | — |
| [#1532](https://github.com/Rolilink/open-pty/issues/1532) | El Guarumal o Chumical | El Guarumal o Chumical · `p3-east-851` | [gn12280084](https://www.geonames.org/12280084/) · variante | — |
| [#1533](https://github.com/Rolilink/open-pty/issues/1533) | El Hato de San José | El Hato de San José · `p3-east-852` | [gn3701448](https://www.geonames.org/3701448/) | — |
| [#1534](https://github.com/Rolilink/open-pty/issues/1534) | Hugo Henríquez | Hugo Henríquez · `p3-east-853` | [n7779694075](https://www.openstreetmap.org/node/7779694075) | — |
| [#1535](https://github.com/Rolilink/open-pty/issues/1535) | La Cabanga (parte) | La Cabanga · `p3-east-854` | Por ubicar | — |
| [#1536](https://github.com/Rolilink/open-pty/issues/1536) | Las Vegas (parte) | Las Vegas · `p3-east-856` | Por ubicar | — |
| [#1537](https://github.com/Rolilink/open-pty/issues/1537) | Mandinga | Mandinga · `p3-east-858` | Por ubicar | — |
| [#1538](https://github.com/Rolilink/open-pty/issues/1538) | Nueva Israel | Nueva Israel · `p3-east-859` | Por ubicar | — |
| [#1539](https://github.com/Rolilink/open-pty/issues/1539) | Oderchico | Oderchico · `p3-east-860` | [n7779726948](https://www.openstreetmap.org/node/7779726948) | — |
| [#1540](https://github.com/Rolilink/open-pty/issues/1540) | Río Chico | Río Chico · `p3-east-866` | Por ubicar | — |
| [#1541](https://github.com/Rolilink/open-pty/issues/1541) | Río Chico No.2 | Río Chico No.2 · `p3-east-867` | Por ubicar | — |
| [#1542](https://github.com/Rolilink/open-pty/issues/1542) | San Diego | San Diego · `p3-east-869` | [n13578292768](https://www.openstreetmap.org/node/13578292768) | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 470 | `height` 0 · `levels` 192 · `facade` 0 · `roof` 0 · `roof_detail` 0 |
| Volúmenes parciales | `part` | 6 | `height` 0 · `levels` 3 · `facade` 0 · `roof` 0 |
| Vías | `road` | 982 | `width` 10 · `paving` 90 · `lanes` 9 · `pedestrian` 1 · `pedestrian_width` 0 · `bicycle` 0 · `lighting` 0 · `directions` 49 · `width_paving_lanes` 0 · `none` 892 · `partial_view` 7 · `held_view` 2 |
| Ramales | `ramp` | 3 | `width` 0 · `paving` 3 · `lanes` 1 · `directions` 3 · `vertical` 0 |
| Recorridos a pie | `walk` | 20 | `width` 0 · `paving` 0 · `accessible` 0 · `lighting` 0 |
| Escaleras | `stairs` | 0 | Sin registros |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 10 | `vertical` 10 · `width` 3 · `lighting` 0 · `protection` 0 |
| Túneles | `tunnel` | 19 | `vertical` 19 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 7 | `crossing` 5 · `signal` 0 · `accessible` 0 · `lighting` 0 |
| Señales luminosas | `signal` | 0 | Sin registros |
| Transporte público | `transit` | 3 | `transport` 3 · `accessible` 0 · `lighting` 0 · `partial_view` 1 |
| Parques y deporte | `park-sport` | 37 | `park` 37 · `accessible` 0 · `lighting` 0 |
| Vegetación | `vegetation` | 124 | `green` 46 · `trees` 0 |
| Red hídrica | `water` | 132 | `drain` 82 · `width` 0 · `vertical` 19 |
| Industria | `industry` | 20 | `roof` 0 · `height` 0 · `levels` 2 · `construction` 1 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 158 unidades con posibles cubiertas, 67 que requieren un recorrido de borde, 3 para revisar el uso de suelo y 13 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
