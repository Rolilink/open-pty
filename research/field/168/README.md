[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#137](https://github.com/Rolilink/open-pty/issues/137) → [#168](https://github.com/Rolilink/open-pty/issues/168)

# Belisario Frías

San Miguelito · [r10583752](https://www.openstreetmap.org/relation/10583752) v13 · 11 barrios urbanos y 0 lugares adicionales · 3 de 11 con pista de ubicación

[723 puntos](objects.csv) · [112 manzanas](blocks.csv) · [520 trazas](streets.csv) · [20 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#168`. En el archivo descomprimido entra en `areas/137/168/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Belisario Frías](../maps/districts/168.webp)

Según el INEC hay 9,289 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 121 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Check Torrijos Carter, Cerro Batea and Santa Marta. Follow the stairs through each landing to the roads above and below.

### Secuencia

Start with mapped stair endpoints, the crossing and residential drainage intersections, where a false connection would break a street-level route. Then trace the divided Corredor Norte bridge and links in plan and profile against the existing terrain. Keep the school and sports centre as tagged areas pending identifiable ground views. Register unresolved grades, access and barrio extents as holds.

### Revisión independiente

Frame 47 leaves the school boundary uncertain. Frames 48–50 cannot settle ramp joins or deck grade. The plan flags both Quebrada Palomo crossings in cell (30, -90), but the supplied extracts do not establish the claimed #167 boundary.

### A pie de calle

At matched built edges, vary ordinary gate recesses, hard aprons, grass breaks and roof shade only within the observed frontage. The unnamed lane has a possible adjoining frontage and the hillside sample has an unresolved road match. Keep the tagged stair, stops and waterways separate from these street-edge observations. Walk both edges and link each landing, inlet and stop to its own mapped feature before adding continuity or shelter.

### Límites y casos especiales

The new views show similar sheeting near the school and a stretch of Calle B beside the sports area. Neither perimeter point identifies a gate. The sports outline extends beyond the map crops.

### Primeras tareas verificables

- [ ] Audit pedestrian continuity along both highway=steps ways. Trace each mapped end to the upper and lower path or street through any mapped landings. Pass when both ends of each way have a verified connection or an explicit gap, with unresolved landing grades flagged. [w1262978581](https://www.openstreetmap.org/way/1262978581) · [w1263879951](https://www.openstreetmap.org/way/1263879951)
- [ ] Audit the v2 crossing node in cell 13,-90. Identify its host road and trace mapped approaches on both sides. Pass when the crossing route uses the tagged node and each side is either connected or marked as an unresolved approach. Hold markings and curb ramps. [n11177266295](https://www.openstreetmap.org/node/11177266295)
- [ ] Check the residential bridge and stream in cell 14,-90 in plan and profile. Pass when road approaches are continuous, the layer-1 bridge and stream have no shared junction, and terrain or bridge padding leaves the channel continuous. Flag unresolved bank grades and clearance. [w1256331513](https://www.openstreetmap.org/way/1256331513) · [w762953522](https://www.openstreetmap.org/way/762953522)
- [ ] Audit the cell 30,-90 crossings at the #167 edge. Pass when Quebrada Palomo stays continuous through the mapped layer -1 culvert under both motorway ways and neither crossing creates a road junction or an open channel through the pavement. Record unknown inlet and outlet elevations. [w1262650021](https://www.openstreetmap.org/way/1262650021) · [w391674078](https://www.openstreetmap.org/way/391674078) · [w561369930](https://www.openstreetmap.org/way/561369930)

### Continuidad entre equipos

- **Interchange spanning teams** · 2 · `CR180597616` · [#167](https://github.com/Rolilink/open-pty/issues/167), [#168](https://github.com/Rolilink/open-pty/issues/168). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Change of work area along the same way** · 27 · `Sw1262642802-2` · [#167](https://github.com/Rolilink/open-pty/issues/167), [#168](https://github.com/Rolilink/open-pty/issues/168). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 52 · `Tn11177266295` · [#168](https://github.com/Rolilink/open-pty/issues/168), [#169](https://github.com/Rolilink/open-pty/issues/169). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 62 · `J1026738207` · [#167](https://github.com/Rolilink/open-pty/issues/167), [#168](https://github.com/Rolilink/open-pty/issues/168). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 14 · `LX00415` · [#163](https://github.com/Rolilink/open-pty/issues/163), [#168](https://github.com/Rolilink/open-pty/issues/168). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J1026738207
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#354](https://github.com/Rolilink/open-pty/issues/354) | Barriada El Esfuerzo | Barriada Torrijos Carter · `b2-3722` | Por ubicar | — |
| [#355](https://github.com/Rolilink/open-pty/issues/355) | Barriada Torrijos Carter (parte) | Barriada Torrijos Carter · `b2-3723` | [n7795390498](https://www.openstreetmap.org/node/7795390498) | [w554050378](https://www.openstreetmap.org/way/554050378) · 30 m |
| [#356](https://github.com/Rolilink/open-pty/issues/356) | Reubicación Cerro Ameglio | Barriada Torrijos Carter · `b2-3724` | Por ubicar | — |
| [#357](https://github.com/Rolilink/open-pty/issues/357) | Altos del Valle de Urracá (parte) | Altos del Valle de Urracá · `b2-3728` | Por ubicar | — |
| [#358](https://github.com/Rolilink/open-pty/issues/358) | Barriada Rogelio Sinán | Altos del Valle de Urracá · `b2-3729` | Por ubicar | — |
| [#359](https://github.com/Rolilink/open-pty/issues/359) | Barriada 2000 | Altos del Valle de Urracá · `b2-3730` | Por ubicar | — |
| [#360](https://github.com/Rolilink/open-pty/issues/360) | El Mirador | Altos del Valle de Urracá · `b2-3731` | Por ubicar | — |
| [#361](https://github.com/Rolilink/open-pty/issues/361) | Naos-Liberación | Altos del Valle de Urracá · `b2-3732` | Por ubicar | — |
| [#362](https://github.com/Rolilink/open-pty/issues/362) | Cerro Batea (parte) | Cerro Batea · `b2-3736` | [n7795527331](https://www.openstreetmap.org/node/7795527331) | [w1262978582](https://www.openstreetmap.org/way/1262978582) · 69 m |
| [#363](https://github.com/Rolilink/open-pty/issues/363) | Santa Marta | Santa Marta · `b2-3740` | [gn12280281](https://www.geonames.org/12280281/) | — |
| [#364](https://github.com/Rolilink/open-pty/issues/364) | Barriada Santa Librada (parte) | San Isidro · `b2-3743` | Por ubicar | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 121 | `height` 0 · `levels` 0 · `facade` 0 · `roof` 0 · `roof_detail` 0 |
| Volúmenes parciales | `part` | 0 | Sin registros |
| Vías | `road` | 486 | `width` 0 · `paving` 37 · `lanes` 28 · `pedestrian` 0 · `pedestrian_width` 0 · `bicycle` 0 · `lighting` 0 · `directions` 36 · `width_paving_lanes` 0 · `none` 448 · `partial_view` 3 · `held_view` 3 |
| Ramales | `ramp` | 7 | `width` 0 · `paving` 4 · `lanes` 1 · `directions` 7 · `vertical` 1 |
| Recorridos a pie | `walk` | 23 | `width` 0 · `paving` 0 · `accessible` 0 · `lighting` 0 |
| Escaleras | `stairs` | 2 | `width` 0 · `accessible` 0 · `paving` 0 · `protection` 0 · `vertical` 0 |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 23 | `vertical` 23 · `width` 0 · `lighting` 0 · `protection` 0 · `partial_view` 1 |
| Túneles | `tunnel` | 0 | Sin registros |
| Cruces | `crossing` | 1 | `crossing` 1 · `signal` 0 · `accessible` 0 · `lighting` 0 |
| Señales luminosas | `signal` | 0 | Sin registros |
| Transporte público | `transit` | 11 | `transport` 2 · `accessible` 0 · `lighting` 1 |
| Parques y deporte | `park-sport` | 11 | `park` 11 · `accessible` 0 · `lighting` 0 · `held_view` 1 |
| Vegetación | `vegetation` | 1 | `green` 1 · `trees` 0 |
| Red hídrica | `water` | 11 | `drain` 11 · `width` 0 · `vertical` 0 |
| Industria | `industry` | 0 | Sin registros |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 110 unidades con posibles cubiertas, 0 que requieren un recorrido de borde, 0 para revisar el uso de suelo y 2 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
