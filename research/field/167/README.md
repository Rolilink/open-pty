[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#137](https://github.com/Rolilink/open-pty/issues/137) → [#167](https://github.com/Rolilink/open-pty/issues/167)

# Arnulfo Arias

San Miguelito · [r11483078](https://www.openstreetmap.org/relation/11483078) v7 · 25 barrios urbanos y 0 lugares adicionales · 4 de 25 con pista de ubicación

[3,311 puntos](objects.csv) · [99 manzanas](blocks.csv) · [557 trazas](streets.csv) · [15 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#167`. En el archivo descomprimido entra en `areas/137/167/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Arnulfo Arias](../maps/districts/167.webp)

Según el INEC hay 8,368 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 2,708 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Trace Mano de Piedra and the Valle de Urracá slopes toward El Futuro. Check cut faces, short stairs and the clearance of elevated road crossings.

### Secuencia

Start at Cerro Batea with the January 2024 opposing street-level photos and the mapped bridge and approaches. Check where the deck meets the hillside road and where drainage passes below. Keep Belén, Calle Topacio and Futuro at mapped topology until matched views are available. Then profile the mapped paths and stream crossings against estimated terrain before assigning pedestrian connections.

### Revisión independiente

Only Cerro Batea has street evidence, all from 5 January 2024. Its rail detail cannot be transferred to Belén or Topacio. The display grid can flag slopes but cannot set bridge levels or pitch grade. Treat tracktype=grade2 on w619441213 as a description of surface firmness, leaving the stream crossing unresolved.

### A pie de calle

At the two residential samples, vegetation meets the street differently at irregular shoulders and at a shaped corner beside a planted setback. The toll corridor is a separate setting with roadway barriers and vegetated slopes. Keep variations at the observed frontage. Check pedestrian connections and runoff independently of mapped streams and road crossings.

### Primeras tareas verificables

- [ ] At cell (30, -81), locate the mapped path and stream intersection on pinned geometry. Sample estimated grade along the path at 25 m intervals on both sides, include the intersection, and log local x/z, chainage, elevation and grade between samples. Flag possible roof or canopy returns. Keep crossing type and passability unresolved pending a bank-side view. [w318361800](https://www.openstreetmap.org/way/318361800) · [w835138009](https://www.openstreetmap.org/way/835138009)
- [ ] Audit the tagged seasonal ford at cell (38, -85). Preserve the seasonal constraint in pedestrian routing and verify that the crossing is flagged unavailable when marked inundated. Leave water depth and dry-season walkability unresolved. [w682107575](https://www.openstreetmap.org/way/682107575) · [w682107564](https://www.openstreetmap.org/way/682107564)
- [ ] Trace both endpoints of Vereda Los Compa steps at cell (29, -87) to shared pedestrian nodes or record endpoint gaps. Compare estimated terrain at the endpoints to identify likely uphill direction. Require top and bottom views before specifying flights, risers, landings or handrails. [w835146698](https://www.openstreetmap.org/way/835146698)
- [ ] At cell (42, -85), audit the grade2 residential way at the mapped stream intersection. Record whether the pinned ways share a node and which separation tags apply. Preserve both alignments and require a channel-side view before choosing a ford, culvert or span. [w619441213](https://www.openstreetmap.org/way/619441213) · [w835150550](https://www.openstreetmap.org/way/835150550)

### Continuidad entre equipos

- **Interchange spanning teams** · 2 · `CR180597616` · [#167](https://github.com/Rolilink/open-pty/issues/167), [#168](https://github.com/Rolilink/open-pty/issues/168). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Change of work area along the same way** · 35 · `Sw1011246509-3` · [#167](https://github.com/Rolilink/open-pty/issues/167), [#170](https://github.com/Rolilink/open-pty/issues/170). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 59 · `Tr14477961` · [#167](https://github.com/Rolilink/open-pty/issues/167), [#170](https://github.com/Rolilink/open-pty/issues/170). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 35 · `J1026738207` · [#167](https://github.com/Rolilink/open-pty/issues/167), [#168](https://github.com/Rolilink/open-pty/issues/168). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 14 · `LX00078` · [#164](https://github.com/Rolilink/open-pty/issues/164), [#167](https://github.com/Rolilink/open-pty/issues/167). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J1026738207
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#329](https://github.com/Rolilink/open-pty/issues/329) | Altos del Sol | Barriada La Felicidad · `b2-3675` | Por ubicar | — |
| [#330](https://github.com/Rolilink/open-pty/issues/330) | Barriada La Felicidad | Barriada La Felicidad · `b2-3676` | [n7795527330](https://www.openstreetmap.org/node/7795527330) | [w1263888375](https://www.openstreetmap.org/way/1263888375) · 76 m |
| [#331](https://github.com/Rolilink/open-pty/issues/331) | Buena Vista | Barriada La Felicidad · `b2-3677` | Por ubicar | — |
| [#332](https://github.com/Rolilink/open-pty/issues/332) | La Paz | Barriada La Felicidad · `b2-3678` | Por ubicar | — |
| [#333](https://github.com/Rolilink/open-pty/issues/333) | Urbanización Roberto Duran | Barriada La Felicidad · `b2-3679` | Por ubicar | — |
| [#334](https://github.com/Rolilink/open-pty/issues/334) | Altos del Valle de Urraca (parte) | Altos del Valle de Urracá · `b2-3683` | Por ubicar | — |
| [#335](https://github.com/Rolilink/open-pty/issues/335) | El Valle de Urraca | Altos del Valle de Urracá · `b2-3684` | Por ubicar | — |
| [#336](https://github.com/Rolilink/open-pty/issues/336) | El Vallecito | Altos del Valle de Urracá · `b2-3685` | Por ubicar | — |
| [#337](https://github.com/Rolilink/open-pty/issues/337) | Emberá Puro | Altos del Valle de Urracá · `b2-3686` | Por ubicar | — |
| [#338](https://github.com/Rolilink/open-pty/issues/338) | Las Tranquitas o Tranquillas | Altos del Valle de Urracá · `b2-3687` | Por ubicar | — |
| [#339](https://github.com/Rolilink/open-pty/issues/339) | Loma Bonita | Altos del Valle de Urracá · `b2-3688` | [gn12280276](https://www.geonames.org/12280276/) | [w179981194](https://www.openstreetmap.org/way/179981194) · 121 m |
| [#340](https://github.com/Rolilink/open-pty/issues/340) | Barriada Torrijista | Barriada Torrijos Carter · `b2-3692` | Por ubicar | — |
| [#341](https://github.com/Rolilink/open-pty/issues/341) | Barriada Torrijos Carter (parte) | Barriada Torrijos Carter · `b2-3693` | Por ubicar | — |
| [#342](https://github.com/Rolilink/open-pty/issues/342) | Villa Fortuna | Barriada Torrijos Carter · `b2-3694` | [gn12280279](https://www.geonames.org/12280279/) | [w179981183](https://www.openstreetmap.org/way/179981183) · 4 m |
| [#343](https://github.com/Rolilink/open-pty/issues/343) | Las Trancas (parte) | Club de Golf · `b2-3697` | Por ubicar | — |
| [#344](https://github.com/Rolilink/open-pty/issues/344) | Altos de Las Torres | Nuevo Belén · `b2-3701` | Por ubicar | — |
| [#345](https://github.com/Rolilink/open-pty/issues/345) | Barriada El Futuro (parte) | Nuevo Belén · `b2-3702` | [n7795527332](https://www.openstreetmap.org/node/7795527332) | — |
| [#346](https://github.com/Rolilink/open-pty/issues/346) | Barriada El Valle de Heredia | Nuevo Belén · `b2-3703` | Por ubicar | — |
| [#347](https://github.com/Rolilink/open-pty/issues/347) | Barriada Pancho Alemán (parte) | Nuevo Belén · `b2-3704` | Por ubicar | — |
| [#348](https://github.com/Rolilink/open-pty/issues/348) | Cerro Cocobolo | Nuevo Belén · `b2-3705` | Por ubicar | — |
| [#349](https://github.com/Rolilink/open-pty/issues/349) | Nuevo Belén (parte) | Nuevo Belén · `b2-3706` | Por ubicar | — |
| [#350](https://github.com/Rolilink/open-pty/issues/350) | Sun Village (parte) | Urbanización Colinas Dorasol · `b2-3710` | Por ubicar | — |
| [#351](https://github.com/Rolilink/open-pty/issues/351) | Villasol | Urbanización Colinas Dorasol · `b2-3711` | Por ubicar | — |
| [#352](https://github.com/Rolilink/open-pty/issues/352) | Gardenias | Golf Gardens · `b2-3715` | Por ubicar | — |
| [#353](https://github.com/Rolilink/open-pty/issues/353) | P.H. Lirios | Golf Gardens · `b2-3716` | Por ubicar | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 2,708 | `height` 0 · `levels` 0 · `facade` 0 · `roof` 0 · `roof_detail` 0 |
| Volúmenes parciales | `part` | 0 | Sin registros |
| Vías | `road` | 450 | `width` 0 · `paving` 36 · `lanes` 6 · `pedestrian` 0 · `pedestrian_width` 0 · `bicycle` 4 · `lighting` 0 · `directions` 23 · `width_paving_lanes` 0 · `none` 414 · `partial_view` 5 · `held_view` 2 |
| Ramales | `ramp` | 10 | `width` 0 · `paving` 8 · `lanes` 1 · `directions` 10 · `vertical` 0 |
| Recorridos a pie | `walk` | 91 | `width` 0 · `paving` 6 · `accessible` 0 · `lighting` 0 |
| Escaleras | `stairs` | 10 | `width` 0 · `accessible` 0 · `paving` 3 · `protection` 0 · `vertical` 0 |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 10 | `vertical` 10 · `width` 0 · `lighting` 0 · `protection` 0 · `partial_view` 1 |
| Túneles | `tunnel` | 4 | `vertical` 4 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 1 | `crossing` 1 · `signal` 0 · `accessible` 0 · `lighting` 0 |
| Señales luminosas | `signal` | 0 | Sin registros |
| Transporte público | `transit` | 1 | `transport` 1 · `accessible` 0 · `lighting` 0 |
| Parques y deporte | `park-sport` | 9 | `park` 9 · `accessible` 0 · `lighting` 1 |
| Vegetación | `vegetation` | 1 | `green` 1 · `trees` 0 |
| Red hídrica | `water` | 17 | `drain` 17 · `width` 0 · `vertical` 4 |
| Industria | `industry` | 19 | `roof` 0 · `height` 0 · `levels` 0 · `construction` 0 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 76 unidades con posibles cubiertas, 1 que requieren un recorrido de borde, 0 para revisar el uso de suelo y 22 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
