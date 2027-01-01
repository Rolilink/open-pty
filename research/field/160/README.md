[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#136](https://github.com/Rolilink/open-pty/issues/136) → [#160](https://github.com/Rolilink/open-pty/issues/160)

# San Martín

Panamá · [r11375604](https://www.openstreetmap.org/relation/11375604) v3 · 0 barrios urbanos y 22 lugares adicionales · 16 de 22 con pista de ubicación

[469 puntos](objects.csv) · [30 manzanas](blocks.csv) · [246 trazas](streets.csv) · [0 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#160`. En el archivo descomprimido entra en `areas/136/160/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de San Martín](../maps/districts/160.webp)

Según el INEC hay 1,749 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 88 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Start with settlement names and road access. Check the edge of the loaded city frame and record uncovered rural areas before extending the terrain.

### Secuencia

Trace mapped settlement access and river crossings first, then check estimated grades and rural coverage at the loaded map edge. Keep place points separate from barrio boundaries. The camera inventory has no positions inside San Martín. Seven village checks returned an incomplete layer and one was inconclusive. Hold all visual modeling until dated views establish the sites, access and current conditions.

### Revisión independiente

All four panels lack matched frames. The supplied records cannot substantiate the district-wide camera count or the seven incomplete and one inconclusive village checks. Limit the coverage claim to these four sites. Local display samples cannot resolve boarding slopes or deck grades.

### A pie de calle

Keep the mapped distinction between a residential spur beside scattered building outlines, the bends of Calle Glady near the river and stop, and an unclassified fork. All three stations lack matched photographs. Use tagged topology as the common baseline and check each setting independently for surfacing, runoff, grade transitions and any walking edge.

### Primeras tareas verificables

- [ ] Audit the Río Pacora path intersections at cells 250,-207 and 246,-202. For each, record shared-node status, approach continuity and any bridge, ford or layer tags. Hold traversability wherever the crossing remains unresolved. [w52459626](https://www.openstreetmap.org/way/52459626) · [w989173840](https://www.openstreetmap.org/way/989173840) · [w989173841](https://www.openstreetmap.org/way/989173841)
- [ ] At cell 240,-176 compare the mapped track and Quebrada crossing with a longitudinal grade profile through both approaches. Record whether the pinned display surface stays continuous and whether road and channel share a node. Keep crossing type and usable grade unresolved without evidence. [w721298935](https://www.openstreetmap.org/way/721298935) · [w833373117](https://www.openstreetmap.org/way/833373117)
- [ ] Check the two separate river intersections on the same mapped path at cells 264,-219 and 267,-219. Record both independently and flag any path segment whose through access depends on two unresolved crossings. [w989173841](https://www.openstreetmap.org/way/989173841) · [w721298940](https://www.openstreetmap.org/way/721298940) · [w721298941](https://www.openstreetmap.org/way/721298941)
- [ ] Check La Mesa and Juan Gil as named place points against mapped road access and loaded terrain extent inside the district relation. Record the first road segment missing from the loaded view for each route, or confirm continuity to the sampled edge. Keep barrio boundaries unresolved. [r11375604](https://www.openstreetmap.org/relation/11375604) · [n7527813246](https://www.openstreetmap.org/node/7527813246) · [n7779621729](https://www.openstreetmap.org/node/7779621729)

### Continuidad entre equipos

- **Change of work area along the same way** · 26 · `Sw1079894940-15` · [#159](https://github.com/Rolilink/open-pty/issues/159), [#160](https://github.com/Rolilink/open-pty/issues/160). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 14 · `Tw1079894940` · [#159](https://github.com/Rolilink/open-pty/issues/159), [#160](https://github.com/Rolilink/open-pty/issues/160). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 14 · `J1602655378` · [#159](https://github.com/Rolilink/open-pty/issues/159), [#160](https://github.com/Rolilink/open-pty/issues/160). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 6 · `LX00337` · [#159](https://github.com/Rolilink/open-pty/issues/159), [#160](https://github.com/Rolilink/open-pty/issues/160). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J1602655378
~~~

## Parques y vegetación

Hay 6 entradas municipales de 2022 para este corregimiento. La comparación se hizo por nombre. Revisa la fecha, accesos y límites en fuentes actuales. Las jornadas de plantación orientan la selección de especies. Confirma el estado actual de cada ejemplar por separado.

[Inventario de parques y jornadas de plantación](GREEN.md) · [Dirección de Gestión Ambiental](https://www.datosabiertos.gob.pa/dataset/alcaldia-de-panama-mupa-direccion-de-gestion-ambiental) · CC0

~~~sh
python3 field.py park 160 --all
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#1508](https://github.com/Rolilink/open-pty/issues/1508) | Bajo El Piro | Bajo El Piro · `p3-east-690` | [n6766858721](https://www.openstreetmap.org/node/6766858721) | — |
| [#1509](https://github.com/Rolilink/open-pty/issues/1509) | Cabobré de San Martín | Cabobré de San Martín · `p3-east-691` | [gn12280082](https://www.geonames.org/12280082/) | — |
| [#1510](https://github.com/Rolilink/open-pty/issues/1510) | Carriazo | Carriazo · `p3-east-692` | [n6767488566](https://www.openstreetmap.org/node/6767488566) | — |
| [#1511](https://github.com/Rolilink/open-pty/issues/1511) | Caña Blanca | Caña Blanca · `p3-east-693` | [gn3713282](https://www.geonames.org/3713282/) | — |
| [#1512](https://github.com/Rolilink/open-pty/issues/1512) | Cerro El Tigre | Cerro El Tigre · `p3-east-694` | Por ubicar | — |
| [#1513](https://github.com/Rolilink/open-pty/issues/1513) | El Tigre | El Tigre · `p3-east-695` | Por ubicar | — |
| [#1514](https://github.com/Rolilink/open-pty/issues/1514) | El Valle de San Martín | El Valle de San Martín · `p3-east-696` | [n7779621751](https://www.openstreetmap.org/node/7779621751) | — |
| [#1515](https://github.com/Rolilink/open-pty/issues/1515) | Juan Gil | Juan Gil · `p3-east-697` | [n7779621729](https://www.openstreetmap.org/node/7779621729) | — |
| [#1516](https://github.com/Rolilink/open-pty/issues/1516) | La Batata | La Batata · `p3-east-698` | [gn12275584](https://www.geonames.org/12275584/) | — |
| [#1517](https://github.com/Rolilink/open-pty/issues/1517) | La Chapa | La Chapa · `p3-east-699` | Por ubicar | — |
| [#1518](https://github.com/Rolilink/open-pty/issues/1518) | La Iguana | La Iguana · `p3-east-700` | Por ubicar | — |
| [#1519](https://github.com/Rolilink/open-pty/issues/1519) | La Mesa | La Mesa · `p3-east-701` | [n7527813246](https://www.openstreetmap.org/node/7527813246) | — |
| [#1520](https://github.com/Rolilink/open-pty/issues/1520) | La Mesa Arriba o La China (parte) | La Mesa Arriba o La China · `p3-east-702` | Por ubicar | — |
| [#1521](https://github.com/Rolilink/open-pty/issues/1521) | La Zaína | La Zaína · `p3-east-703` | [gn12303958](https://www.geonames.org/12303958/) | — |
| [#1522](https://github.com/Rolilink/open-pty/issues/1522) | Las Vegas (parte) | Las Vegas · `p3-east-704` | [gn12279184](https://www.geonames.org/12279184/) | — |
| [#1523](https://github.com/Rolilink/open-pty/issues/1523) | Loma Bonita | Loma Bonita · `p3-east-705` | [n6767131718](https://www.openstreetmap.org/node/6767131718) | — |
| [#1524](https://github.com/Rolilink/open-pty/issues/1524) | Pueblo Nuevo | Pueblo Nuevo · `p3-east-706` | [gn3702457](https://www.geonames.org/3702457/) | — |
| [#1525](https://github.com/Rolilink/open-pty/issues/1525) | Pueblo Nuevo No.1 | Pueblo Nuevo No.1 · `p3-east-707` | Por ubicar | — |
| [#1526](https://github.com/Rolilink/open-pty/issues/1526) | Río Indio | Río Indio · `p3-east-708` | [gn3701848](https://www.geonames.org/3701848/) | — |
| [#1527](https://github.com/Rolilink/open-pty/issues/1527) | San Miguel | San Miguel · `p3-east-709` | [n7779621772](https://www.openstreetmap.org/node/7779621772) | — |
| [#1528](https://github.com/Rolilink/open-pty/issues/1528) | Tres Brazos (parte) | Tres Brazos · `p3-east-712` | [w524518152](https://www.openstreetmap.org/way/524518152) | — |
| [#1529](https://github.com/Rolilink/open-pty/issues/1529) | Zanja de Arena | Zanja de Arena · `p3-east-713` | [gn12303964](https://www.geonames.org/12303964/) | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 88 | `height` 0 · `levels` 0 · `facade` 0 · `roof` 0 · `roof_detail` 0 |
| Volúmenes parciales | `part` | 0 | Sin registros |
| Vías | `road` | 222 | `width` 0 · `paving` 13 · `lanes` 4 · `pedestrian` 0 · `pedestrian_width` 0 · `bicycle` 0 · `lighting` 0 · `directions` 4 · `width_paving_lanes` 0 · `none` 209 |
| Ramales | `ramp` | 0 | Sin registros |
| Recorridos a pie | `walk` | 16 | `width` 0 · `paving` 0 · `accessible` 0 · `lighting` 0 |
| Escaleras | `stairs` | 0 | Sin registros |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 1 | `vertical` 1 · `width` 0 · `lighting` 0 · `protection` 0 |
| Túneles | `tunnel` | 0 | Sin registros |
| Cruces | `crossing` | 0 | Sin registros |
| Señales luminosas | `signal` | 0 | Sin registros |
| Transporte público | `transit` | 1 | `transport` 1 · `accessible` 0 · `lighting` 0 |
| Parques y deporte | `park-sport` | 7 | `park` 7 · `accessible` 0 · `lighting` 0 |
| Vegetación | `vegetation` | 9 | `green` 8 · `trees` 0 |
| Red hídrica | `water` | 23 | `drain` 16 · `width` 0 · `vertical` 0 |
| Industria | `industry` | 65 | `roof` 0 · `height` 0 · `levels` 0 · `construction` 0 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 26 unidades con posibles cubiertas, 3 que requieren un recorrido de borde, 1 para revisar el uso de suelo y 0 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
