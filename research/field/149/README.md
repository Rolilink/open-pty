[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#134](https://github.com/Rolilink/open-pty/issues/134) → [#149](https://github.com/Rolilink/open-pty/issues/149)

# Santa Ana

Panamá · [r11381981](https://www.openstreetmap.org/relation/11381981) v14 · 4 barrios urbanos y 0 lugares adicionales · 4 de 4 con pista de ubicación

[2,597 puntos](objects.csv) · [53 manzanas](blocks.csv) · [458 trazas](streets.csv) · [22 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#149`. En el archivo descomprimido entra en `areas/134/149/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Santa Ana](../maps/districts/149.webp)

Según el INEC hay 5,136 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 878 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Start at Avenida Central, Salsipuedes and the transition to the seafood market. Check arcades, sidewalk ramps and the connections to Plaza 5 de Mayo.

### Secuencia

Start with the shared-node crossings and trace pedestrian approaches from Avenida Central toward 5 de Mayo and the waterfront. Resolve stairs, tunnels and bridge approaches before connecting routes in three dimensions. Use the pinned surface model for context and audit shoreline grades separately. The January 2024 frames support limited roadside details. Hold landmark interiors, entrances and unconfirmed elevations for matched views.

### Revisión independiente

The January 2024 road views do not locate a ground crossing on the bridge. The three reported joins on w1050689505 are farther west in cell (-16, 10). Check them independently and keep the layer 1 steps w1169334610 separate from the layer -1 tunnel w337459692.

### A pie de calle

Fit pedestrian edges to local constraints. Calle F has a candidate frontage edge with possible off-way covered access, Justo Arosemena has at-grade crossings near elevated infrastructure, and Pablo Arosemena has a divided plaza corridor. Verify the exact street and level before attaching paths, shade or accessibility details.

### Límites y casos especiales

CANAL01 had no Vendela frame. The new oblique along Avenida Central still leaves the frontage unidentified. The earlier hold stands.

### Primeras tareas verificables

- [ ] Audit the marked crossing through the Cinta Costera carriageways in cell (-16, 10). Pass when each of the three reported joins resolves to a shared node in the walking graph. Keep kerb ramps and refuge geometry unresolved pending a street-level photo. [w1050689505](https://www.openstreetmap.org/way/1050689505) · [w1300572255](https://www.openstreetmap.org/way/1300572255) · [w146989976](https://www.openstreetmap.org/way/146989976) · [w420354403](https://www.openstreetmap.org/way/420354403)
- [ ] Audit access near the 4 de Julio bus platform. Keep the layer 1 bridge steps and layer -1 no-foot tunnel distinct. Pass when any platform-to-stairs link has mapped pedestrian endpoints, no route enters the tunnel, and the stairs are excluded from step-free routing. [w1169334610](https://www.openstreetmap.org/way/1169334610) · [w337459692](https://www.openstreetmap.org/way/337459692) · [n10873535908](https://www.openstreetmap.org/node/10873535908)
- [ ] Audit the Patio Pinel apartment base outline. Pass when its relation geometry and tagged 16 levels are carried into the residential coverage record while neighborhood extent, building height in metres and street access remain unresolved. [r17621224](https://www.openstreetmap.org/relation/17621224)
- [ ] Check the Rompe Olas shoreline against adjoining mapped grass in cell (-12, 10). Inspect terrain sections straddling the coast. Pass when the water boundary remains continuous and surface returns from vegetation are flagged before they can raise modeled ground or water. [w834032651](https://www.openstreetmap.org/way/834032651) · [w695039080](https://www.openstreetmap.org/way/695039080)

### Continuidad entre equipos

- **Interchange spanning teams** · 4 · `CR1364345758` · [#149](https://github.com/Rolilink/open-pty/issues/149), [#150](https://github.com/Rolilink/open-pty/issues/150). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Change of work area along the same way** · 37 · `Sw1169334600-4` · [#148](https://github.com/Rolilink/open-pty/issues/148), [#149](https://github.com/Rolilink/open-pty/issues/149). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 65 · `Tn10873535854` · [#148](https://github.com/Rolilink/open-pty/issues/148), [#149](https://github.com/Rolilink/open-pty/issues/149). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 67 · `J10284927255` · [#148](https://github.com/Rolilink/open-pty/issues/148), [#149](https://github.com/Rolilink/open-pty/issues/149). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 35 · `LX00948` · [#139](https://github.com/Rolilink/open-pty/issues/139), [#149](https://github.com/Rolilink/open-pty/issues/149). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J10284927255
~~~

## Parques y vegetación

Hay 12 entradas municipales de 2022 para este corregimiento. La comparación se hizo por nombre. Revisa la fecha, accesos y límites en fuentes actuales. Las jornadas de plantación orientan la selección de especies. Confirma el estado actual de cada ejemplar por separado.

[Inventario de parques y jornadas de plantación](GREEN.md) · [Dirección de Gestión Ambiental](https://www.datosabiertos.gob.pa/dataset/alcaldia-de-panama-mupa-direccion-de-gestion-ambiental) · CC0

~~~sh
python3 field.py park 149 --all
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#1231](https://github.com/Rolilink/open-pty/issues/1231) | Huerta Sandoval | Santa Ana · `b2-2216` | [w1285350027](https://www.openstreetmap.org/way/1285350027) | — |
| [#1232](https://github.com/Rolilink/open-pty/issues/1232) | Patio Pinel | Santa Ana · `b2-2217` | [r17621224](https://www.openstreetmap.org/relation/17621224) | [w619826346](https://www.openstreetmap.org/way/619826346) · 120 m |
| [#1233](https://github.com/Rolilink/open-pty/issues/1233) | Residencial Jardin Balboa | Santa Ana · `b2-2218` | [w699427382](https://www.openstreetmap.org/way/699427382) | [w178312163](https://www.openstreetmap.org/way/178312163) · 199 m |
| [#1234](https://github.com/Rolilink/open-pty/issues/1234) | Santa Ana | Santa Ana · `b2-2219` | [n7785691015](https://www.openstreetmap.org/node/7785691015) | [w386983502](https://www.openstreetmap.org/way/386983502) · 7 m |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 878 | `height` 13 · `levels` 858 · `facade` 6 · `roof` 100 · `roof_detail` 0 · `prior_refs` 14 · `held_view` 2 |
| Volúmenes parciales | `part` | 89 | `height` 0 · `levels` 82 · `facade` 0 · `roof` 29 |
| Vías | `road` | 242 | `width` 0 · `paving` 110 · `lanes` 53 · `pedestrian` 2 · `pedestrian_width` 0 · `bicycle` 4 · `lighting` 0 · `directions` 117 · `width_paving_lanes` 0 · `none` 131 · `held_view` 3 · `partial_view` 4 |
| Ramales | `ramp` | 11 | `width` 0 · `paving` 9 · `lanes` 6 · `directions` 11 · `vertical` 1 |
| Recorridos a pie | `walk` | 116 | `width` 2 · `paving` 15 · `accessible` 0 · `lighting` 0 |
| Escaleras | `stairs` | 5 | `width` 0 · `accessible` 0 · `paving` 0 · `protection` 0 · `vertical` 2 |
| Bicicletas | `cycle` | 4 | `width` 1 · `paving` 1 · `directions` 0 · `lighting` 1 |
| Puentes | `bridge` | 11 | `vertical` 11 · `width` 0 · `lighting` 0 · `protection` 0 · `partial_view` 1 |
| Túneles | `tunnel` | 1 | `vertical` 1 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 23 | `crossing` 22 · `signal` 3 · `accessible` 0 · `lighting` 0 |
| Señales luminosas | `signal` | 6 | `signal` 6 · `accessible` 0 · `lighting` 0 |
| Transporte público | `transit` | 15 | `transport` 11 · `accessible` 0 · `lighting` 0 · `held_view` 1 |
| Parques y deporte | `park-sport` | 22 | `park` 22 · `accessible` 0 · `lighting` 0 |
| Vegetación | `vegetation` | 430 | `green` 400 · `trees` 0 |
| Red hídrica | `water` | 1 | `drain` 0 · `width` 0 · `vertical` 0 |
| Industria | `industry` | 11 | `roof` 1 · `height` 1 · `levels` 7 · `construction` 0 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 7 unidades con posibles cubiertas, 0 que requieren un recorrido de borde, 2 para revisar el uso de suelo y 44 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
