[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#134](https://github.com/Rolilink/open-pty/issues/134) → [#148](https://github.com/Rolilink/open-pty/issues/148)

# El Chorrillo

Panamá · [r11381891](https://www.openstreetmap.org/relation/11381891) v7 · 2 barrios urbanos y 0 lugares adicionales · 1 de 2 con pista de ubicación

[1,284 puntos](objects.csv) · [50 manzanas](blocks.csv) · [377 trazas](streets.csv) · [14 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#148`. En el archivo descomprimido entra en `areas/134/148/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de El Chorrillo](../maps/districts/148.webp)

Según el INEC hay 6,065 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 428 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Trace public links to Cinta Costera III and the approaches toward Ancón. Check the street walls against courtyard and roof openings.

### Secuencia

Start with the mapped residential crossings and public approaches to Cinta Costera III. Check graph connectivity at shared nodes and separation at layered crossings. Compare the shoreline with estimated ground before reviewing deck transitions. Keep the mall at its mapped envelope while matching the dated street corners. Hold detailed stadium, viaduct and pier work until the missing views establish their form.

### Revisión independiente

Only the mall has matched frames. The two shared nodes on w1169334600 warrant checks at street level. Keep the layer 1 and 2 footbridges w516962671 and w516962669 separate from the roads they cross in plan. Their clearances remain unknown.

### A pie de calle

Check unfinished or interrupted edges against dated views before extending curb geometry. Prospero Piñel's cross-street-level photos show wet irregular margins, Avenida A shows a changing work frontage, and the older Calle 13 Oeste view shows a formed curb along a gated edge. Recheck each at the selected way before applying a local treatment.

### Límites y casos especiales

CANAL01 had no stadium frame. EDGE01 resolves part of the north frontage near the northeast corner. Gates, other sides and bridge landings remain unverified.

### Primeras tareas verificables

- [ ] Audit the residential crossings near Calle B. Confirm the two reported shared-node joins and identify the host road for each crossing node. Trace both ends from the footway and report missing sidewalk links. Leave stripes and curb ramps unspecified. [w1169334600](https://www.openstreetmap.org/way/1169334600) · [w331188021](https://www.openstreetmap.org/way/331188021) · [w380072734](https://www.openstreetmap.org/way/380072734) · [n10873535853](https://www.openstreetmap.org/node/10873535853) · [n10873535854](https://www.openstreetmap.org/node/10873535854)
- [ ] Check the two Cinta Costera plan intersections. Confirm the footbridges retain their layer 1 and layer 2 tags respectively and that neither intersection creates a road-to-footbridge route. Flag approach grades and clearances as unresolved. [w1222549173](https://www.openstreetmap.org/way/1222549173) · [w516962671](https://www.openstreetmap.org/way/516962671) · [w1222549178](https://www.openstreetmap.org/way/1222549178) · [w516962669](https://www.openstreetmap.org/way/516962669)
- [ ] Audit the mapped steps in cell (-25, 16) as a possible break in step-free access. Check both endpoint node connections to the walking network, including the nearby footway. Keep the route unverified where endpoints fail to connect and leave riser counts unspecified. [w1262709738](https://www.openstreetmap.org/way/1262709738) · [w1169334600](https://www.openstreetmap.org/way/1169334600)
- [ ] Compare ground profiles on the land and water sides of the two Rompe Olas coastline ways using existing terrain. Report seam mismatches and flag isolated highs for surface-return review. Keep EGM2008 DSM samples, estimated display grade and water level distinct. [w179201604](https://www.openstreetmap.org/way/179201604) · [w819992169](https://www.openstreetmap.org/way/819992169)

### Continuidad entre equipos

- **Interchange spanning teams** · 3 · `CR1229698954` · [#148](https://github.com/Rolilink/open-pty/issues/148), [#150](https://github.com/Rolilink/open-pty/issues/150). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Change of work area along the same way** · 22 · `Sw1169334600-4` · [#148](https://github.com/Rolilink/open-pty/issues/148), [#149](https://github.com/Rolilink/open-pty/issues/149). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 48 · `Tn10873535854` · [#148](https://github.com/Rolilink/open-pty/issues/148), [#149](https://github.com/Rolilink/open-pty/issues/149). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 47 · `J10284927255` · [#148](https://github.com/Rolilink/open-pty/issues/148), [#149](https://github.com/Rolilink/open-pty/issues/149). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 20 · `LX00914` · [#148](https://github.com/Rolilink/open-pty/issues/148), [#150](https://github.com/Rolilink/open-pty/issues/150). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J10284927255
~~~

## Parques y vegetación

Hay 6 entradas municipales de 2022 para este corregimiento. La comparación se hizo por nombre. Revisa la fecha, accesos y límites en fuentes actuales. Las jornadas de plantación orientan la selección de especies. Confirma el estado actual de cada ejemplar por separado.

[Inventario de parques y jornadas de plantación](GREEN.md) · [Dirección de Gestión Ambiental](https://www.datosabiertos.gob.pa/dataset/alcaldia-de-panama-mupa-direccion-de-gestion-ambiental) · CC0

~~~sh
python3 field.py park 148 --all
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#1229](https://github.com/Rolilink/open-pty/issues/1229) | Barraza | El Chorrillo · `b2-2210` | Por ubicar | — |
| [#1230](https://github.com/Rolilink/open-pty/issues/1230) | El Chorrillo (parte) | El Chorrillo · `b2-2211` | [n7785726568](https://www.openstreetmap.org/node/7785726568) | [w618628605](https://www.openstreetmap.org/way/618628605) · 121 m |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 428 | `height` 0 · `levels` 422 · `facade` 0 · `roof` 39 · `roof_detail` 0 · `partial_view` 1 |
| Volúmenes parciales | `part` | 6 | `height` 0 · `levels` 6 · `facade` 0 · `roof` 1 |
| Vías | `road` | 229 | `width` 0 · `paving` 57 · `lanes` 26 · `pedestrian` 2 · `pedestrian_width` 0 · `bicycle` 2 · `lighting` 0 · `directions` 143 · `width_paving_lanes` 0 · `none` 167 · `held_view` 2 · `partial_view` 2 |
| Ramales | `ramp` | 12 | `width` 0 · `paving` 1 · `lanes` 0 · `directions` 12 · `vertical` 0 |
| Recorridos a pie | `walk` | 91 | `width` 0 · `paving` 7 · `accessible` 0 · `lighting` 0 |
| Escaleras | `stairs` | 1 | `width` 0 · `accessible` 0 · `paving` 0 · `protection` 0 · `vertical` 0 |
| Bicicletas | `cycle` | 8 | `width` 2 · `paving` 6 · `directions` 0 · `lighting` 2 |
| Puentes | `bridge` | 20 | `vertical` 20 · `width` 1 · `lighting` 1 · `protection` 0 |
| Túneles | `tunnel` | 0 | Sin registros |
| Cruces | `crossing` | 21 | `crossing` 18 · `signal` 0 · `accessible` 0 · `lighting` 0 |
| Señales luminosas | `signal` | 0 | Sin registros |
| Transporte público | `transit` | 8 | `transport` 5 · `accessible` 0 · `lighting` 0 |
| Parques y deporte | `park-sport` | 53 | `park` 53 · `accessible` 0 · `lighting` 0 · `held_view` 1 |
| Vegetación | `vegetation` | 228 | `green` 182 · `trees` 0 |
| Red hídrica | `water` | 2 | `drain` 0 · `width` 0 · `vertical` 0 |
| Industria | `industry` | 3 | `roof` 0 · `height` 0 · `levels` 0 · `construction` 0 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 16 unidades con posibles cubiertas, 1 que requieren un recorrido de borde, 8 para revisar el uso de suelo y 25 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
