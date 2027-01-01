[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#134](https://github.com/Rolilink/open-pty/issues/134) → [#147](https://github.com/Rolilink/open-pty/issues/147)

# San Felipe

Panamá · [r11381880](https://www.openstreetmap.org/relation/11381880) v5 · 1 barrios urbanos y 0 lugares adicionales · 1 de 1 con pista de ubicación

[1,611 puntos](objects.csv) · [46 manzanas](blocks.csv) · [388 trazas](streets.csv) · [20 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#147`. En el archivo descomprimido entra en `areas/134/147/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de San Felipe](../maps/districts/147.webp)

Según el INEC hay 392 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 441 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Trace the approaches to Plaza Mayor, Plaza Bolívar and Plaza de Francia. Inspect the cathedral towers, Teatro Nacional, Las Bóvedas, narrow lanes and passages under balconies.

### Secuencia

Start with mapped plaza approaches and crossing connections, checking access before routing pedestrians. Match permanent corners in the church views before assigning façade details. At Las Bóvedas, resolve the relationship between the upper walk, lower court and shore before setting elevations. Keep plaza interiors and unseen elevations on hold. The dated frames support local comparison, with production source clearance still pending.

### Revisión independiente

Frames 0–5 show parts of two churches and neighboring frontages. The rays point to plan centers and cannot identify every façade. The shared nodes on w1169334571 still need sidewalk and curb checks, and the join to w299168015 does not override access=no.

### A pie de calle

At the two stone-paved samples, check each frontage return for its own curb and sidewalk edge. Calle Central has a narrow street wall and entrance edge, while Calle 11 Oeste has a corner return and an obscured approach. Pablo Arosemena is a divided avenue with a separate plaza edge. Check both ends of the sampled curb runs before extending any treatment.

### Primeras tareas verificables

- [ ] Audit the marked crossing route. Confirm both mapped shared nodes in the extract, then check that each end reaches a sidewalk at grade. Keep curb ramps unresolved until both ends are visible. [w1169334571](https://www.openstreetmap.org/way/1169334571) · [w388102693](https://www.openstreetmap.org/way/388102693) · [w616989734](https://www.openstreetmap.org/way/616989734)
- [ ] Test pedestrian routing where the footway meets Calle 4a Este. The shared node leaves the access=no street restricted unless a pedestrian exception is verified. Use Calle 6ta Este as a separate routing check for its explicit foot=yes and bicycle=no tags. [w1169334572](https://www.openstreetmap.org/way/1169334572) · [w299168015](https://www.openstreetmap.org/way/299168015) · [w82930616](https://www.openstreetmap.org/way/82930616)
- [ ] Audit the seaward stair grade against the pinned terrain and mapped grass edge. Require the section to show distinct landing elevations in the tagged uphill direction and keep the grass surface clear of the stair run. Leave absolute elevations unresolved where the surface samples cannot distinguish the levels. [w112727134](https://www.openstreetmap.org/way/112727134) · [w140631654](https://www.openstreetmap.org/way/140631654)
- [ ] Review Plaza Novena and Patio San Miguel as dated residential construction polygons. Accept a street-view update only after matching each frontage to its own outline and recording dated evidence of its stage. Retain construction tags pending that check. [w1590540512](https://www.openstreetmap.org/way/1590540512) · [w301268593](https://www.openstreetmap.org/way/301268593)

### Continuidad entre equipos

- **Change of work area along the same way** · 7 · `Sw1264220762-3` · [#147](https://github.com/Rolilink/open-pty/issues/147), [#149](https://github.com/Rolilink/open-pty/issues/149). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 17 · `Tn6560983769` · [#147](https://github.com/Rolilink/open-pty/issues/147), [#149](https://github.com/Rolilink/open-pty/issues/149). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 20 · `J10873528948` · [#147](https://github.com/Rolilink/open-pty/issues/147), [#149](https://github.com/Rolilink/open-pty/issues/149). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 6 · `LX02255` · [#147](https://github.com/Rolilink/open-pty/issues/147), [#149](https://github.com/Rolilink/open-pty/issues/149). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J10873528948
~~~

## Parques y vegetación

Hay 13 entradas municipales de 2022 para este corregimiento. La comparación se hizo por nombre. Revisa la fecha, accesos y límites en fuentes actuales. Las jornadas de plantación orientan la selección de especies. Confirma el estado actual de cada ejemplar por separado.

[Inventario de parques y jornadas de plantación](GREEN.md) · [Dirección de Gestión Ambiental](https://www.datosabiertos.gob.pa/dataset/alcaldia-de-panama-mupa-direccion-de-gestion-ambiental) · CC0

~~~sh
python3 field.py park 147 --all
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#184](https://github.com/Rolilink/open-pty/issues/184) | San Felipe | San Felipe · `b2-2204` | [n7785704043](https://www.openstreetmap.org/node/7785704043) | [w147097594](https://www.openstreetmap.org/way/147097594) · 25 m |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 441 | `height` 3 · `levels` 417 · `facade` 3 · `roof` 114 · `roof_detail` 8 · `partial_view` 3 |
| Volúmenes parciales | `part` | 83 | `height` 0 · `levels` 69 · `facade` 0 · `roof` 61 |
| Vías | `road` | 122 | `width` 0 · `paving` 93 · `lanes` 9 · `pedestrian` 1 · `pedestrian_width` 0 · `bicycle` 1 · `lighting` 0 · `directions` 98 · `width_paving_lanes` 0 · `none` 29 · `partial_view` 4 |
| Ramales | `ramp` | 1 | `width` 0 · `paving` 0 · `lanes` 0 · `directions` 1 · `vertical` 0 |
| Recorridos a pie | `walk` | 198 | `width` 0 · `paving` 27 · `accessible` 1 · `lighting` 1 |
| Escaleras | `stairs` | 13 | `width` 0 · `accessible` 1 · `paving` 1 · `protection` 3 · `vertical` 3 |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 0 | Sin registros |
| Túneles | `tunnel` | 0 | Sin registros |
| Cruces | `crossing` | 61 | `crossing` 60 · `signal` 24 · `accessible` 2 · `lighting` 0 |
| Señales luminosas | `signal` | 2 | `signal` 2 · `accessible` 0 · `lighting` 0 |
| Transporte público | `transit` | 1 | `transport` 1 · `accessible` 0 · `lighting` 0 |
| Parques y deporte | `park-sport` | 32 | `park` 30 · `accessible` 0 · `lighting` 0 · `held_view` 1 |
| Vegetación | `vegetation` | 155 | `green` 119 · `trees` 0 |
| Red hídrica | `water` | 8 | `drain` 0 · `width` 0 · `vertical` 0 |
| Industria | `industry` | 3 | `roof` 0 · `height` 0 · `levels` 1 · `construction` 3 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 4 unidades con posibles cubiertas, 0 que requieren un recorrido de borde, 5 para revisar el uso de suelo y 37 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
