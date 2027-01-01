[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#133](https://github.com/Rolilink/open-pty/issues/133) → [#139](https://github.com/Rolilink/open-pty/issues/139)

# La Exposición o Calidonia

Panamá · [r11381614](https://www.openstreetmap.org/relation/11381614) v10 · 4 barrios urbanos y 0 lugares adicionales · 3 de 4 con pista de ubicación

[3,943 puntos](objects.csv) · [133 manzanas](blocks.csv) · [1,151 trazas](streets.csv) · [27 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#139`. En el archivo descomprimido entra en `areas/133/139/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de La Exposición o Calidonia](../maps/districts/139.webp)

Según el INEC hay 6,934 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 993 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Start along Avenida Balboa and the Cinta Costera park. Match the promenade, harbor edge and pedestrian connections into Calidonia. Check the entrances to tall buildings at street level.

### Secuencia

Start with Avenida Balboa and the Cinta Costera, tracing the shoreline, public paths and grade-separated crossings from the pinned OSM plan. Then check the existing Marañón shelter against the opposing platform views and tie pedestrian access to mapped connections. Carry the marina and hospital as tagged context while their street-facing geometry remains on hold.

### Revisión independiente

Frames 3–4 give opposing views along Avenida Balboa. Two one-way decks fit that evidence. Frame 5 cannot identify the supports near Calle 23 Este, and the display grade cannot supply clearance.

### A pie de calle

At these three stations, curb edges belong to different settings: a local bend with parking and sloped frontage, a viaduct corridor with distinct road levels, and a divided arterial under a cross-street bridge. Preserve mapped alignments and separate surfaces by level. Check both sidewalk edges at the bend and the ground approaches at both bridge sites before adding details.

### Límites y casos especiales

The western marina edge adds roadside context only. The 20.0 m service-way distance belongs to the CENTRO01 point. Lotería is new to this review and its street entrance remains unlocated.

### Primeras tareas verificables

- [ ] Audit plan overlaps at 5 de Mayo. Both Línea 1 ways are tagged tunnel at layer -2. Pass when the surface crossing graph has no subway junction and any unresolved sidewalk endpoints are listed separately. [w1169334617](https://www.openstreetmap.org/way/1169334617) · [w1169334618](https://www.openstreetmap.org/way/1169334618) · [w1434142020](https://www.openstreetmap.org/way/1434142020) · [w346387795](https://www.openstreetmap.org/way/346387795)
- [ ] Check a Cinta Costera shore-to-path section. Keep the asphalt cycleway, segregated footway, grass and mapped shoreline distinct. Pass when the pinned display grade has no roof-induced shore step, path and grass remain on land, and water stays open under any raised crossing. Hold the physical high-water level. [w499546982](https://www.openstreetmap.org/way/499546982) · [w147097595](https://www.openstreetmap.org/way/147097595) · [w695269507](https://www.openstreetmap.org/way/695269507) · [w834011716](https://www.openstreetmap.org/way/834011716)
- [ ] Check both landings of each mapped steps way near the hospital-side waterfront. Pass when each landing has a confirmed same-level path connection or an explicit gap, and routing excludes the steps from any claimed step-free path. [w1584147879](https://www.openstreetmap.org/way/1584147879) · [w1584147880](https://www.openstreetmap.org/way/1584147880) · [w695702191](https://www.openstreetmap.org/way/695702191)
- [ ] Audit the residential-street approach from Calle 38 toward the mapped hospital construction site and the Calle 39 Este bus platform. Pass when each candidate sidewalk link ends at a mapped sidewalk or verified crossing, with construction fences, unverified gates and missing connections logged as holds. [w1283072523](https://www.openstreetmap.org/way/1283072523) · [n12753677143](https://www.openstreetmap.org/node/12753677143)

### Continuidad entre equipos

- **Interchange spanning teams** · 10 · `CR1169334613` · [#139](https://github.com/Rolilink/open-pty/issues/139), [#150](https://github.com/Rolilink/open-pty/issues/150). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Change of work area along the same way** · 44 · `Sw1167131289-2` · [#139](https://github.com/Rolilink/open-pty/issues/139), [#140](https://github.com/Rolilink/open-pty/issues/140). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 76 · `Tn12282928619` · [#139](https://github.com/Rolilink/open-pty/issues/139), [#149](https://github.com/Rolilink/open-pty/issues/149). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 82 · `J10852935789` · [#139](https://github.com/Rolilink/open-pty/issues/139), [#140](https://github.com/Rolilink/open-pty/issues/140). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 118 · `LX00524` · [#139](https://github.com/Rolilink/open-pty/issues/139), [#140](https://github.com/Rolilink/open-pty/issues/140). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J10852935789
~~~

## Parques y vegetación

Hay 10 entradas municipales de 2022 para este corregimiento. La comparación se hizo por nombre. Revisa la fecha, accesos y límites en fuentes actuales. Las jornadas de plantación orientan la selección de especies. Confirma el estado actual de cada ejemplar por separado.

[Inventario de parques y jornadas de plantación](GREEN.md) · [Dirección de Gestión Ambiental](https://www.datosabiertos.gob.pa/dataset/alcaldia-de-panama-mupa-direccion-de-gestion-ambiental) · CC0

~~~sh
python3 field.py park 139 --all
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#651](https://github.com/Rolilink/open-pty/issues/651) | Altos de Bella Vista | Calidonia o La Exposición · `b2-2225` | [w1431071377](https://www.openstreetmap.org/way/1431071377) | [w148286766](https://www.openstreetmap.org/way/148286766) · 100 m |
| [#652](https://github.com/Rolilink/open-pty/issues/652) | Calidonia | Calidonia o La Exposición · `b2-2226` | [n7785457329](https://www.openstreetmap.org/node/7785457329) | [w619834153](https://www.openstreetmap.org/way/619834153) · 50 m |
| [#653](https://github.com/Rolilink/open-pty/issues/653) | Perejil | Calidonia o La Exposición · `b2-2227` | [n4420601585](https://www.openstreetmap.org/node/4420601585) | [w179816316](https://www.openstreetmap.org/way/179816316) · 30 m |
| [#654](https://github.com/Rolilink/open-pty/issues/654) | San Miguel | Calidonia o La Exposición · `b2-2228` | Por ubicar | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 993 | `height` 17 · `levels` 920 · `facade` 8 · `roof` 74 · `roof_detail` 4 · `prior_refs` 58 · `held_view` 1 |
| Volúmenes parciales | `part` | 313 | `height` 6 · `levels` 294 · `facade` 0 · `roof` 60 |
| Vías | `road` | 501 | `width` 0 · `paving` 209 · `lanes` 116 · `pedestrian` 1 · `pedestrian_width` 0 · `bicycle` 0 · `lighting` 0 · `directions` 246 · `width_paving_lanes` 0 · `none` 292 · `prior_refs` 5 · `partial_view` 5 · `held_view` 2 |
| Ramales | `ramp` | 28 | `width` 0 · `paving` 23 · `lanes` 13 · `directions` 28 · `vertical` 3 |
| Recorridos a pie | `walk` | 190 | `width` 0 · `paving` 3 · `accessible` 0 · `lighting` 1 · `prior_refs` 2 |
| Escaleras | `stairs` | 10 | `width` 0 · `accessible` 0 · `paving` 0 · `protection` 0 · `vertical` 0 |
| Bicicletas | `cycle` | 3 | `width` 0 · `paving` 1 · `directions` 0 · `lighting` 1 |
| Puentes | `bridge` | 18 | `vertical` 18 · `width` 0 · `lighting` 0 · `protection` 0 · `partial_view` 1 |
| Túneles | `tunnel` | 1 | `vertical` 1 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 59 | `crossing` 49 · `signal` 10 · `accessible` 0 · `lighting` 0 |
| Señales luminosas | `signal` | 45 | `signal` 45 · `accessible` 0 · `lighting` 0 |
| Transporte público | `transit` | 67 | `transport` 43 · `accessible` 1 · `lighting` 3 · `prior_refs` 5 · `held_view` 1 · `partial_view` 1 |
| Parques y deporte | `park-sport` | 62 | `park` 62 · `accessible` 1 · `lighting` 0 · `prior_refs` 4 |
| Vegetación | `vegetation` | 303 | `green` 208 · `trees` 0 |
| Red hídrica | `water` | 3 | `drain` 0 · `width` 0 · `vertical` 0 |
| Industria | `industry` | 21 | `roof` 0 · `height` 1 · `levels` 14 · `construction` 5 · `held_view` 1 · `prior_refs` 1 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 23 unidades con posibles cubiertas, 3 que requieren un recorrido de borde, 13 para revisar el uso de suelo y 94 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
