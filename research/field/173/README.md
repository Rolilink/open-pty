[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#138](https://github.com/Rolilink/open-pty/issues/138) → [#173](https://github.com/Rolilink/open-pty/issues/173)

# Alcalde Díaz

Panamá · [r11479515](https://www.openstreetmap.org/relation/11479515) v8 · 38 barrios urbanos y 4 lugares adicionales · 18 de 42 con pista de ubicación

[1,093 puntos](objects.csv) · [104 manzanas](blocks.csv) · [824 trazas](streets.csv) · [28 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#173`. En el archivo descomprimido entra en `areas/138/173/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Alcalde Díaz](../maps/districts/173.webp)

Según el INEC hay 14,077 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 185 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Trace La Cabima and the residential slopes leading to the Transístmica. Compare the grade of bus stops and steep side roads.

### Secuencia

Start at the MetroBus station point and trace mapped public pedestrian links, marking gaps at access roads, crossings and stair landings. Then review residential approaches and drainage as separate levels. Use display grades to flag slopes for inspection. Keep the school and recreation parcels as mapped land use and hold detailed geometry until the missing frontage and side views are available.

### Revisión independiente

Frames 14 and 16 sample the same approach to Quebrada Ancha. The reverse camera position in 15 adds no reliable deck profile. The station, recreation ground and school have no matched views to verify public entrances.

### A pie de calle

Vary edges by frontage at these stations. Séptima has a paved corner against a wall and fence, Central has a walk beside a rising connector, and Santa Gertrudis has vegetated shoulders interrupted by entrances and drainage. Keep those treatments local. Match both junction corners and walk the connector edge before extending a curb or path.

### Límites y casos especiales

NORTH01 had no matched school view. EDGE01 adds an oblique approach from the east. The southeast corner remains a sample point with no verified entrance.

### Primeras tareas verificables

- [ ] Audit a candidate public walking route from MetroBus toward the mapped steps and crossing. Trace shared nodes and access permissions, mark the first gap and check both stair landings against adjoining grades and possible retaining cuts. Confirm continuity only when every link is evidenced. [n5885440678](https://www.openstreetmap.org/node/5885440678) · [w1256716420](https://www.openstreetmap.org/way/1256716420) · [n11682802634](https://www.openstreetmap.org/node/11682802634)
- [ ] Check drainage where Vía Caimitillo - La Cabima crosses the tagged Quebrada La Cabima culvert. Check both culvert ends for channel continuity and keep the layer 1 road and layer -1 waterway disconnected in the graph. Require a side profile before assigning clearance or cutting terrain. [w1258440774](https://www.openstreetmap.org/way/1258440774) · [w844592091](https://www.openstreetmap.org/way/844592091)
- [ ] Audit Calle 8 as a residential walking approach to the two mapped recreation parcels. Preserve access=permit, foot=yes and sidewalk=both in the access check. Trace each sidewalk to a verified public continuation and record gaps. Keep the parcel IDs distinct and hold park connections pending entry evidence. [w74113649](https://www.openstreetmap.org/way/74113649) · [w867574579](https://www.openstreetmap.org/way/867574579) · [w867574580](https://www.openstreetmap.org/way/867574580)
- [ ] Check whether the mapped steps connect to the Calle La Esperanza approach. Plot the stair endpoints and the road and stream profiles. Accept a pedestrian link only where a shared node or verified connector reaches a landing. Flag possible cuts, drainage breaks and unresolved grades. [w1258421108](https://www.openstreetmap.org/way/1258421108) · [w1250494574](https://www.openstreetmap.org/way/1250494574) · [w834720570](https://www.openstreetmap.org/way/834720570)

### Continuidad entre equipos

- **Interchange spanning teams** · 10 · `CR1029375736` · [#171](https://github.com/Rolilink/open-pty/issues/171), [#173](https://github.com/Rolilink/open-pty/issues/173). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Change of work area along the same way** · 75 · `Sw1029375736-5` · [#171](https://github.com/Rolilink/open-pty/issues/171), [#173](https://github.com/Rolilink/open-pty/issues/173). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 91 · `Tr3262889` · [#157](https://github.com/Rolilink/open-pty/issues/157), [#158](https://github.com/Rolilink/open-pty/issues/158), [#173](https://github.com/Rolilink/open-pty/issues/173), [#174](https://github.com/Rolilink/open-pty/issues/174), [#175](https://github.com/Rolilink/open-pty/issues/175). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 96 · `J11177302480` · [#172](https://github.com/Rolilink/open-pty/issues/172), [#173](https://github.com/Rolilink/open-pty/issues/173). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 30 · `LX00088` · [#171](https://github.com/Rolilink/open-pty/issues/171), [#173](https://github.com/Rolilink/open-pty/issues/173). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J11177302480
~~~

## Parques y vegetación

Hay 36 entradas municipales de 2022 para este corregimiento. La comparación se hizo por nombre. Revisa la fecha, accesos y límites en fuentes actuales. Las jornadas de plantación orientan la selección de especies. Confirma el estado actual de cada ejemplar por separado.

[Inventario de parques y jornadas de plantación](GREEN.md) · [Dirección de Gestión Ambiental](https://www.datosabiertos.gob.pa/dataset/alcaldia-de-panama-mupa-direccion-de-gestion-ambiental) · CC0

~~~sh
python3 field.py park 173 --all
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#561](https://github.com/Rolilink/open-pty/issues/561) | 8 de Febrero | Alcalde Díaz · `b2-3118` | Por ubicar | — |
| [#562](https://github.com/Rolilink/open-pty/issues/562) | Alcalde Díaz | Alcalde Díaz · `b2-3119` | [n7789407916](https://www.openstreetmap.org/node/7789407916) | — |
| [#563](https://github.com/Rolilink/open-pty/issues/563) | Barriada 11 de Octubre | Alcalde Díaz · `b2-3120` | [gn12245825](https://www.geonames.org/12245825/) | [w54173851](https://www.openstreetmap.org/way/54173851) · 18 m |
| [#564](https://github.com/Rolilink/open-pty/issues/564) | Barriada La Providencia | Alcalde Díaz · `b2-3121` | [gn12245848](https://www.geonames.org/12245848/) | [w619260399](https://www.openstreetmap.org/way/619260399) · 103 m |
| [#565](https://github.com/Rolilink/open-pty/issues/565) | Barriada Monterrey | Alcalde Díaz · `b2-3122` | Por ubicar | — |
| [#566](https://github.com/Rolilink/open-pty/issues/566) | Barriada Villa Bolivariana | Alcalde Díaz · `b2-3123` | [gn12245581](https://www.geonames.org/12245581/) | [w622471844](https://www.openstreetmap.org/way/622471844) · 96 m |
| [#567](https://github.com/Rolilink/open-pty/issues/567) | La Prosperidad | Alcalde Díaz · `b2-3124` | Por ubicar | — |
| [#568](https://github.com/Rolilink/open-pty/issues/568) | Las Malvinas | Alcalde Díaz · `b2-3125` | Por ubicar | — |
| [#569](https://github.com/Rolilink/open-pty/issues/569) | Monje | Alcalde Díaz · `b2-3126` | [gn12245826](https://www.geonames.org/12245826/) | — |
| [#570](https://github.com/Rolilink/open-pty/issues/570) | Proyecto K | Alcalde Díaz · `b2-3127` | [gn12245828](https://www.geonames.org/12245828/) | [w554038273](https://www.openstreetmap.org/way/554038273) · 3 m |
| [#571](https://github.com/Rolilink/open-pty/issues/571) | Quebrada Ancha (parte) | Alcalde Díaz · `b2-3128` | [w834720570](https://www.openstreetmap.org/way/834720570) | — |
| [#572](https://github.com/Rolilink/open-pty/issues/572) | Urbanización Ciudad Bolívar | Alcalde Díaz · `b2-3129` | [gn12245580](https://www.geonames.org/12245580/) | [w1256700676](https://www.openstreetmap.org/way/1256700676) · 12 m |
| [#573](https://github.com/Rolilink/open-pty/issues/573) | Villa Las Cumbres | Alcalde Díaz · `b2-3130` | [w1256716416](https://www.openstreetmap.org/way/1256716416) | [w180424137](https://www.openstreetmap.org/way/180424137) · 147 m |
| [#574](https://github.com/Rolilink/open-pty/issues/574) | Villa Victoria | Alcalde Díaz · `b2-3131` | [gn12245827](https://www.geonames.org/12245827/) | — |
| [#575](https://github.com/Rolilink/open-pty/issues/575) | Altos de La Calzada | La Cabima · `b2-3135` | Por ubicar | — |
| [#576](https://github.com/Rolilink/open-pty/issues/576) | Colinas de Las Cumbres | La Cabima · `b2-3136` | [w921911904](https://www.openstreetmap.org/way/921911904) | — |
| [#577](https://github.com/Rolilink/open-pty/issues/577) | Hato Azul | La Cabima · `b2-3137` | [gn12245576](https://www.geonames.org/12245576/) | — |
| [#578](https://github.com/Rolilink/open-pty/issues/578) | La Alameda | La Cabima · `b2-3138` | Por ubicar | — |
| [#579](https://github.com/Rolilink/open-pty/issues/579) | La Cabima | La Cabima · `b2-3139` | [gn3708066](https://www.geonames.org/3708066/) | — |
| [#580](https://github.com/Rolilink/open-pty/issues/580) | Las Cumbres del Este | La Cabima · `b2-3140` | Por ubicar | — |
| [#581](https://github.com/Rolilink/open-pty/issues/581) | Las Cumbres del Este No.2 | La Cabima · `b2-3141` | Por ubicar | — |
| [#582](https://github.com/Rolilink/open-pty/issues/582) | María Henríquez | La Cabima · `b2-3142` | [gn3704538](https://www.geonames.org/3704538/) | [w83285797](https://www.openstreetmap.org/way/83285797) · 155 m |
| [#583](https://github.com/Rolilink/open-pty/issues/583) | Paso de Las Camelias | La Cabima · `b2-3143` | Por ubicar | — |
| [#584](https://github.com/Rolilink/open-pty/issues/584) | Urbanización Santa Teresa | La Cabima · `b2-3144` | Por ubicar | — |
| [#585](https://github.com/Rolilink/open-pty/issues/585) | Villa Acuario | La Cabima · `b2-3145` | [gn12245574](https://www.geonames.org/12245574/) | — |
| [#586](https://github.com/Rolilink/open-pty/issues/586) | Los Verdes (parte) | Las Cumbres · `b2-3148` | Por ubicar | — |
| [#587](https://github.com/Rolilink/open-pty/issues/587) | Residencial Monserrat | Las Cumbres · `b2-3149` | [gn12245567](https://www.geonames.org/12245567/) | — |
| [#588](https://github.com/Rolilink/open-pty/issues/588) | Villa Flora | Las Cumbres · `b2-3150` | [gn12245568](https://www.geonames.org/12245568/) | [w180061041](https://www.openstreetmap.org/way/180061041) · 128 m |
| [#589](https://github.com/Rolilink/open-pty/issues/589) | Barriada María Luisa | San Francisco de Padua o El Chungal · `b2-3154` | Por ubicar | — |
| [#590](https://github.com/Rolilink/open-pty/issues/590) | Brisas del Chungal | San Francisco de Padua o El Chungal · `b2-3155` | Por ubicar | — |
| [#591](https://github.com/Rolilink/open-pty/issues/591) | Ciudad 22 | San Francisco de Padua o El Chungal · `b2-3156` | Por ubicar | — |
| [#592](https://github.com/Rolilink/open-pty/issues/592) | La Tormenta | San Francisco de Padua o El Chungal · `b2-3157` | Por ubicar | — |
| [#593](https://github.com/Rolilink/open-pty/issues/593) | Palmeras de San Lorenzo | San Francisco de Padua o El Chungal · `b2-3158` | Por ubicar | — |
| [#594](https://github.com/Rolilink/open-pty/issues/594) | San Francisco de Padua o El Chungal | San Francisco de Padua o El Chungal · `b2-3159` | Por ubicar | — |
| [#595](https://github.com/Rolilink/open-pty/issues/595) | Valparaiso | San Francisco de Padua o El Chungal · `b2-3160` | Por ubicar | — |
| [#596](https://github.com/Rolilink/open-pty/issues/596) | Colinas del Lago (parte) | Ciudad del Lago · `b2-3164` | Por ubicar | — |
| [#597](https://github.com/Rolilink/open-pty/issues/597) | Cumbres del Norte | Ciudad del Lago · `b2-3165` | [w633779390](https://www.openstreetmap.org/way/633779390) | [w622459188](https://www.openstreetmap.org/way/622459188) · 11 m |
| [#598](https://github.com/Rolilink/open-pty/issues/598) | P.H. Cumbres del Lago | Ciudad del Lago · `b2-3166` | Por ubicar | — |
| [#1386](https://github.com/Rolilink/open-pty/issues/1386) | Bachiller o Parque Alegre (parte) | Bachiller o Parque Alegre · `p3-east-764` | Por ubicar | — |
| [#1387](https://github.com/Rolilink/open-pty/issues/1387) | La Laguna o El Tecal (parte) | La Laguna o El Tecal · `p3-east-767` | Por ubicar | — |
| [#1388](https://github.com/Rolilink/open-pty/issues/1388) | María Henríquez Rural | María Henríquez Rural · `p3-east-769` | Por ubicar | — |
| [#1389](https://github.com/Rolilink/open-pty/issues/1389) | San Lorenzo | San Lorenzo · `p3-east-771` | Por ubicar | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 185 | `height` 8 · `levels` 20 · `facade` 0 · `roof` 2 · `roof_detail` 1 |
| Volúmenes parciales | `part` | 0 | Sin registros |
| Vías | `road` | 755 | `width` 0 · `paving` 60 · `lanes` 22 · `pedestrian` 30 · `pedestrian_width` 0 · `bicycle` 4 · `lighting` 30 · `directions` 105 · `width_paving_lanes` 0 · `none` 690 · `partial_view` 12 · `held_view` 1 |
| Ramales | `ramp` | 17 | `width` 0 · `paving` 0 · `lanes` 0 · `directions` 16 · `vertical` 2 |
| Recorridos a pie | `walk` | 40 | `width` 0 · `paving` 2 · `accessible` 0 · `lighting` 2 |
| Escaleras | `stairs` | 6 | `width` 0 · `accessible` 0 · `paving` 0 · `protection` 0 · `vertical` 1 |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 16 | `vertical` 16 · `width` 0 · `lighting` 1 · `protection` 0 · `partial_view` 1 |
| Túneles | `tunnel` | 10 | `vertical` 10 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 8 | `crossing` 8 · `signal` 0 · `accessible` 0 · `lighting` 0 |
| Señales luminosas | `signal` | 0 | Sin registros |
| Transporte público | `transit` | 2 | `transport` 2 · `accessible` 0 · `lighting` 1 |
| Parques y deporte | `park-sport` | 10 | `park` 10 · `accessible` 0 · `lighting` 0 |
| Vegetación | `vegetation` | 0 | Sin registros |
| Red hídrica | `water` | 32 | `drain` 29 · `width` 0 · `vertical` 10 |
| Industria | `industry` | 1 | `roof` 0 · `height` 0 · `levels` 0 · `construction` 0 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 83 unidades con posibles cubiertas, 19 que requieren un recorrido de borde, 1 para revisar el uso de suelo y 1 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
