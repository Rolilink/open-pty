[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#137](https://github.com/Rolilink/open-pty/issues/137) → [#169](https://github.com/Rolilink/open-pty/issues/169)

# Omar Torrijos

San Miguelito · [r10583798](https://www.openstreetmap.org/relation/10583798) v18 · 31 barrios urbanos y 0 lugares adicionales · 14 de 31 con pista de ubicación

[1,849 puntos](objects.csv) · [163 manzanas](blocks.csv) · [903 trazas](streets.csv) · [28 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#169`. En el archivo descomprimido entra en `areas/137/169/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Omar Torrijos](../maps/districts/169.webp)

Según el INEC hay 10,273 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 593 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Compare Los Andes No. 2, San Isidro and Sonsonate. Check transfers, station access and low pedestrian links across the Transístmica.

### Secuencia

Start at San Isidro with separate rail, platform and street layers. Trace the last mapped station approaches and identify the bus boarding point before drawing a transfer. Check the Milla 8 crossings and residential drainage interfaces next. Keep the mall at mapped land use and Country Heights at its tagged outline and levels until matched street-level photos resolve their fronts and access.

### Revisión independiente

Frames 51–53 support an elevated station with open space below. The stair behind the railing does not establish a bus transfer. Likewise, Puerta 1 n13120449168 is tagged as a platform, so its name alone cannot locate a doorway at Los Andes.

### A pie de calle

Keep the planted park edge, station-side carriageway and hillside curve as three local cases. Curb or barrier separation recurs in the frames, with different functions at each site. Limit ordinary variation to verified edges. Survey path connections, stop shade, drainage and grade breaks on foot, and use a separate review for rail, station, bridge and mall geometry.

### Límites y casos especiales

The Milla 8 views cover a western edge of the cropped commercial area. They identify a restaurant and viaduct only. The second Country Heights view adds no newer or opposite-side evidence.

### Primeras tareas verificables

- [ ] Audit transfers in Los Andes. Trace Puerta 1 from the held Zona Paga Los Andes - I station to the signal-side sidewalk and record each verified crossing or gap. Keep the separately mapped Andes N° 2 bus station distinct. [w533873216](https://www.openstreetmap.org/way/533873216) · [n13120449168](https://www.openstreetmap.org/node/13120449168) · [n5879008153](https://www.openstreetmap.org/node/5879008153) · [w1319275963](https://www.openstreetmap.org/way/1319275963)
- [ ] Trace both uncontrolled crossing nodes to their curb endpoints near Milla 8. Check shared nodes and approach continuity. Keep the layer-2 viaduct separate wherever it overlaps in plan and record any unverified curb connection. [n11748756263](https://www.openstreetmap.org/node/11748756263) · [n11748756264](https://www.openstreetmap.org/node/11748756264) · [w1434636885](https://www.openstreetmap.org/way/1434636885)
- [ ] Check the residential street over the tagged layer -1 Quebrada culvert and the nearby layer 1 footbridge over the mapped stream. Profile both interfaces against pinned display grades. Require separate road, footbridge and drainage paths with no junction created by plan overlap. Hold unverified portal levels and clearances. [w1256129594](https://www.openstreetmap.org/way/1256129594) · [w1256162565](https://www.openstreetmap.org/way/1256162565) · [w1256162566](https://www.openstreetmap.org/way/1256162566) · [w1256162563](https://www.openstreetmap.org/way/1256162563) · [w858710478](https://www.openstreetmap.org/way/858710478)
- [ ] Check Tubotec Metales S.A. from a bearing that shows the mapped industrial wall and its return. Match a permanent corner to w179147539 before assigning the frame 53 roadside sign to that footprint. Hold facade relief until the match succeeds. [w179147539](https://www.openstreetmap.org/way/179147539)

### Continuidad entre equipos

- **Interchange spanning teams** · 9 · `CR1124445327` · [#163](https://github.com/Rolilink/open-pty/issues/163), [#169](https://github.com/Rolilink/open-pty/issues/169). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Adjacent structures** · 3 · `Fw1292976486-w1293331700` · [#162](https://github.com/Rolilink/open-pty/issues/162), [#169](https://github.com/Rolilink/open-pty/issues/169). Confirm linked parts, base volumes and actual party walls. A narrow gap does not imply a walkway. Preserve the original geometry until the relationship is verified.
- **Change of work area along the same way** · 70 · `Sw1124435157-14` · [#162](https://github.com/Rolilink/open-pty/issues/162), [#169](https://github.com/Rolilink/open-pty/issues/169). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 133 · `Tn11177266295` · [#168](https://github.com/Rolilink/open-pty/issues/168), [#169](https://github.com/Rolilink/open-pty/issues/169). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 115 · `J10282375287` · [#162](https://github.com/Rolilink/open-pty/issues/162), [#169](https://github.com/Rolilink/open-pty/issues/169). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 53 · `LX00409` · [#162](https://github.com/Rolilink/open-pty/issues/162), [#169](https://github.com/Rolilink/open-pty/issues/169). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J10282375287
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#365](https://github.com/Rolilink/open-pty/issues/365) | Altos de Bahai | Urbanización Los Andes No.2 · `b2-3749` | Por ubicar | — |
| [#366](https://github.com/Rolilink/open-pty/issues/366) | El Pueblito | Urbanización Los Andes No.2 · `b2-3750` | Por ubicar | — |
| [#367](https://github.com/Rolilink/open-pty/issues/367) | Urbanización Los Andes No.2 | Urbanización Los Andes No.2 · `b2-3751` | [n4702553494](https://www.openstreetmap.org/node/4702553494) | [w1228907222](https://www.openstreetmap.org/way/1228907222) · 78 m |
| [#368](https://github.com/Rolilink/open-pty/issues/368) | Villa Esperanza | Urbanización Los Andes No.2 · `b2-3752` | Por ubicar | — |
| [#369](https://github.com/Rolilink/open-pty/issues/369) | Barriada Campo Verde | San Isidro · `b2-3756` | Por ubicar | — |
| [#370](https://github.com/Rolilink/open-pty/issues/370) | Barriada Santa Librada (parte) | San Isidro · `b2-3757` | [n7795035261](https://www.openstreetmap.org/node/7795035261) | [w554022374](https://www.openstreetmap.org/way/554022374) · 44 m |
| [#371](https://github.com/Rolilink/open-pty/issues/371) | Buenos Aires | San Isidro · `b2-3758` | Por ubicar | — |
| [#372](https://github.com/Rolilink/open-pty/issues/372) | El Valle de San Isidro | San Isidro · `b2-3759` | [gn12246007](https://www.geonames.org/12246007/) | — |
| [#373](https://github.com/Rolilink/open-pty/issues/373) | Milla 8 | San Isidro · `b2-3760` | [gn12246005](https://www.geonames.org/12246005/) | [w29418689](https://www.openstreetmap.org/way/29418689) · 82 m |
| [#374](https://github.com/Rolilink/open-pty/issues/374) | Portal de Las Cumbres | San Isidro · `b2-3761` | [w1455030145](https://www.openstreetmap.org/way/1455030145) | [w82535122](https://www.openstreetmap.org/way/82535122) · 141 m |
| [#375](https://github.com/Rolilink/open-pty/issues/375) | San Isidro | San Isidro · `b2-3762` | [w561834062](https://www.openstreetmap.org/way/561834062) | [w621292046](https://www.openstreetmap.org/way/621292046) · 82 m |
| [#376](https://github.com/Rolilink/open-pty/issues/376) | Santa Elena | San Isidro · `b2-3763` | [gn12246003](https://www.geonames.org/12246003/) | [w622376476](https://www.openstreetmap.org/way/622376476) · 124 m |
| [#377](https://github.com/Rolilink/open-pty/issues/377) | Tinajitas (parte) | San Isidro · `b2-3764` | [gn3706188](https://www.geonames.org/3706188/) | — |
| [#378](https://github.com/Rolilink/open-pty/issues/378) | Urbanización Los Cipreses | San Isidro · `b2-3765` | Por ubicar | — |
| [#379](https://github.com/Rolilink/open-pty/issues/379) | Urbanización San Remo | San Isidro · `b2-3766` | [w1410098970](https://www.openstreetmap.org/way/1410098970) | [w554022426](https://www.openstreetmap.org/way/554022426) · 174 m |
| [#380](https://github.com/Rolilink/open-pty/issues/380) | Villa Georgina | San Isidro · `b2-3767` | Por ubicar | — |
| [#381](https://github.com/Rolilink/open-pty/issues/381) | Villa Zaita (parte) | San Isidro · `b2-3768` | Por ubicar | — |
| [#382](https://github.com/Rolilink/open-pty/issues/382) | Barriada Zafiro | Sonsonate · `b2-3772` | Por ubicar | — |
| [#383](https://github.com/Rolilink/open-pty/issues/383) | Barriada Las Rosas | Sonsonate · `b2-3773` | Por ubicar | — |
| [#384](https://github.com/Rolilink/open-pty/issues/384) | Chivo Chivo (parte) | Sonsonate · `b2-3774` | [gn3712373](https://www.geonames.org/3712373/) | — |
| [#385](https://github.com/Rolilink/open-pty/issues/385) | El Porvenir No.2 | Sonsonate · `b2-3775` | Por ubicar | — |
| [#386](https://github.com/Rolilink/open-pty/issues/386) | Green Village | Sonsonate · `b2-3776` | [w692009211](https://www.openstreetmap.org/way/692009211) | — |
| [#387](https://github.com/Rolilink/open-pty/issues/387) | Las Colinas de Sonsonate | Sonsonate · `b2-3777` | Por ubicar | — |
| [#388](https://github.com/Rolilink/open-pty/issues/388) | Sonsonate | Sonsonate · `b2-3778` | [w561834063](https://www.openstreetmap.org/way/561834063) | — |
| [#389](https://github.com/Rolilink/open-pty/issues/389) | Villa Cárdenas (parte) | Las Cumbres · `b2-3782` | Por ubicar | — |
| [#390](https://github.com/Rolilink/open-pty/issues/390) | Barrio Alto | Horizontes · `b2-3786` | [w1272825934](https://www.openstreetmap.org/way/1272825934) | — |
| [#391](https://github.com/Rolilink/open-pty/issues/391) | Residencial Horizontes I (parte) | Horizontes · `b2-3787` | Por ubicar | — |
| [#392](https://github.com/Rolilink/open-pty/issues/392) | Residencial Horizontes II | Horizontes · `b2-3788` | Por ubicar | — |
| [#393](https://github.com/Rolilink/open-pty/issues/393) | Altos del Country (parte) | Urbanización Limajo · `b2-3791` | [w180591715](https://www.openstreetmap.org/way/180591715) | — |
| [#394](https://github.com/Rolilink/open-pty/issues/394) | Bosques de Las Cibeles (parte) | Urbanización Limajo · `b2-3792` | Por ubicar | — |
| [#395](https://github.com/Rolilink/open-pty/issues/395) | Urbanización Limajo (parte) | Urbanización Limajo · `b2-3793` | Por ubicar | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 593 | `height` 1 · `levels` 447 · `facade` 0 · `roof` 199 · `roof_detail` 1 · `held_view` 1 · `partial_view` 1 |
| Volúmenes parciales | `part` | 2 | `height` 0 · `levels` 2 · `facade` 0 · `roof` 0 |
| Vías | `road` | 646 | `width` 0 · `paving` 52 · `lanes` 20 · `pedestrian` 1 · `pedestrian_width` 0 · `bicycle` 1 · `lighting` 0 · `directions` 103 · `width_paving_lanes` 0 · `none` 593 · `held_view` 3 · `partial_view` 7 |
| Ramales | `ramp` | 28 | `width` 0 · `paving` 21 · `lanes` 3 · `directions` 25 · `vertical` 0 |
| Recorridos a pie | `walk` | 82 | `width` 0 · `paving` 0 · `accessible` 0 · `lighting` 0 |
| Escaleras | `stairs` | 9 | `width` 0 · `accessible` 0 · `paving` 0 · `protection` 0 · `vertical` 0 |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 37 | `vertical` 37 · `width` 0 · `lighting` 0 · `protection` 0 |
| Túneles | `tunnel` | 14 | `vertical` 14 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 9 | `crossing` 8 · `signal` 0 · `accessible` 0 · `lighting` 0 |
| Señales luminosas | `signal` | 1 | `signal` 1 · `accessible` 0 · `lighting` 0 |
| Transporte público | `transit` | 20 | `transport` 10 · `accessible` 0 · `lighting` 0 · `partial_view` 1 |
| Parques y deporte | `park-sport` | 40 | `park` 40 · `accessible` 0 · `lighting` 0 |
| Vegetación | `vegetation` | 84 | `green` 64 · `trees` 1 |
| Red hídrica | `water` | 45 | `drain` 45 · `width` 0 · `vertical` 13 |
| Industria | `industry` | 59 | `roof` 27 · `height` 0 · `levels` 42 · `construction` 1 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 150 unidades con posibles cubiertas, 8 que requieren un recorrido de borde, 2 para revisar el uso de suelo y 3 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
