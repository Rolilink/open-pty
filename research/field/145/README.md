[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#133](https://github.com/Rolilink/open-pty/issues/133) → [#145](https://github.com/Rolilink/open-pty/issues/145)

# Río Abajo

Panamá · [r11385307](https://www.openstreetmap.org/relation/11385307) v13 · 34 barrios urbanos y 0 lugares adicionales · 14 de 34 con pista de ubicación

[7,824 puntos](objects.csv) · [72 manzanas](blocks.csv) · [2,416 trazas](streets.csv) · [29 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#145`. En el archivo descomprimido entra en `areas/133/145/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Río Abajo](../maps/districts/145.webp)

Según el INEC hay 10,094 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 3,608 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Follow the river and Vía España. Check access along both banks, through blocks and across each deck. Compare older residential streets with the commercial frontage.

### Secuencia

Start with the Vía España river span and trace both approaches, pedestrian edges and drainage. Then resolve the station road and rail levels and check where the one-way links join the Corredor or local streets. Compare street grades against the pinned surface model, allowing for roof returns. Keep apartment envelopes and podiums distinct, and defer park detailing until its frontage is visible.

### Revisión independiente

Frames 61–63 span January 2024 to January 2026 and show different parts of the station approach. The newest view cannot confirm the earlier overhead geometry. The #146 overview also records the Vía España river crossing. Check it once across the district seam. GLO-30 surface samples cannot establish deck or bank grades.

### A pie de calle

At these three Río Abajo stations, preserve the visible break between the carriageway and the pedestrian edge where it can be placed. The San Gabriel bend has a rail-side island and a guarded frontage nearby, Arango has a junction approach and a separate footbridge landing, and Cincuentenario has a planted curb and stair approaches seen from opposite directions. Use each edge treatment only at its matched reach. Walk both sides to locate path gaps, curb transitions and stop shade before extending details.

### Primeras tareas verificables

- [ ] Trace the one-way primary link to both endpoints and verify any Corredor exit identity from connected ways. Independently trace the crossing, metro entrance and bus platform. Accept only verified shared nodes or grade transitions in the pedestrian route, with gaps marked. [w1119415950](https://www.openstreetmap.org/way/1119415950) · [n12259425958](https://www.openstreetmap.org/node/12259425958) · [n11999269270](https://www.openstreetmap.org/node/11999269270) · [n12772879260](https://www.openstreetmap.org/node/12772879260)
- [ ] Section the Rio Sierpre culvert beneath Calle La Pulida and the private service way, then trace the nearby secondary link to its street tie-in. Check continuous drainage below the road surfaces, flag unknown invert and outlet elevations, and exclude the private drive from public routing. [w1391161344](https://www.openstreetmap.org/way/1391161344) · [w623142780](https://www.openstreetmap.org/way/623142780) · [w179845125](https://www.openstreetmap.org/way/179845125) · [w1230951873](https://www.openstreetmap.org/way/1230951873)
- [ ] Profile Calle 97 Oeste and Calle 96 A Oeste across the mapped layer -1 culvert. Check both residential street profiles for steps at tile seams and spurious humps from roof returns. Retain the buried drainage alignment and mark unverified portal locations. [w1427011547](https://www.openstreetmap.org/way/1427011547) · [w179840695](https://www.openstreetmap.org/way/179840695) · [w179840697](https://www.openstreetmap.org/way/179840697)
- [ ] Audit both landings of the footbridge over Río Matías Hernández across the #153 seam. Check that each verified landing reaches a pedestrian way and that the river passes below the deck. Exclude the foot=no Avenida Domingo Díaz deck from pedestrian routing. [w1294780854](https://www.openstreetmap.org/way/1294780854) · [w833679171](https://www.openstreetmap.org/way/833679171) · [w81816514](https://www.openstreetmap.org/way/81816514)

### Continuidad entre equipos

- **Interchange spanning teams** · 2 · `CR1119415950` · [#145](https://github.com/Rolilink/open-pty/issues/145), [#166](https://github.com/Rolilink/open-pty/issues/166). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Adjacent structures** · 1 · `Fw1324862089-w1324862090` · [#145](https://github.com/Rolilink/open-pty/issues/145), [#164](https://github.com/Rolilink/open-pty/issues/164). Confirm linked parts, base volumes and actual party walls. A narrow gap does not imply a walkway. Preserve the original geometry until the relationship is verified.
- **Change of work area along the same way** · 47 · `Sw1031877223-2` · [#145](https://github.com/Rolilink/open-pty/issues/145), [#146](https://github.com/Rolilink/open-pty/issues/146). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 73 · `Tn8539045729` · [#145](https://github.com/Rolilink/open-pty/issues/145), [#146](https://github.com/Rolilink/open-pty/issues/146). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 127 · `J10250921658` · [#145](https://github.com/Rolilink/open-pty/issues/145), [#146](https://github.com/Rolilink/open-pty/issues/146). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 58 · `LX00279` · [#145](https://github.com/Rolilink/open-pty/issues/145), [#146](https://github.com/Rolilink/open-pty/issues/146). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J10250921658
~~~

## Parques y vegetación

Hay 23 entradas municipales de 2022 para este corregimiento. La comparación se hizo por nombre. Revisa la fecha, accesos y límites en fuentes actuales. Las jornadas de plantación orientan la selección de especies. Confirma el estado actual de cada ejemplar por separado.

[Inventario de parques y jornadas de plantación](GREEN.md) · [Dirección de Gestión Ambiental](https://www.datosabiertos.gob.pa/dataset/alcaldia-de-panama-mupa-direccion-de-gestion-ambiental) · CC0

~~~sh
python3 field.py park 145 --all
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#751](https://github.com/Rolilink/open-pty/issues/751) | Altos de Los Laureles | Río Abajo · `b2-2419` | Por ubicar | — |
| [#752](https://github.com/Rolilink/open-pty/issues/752) | Altos del Río | Río Abajo · `b2-2420` | [n13135369973](https://www.openstreetmap.org/node/13135369973) | [w1260670680](https://www.openstreetmap.org/way/1260670680) · 145 m |
| [#753](https://github.com/Rolilink/open-pty/issues/753) | Barriada Chanat | Río Abajo · `b2-2421` | Por ubicar | — |
| [#754](https://github.com/Rolilink/open-pty/issues/754) | Barriada Los Yoses | Río Abajo · `b2-2422` | [w1442949656](https://www.openstreetmap.org/way/1442949656) | [w623167753](https://www.openstreetmap.org/way/623167753) · 52 m |
| [#755](https://github.com/Rolilink/open-pty/issues/755) | Barriada Patterson | Río Abajo · `b2-2423` | Por ubicar | — |
| [#756](https://github.com/Rolilink/open-pty/issues/756) | Barriada Victoriano Lorenzo | Río Abajo · `b2-2424` | [n13117101810](https://www.openstreetmap.org/node/13117101810) | — |
| [#757](https://github.com/Rolilink/open-pty/issues/757) | El Porvenir | Río Abajo · `b2-2425` | Por ubicar | — |
| [#758](https://github.com/Rolilink/open-pty/issues/758) | El Progreso No.1 | Río Abajo · `b2-2426` | [n6504364778](https://www.openstreetmap.org/node/6504364778) · variante | — |
| [#759](https://github.com/Rolilink/open-pty/issues/759) | El Progreso No.2 | Río Abajo · `b2-2427` | [n13157235554](https://www.openstreetmap.org/node/13157235554) · variante | — |
| [#760](https://github.com/Rolilink/open-pty/issues/760) | El Valle de La Esperanza | Río Abajo · `b2-2428` | Por ubicar | — |
| [#761](https://github.com/Rolilink/open-pty/issues/761) | La Florida | Río Abajo · `b2-2429` | [w1443248395](https://www.openstreetmap.org/way/1443248395) | [w1422723355](https://www.openstreetmap.org/way/1422723355) · 176 m |
| [#762](https://github.com/Rolilink/open-pty/issues/762) | La Rosita | Río Abajo · `b2-2430` | [n13144933655](https://www.openstreetmap.org/node/13144933655) | — |
| [#763](https://github.com/Rolilink/open-pty/issues/763) | La Sabana | Río Abajo · `b2-2431` | Por ubicar | — |
| [#764](https://github.com/Rolilink/open-pty/issues/764) | Loma Morgan | Río Abajo · `b2-2432` | [n13142713256](https://www.openstreetmap.org/node/13142713256) | — |
| [#765](https://github.com/Rolilink/open-pty/issues/765) | Los Álamos | Río Abajo · `b2-2433` | Por ubicar | — |
| [#766](https://github.com/Rolilink/open-pty/issues/766) | Monte Claro No.1 | Río Abajo · `b2-2434` | [n13228772523](https://www.openstreetmap.org/node/13228772523) · variante | — |
| [#767](https://github.com/Rolilink/open-pty/issues/767) | Monte Claro No.2 | Río Abajo · `b2-2435` | Por ubicar | — |
| [#768](https://github.com/Rolilink/open-pty/issues/768) | Monte Oscuro (parte) | Río Abajo · `b2-2436` | Por ubicar | — |
| [#769](https://github.com/Rolilink/open-pty/issues/769) | Nuevo Altos de Los Ríos | Río Abajo · `b2-2437` | Por ubicar | — |
| [#770](https://github.com/Rolilink/open-pty/issues/770) | Río Abajo | Río Abajo · `b2-2438` | [n7788619037](https://www.openstreetmap.org/node/7788619037) | [w173377935](https://www.openstreetmap.org/way/173377935) · 145 m |
| [#771](https://github.com/Rolilink/open-pty/issues/771) | Torres de España | Río Abajo · `b2-2439` | [w1299157135](https://www.openstreetmap.org/way/1299157135) | [w623167719](https://www.openstreetmap.org/way/623167719) · 98 m |
| [#772](https://github.com/Rolilink/open-pty/issues/772) | Urbanización Incapié | Río Abajo · `b2-2440` | Por ubicar | — |
| [#773](https://github.com/Rolilink/open-pty/issues/773) | Urbanización Loma Bonita | Río Abajo · `b2-2441` | [n13157235552](https://www.openstreetmap.org/node/13157235552) | — |
| [#774](https://github.com/Rolilink/open-pty/issues/774) | Urbanización Marcasa | Río Abajo · `b2-2442` | [n13243473735](https://www.openstreetmap.org/node/13243473735) | [w1265286404](https://www.openstreetmap.org/way/1265286404) · 172 m |
| [#775](https://github.com/Rolilink/open-pty/issues/775) | Urbanización San Cristóbal | Río Abajo · `b2-2443` | [n13189841463](https://www.openstreetmap.org/node/13189841463) | — |
| [#776](https://github.com/Rolilink/open-pty/issues/776) | Villa Elena No.1 | Río Abajo · `b2-2444` | Por ubicar | — |
| [#777](https://github.com/Rolilink/open-pty/issues/777) | Villa Elena No.2 | Río Abajo · `b2-2445` | Por ubicar | — |
| [#778](https://github.com/Rolilink/open-pty/issues/778) | Villa Elena No.3 | Río Abajo · `b2-2446` | Por ubicar | — |
| [#779](https://github.com/Rolilink/open-pty/issues/779) | Villa Esperanza | Río Abajo · `b2-2449` | Por ubicar | — |
| [#780](https://github.com/Rolilink/open-pty/issues/780) | Villa Gabriela | Río Abajo · `b2-2450` | [gn12280239](https://www.geonames.org/12280239/) | — |
| [#781](https://github.com/Rolilink/open-pty/issues/781) | Villa Lorena | Río Abajo · `b2-2451` | [w1299550368](https://www.openstreetmap.org/way/1299550368) | [w81759971](https://www.openstreetmap.org/way/81759971) · 125 m |
| [#782](https://github.com/Rolilink/open-pty/issues/782) | Villa María | Río Abajo · `b2-2452` | Por ubicar | — |
| [#783](https://github.com/Rolilink/open-pty/issues/783) | Villa Rica | Río Abajo · `b2-2453` | [n13117495844](https://www.openstreetmap.org/node/13117495844) | — |
| [#784](https://github.com/Rolilink/open-pty/issues/784) | Villa Victoria | Río Abajo · `b2-2454` | Por ubicar | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 3,608 | `height` 17 · `levels` 3,500 · `facade` 0 · `roof` 163 · `roof_detail` 7 · `prior_refs` 34 · `partial_view` 2 |
| Volúmenes parciales | `part` | 192 | `height` 0 · `levels` 172 · `facade` 0 · `roof` 37 |
| Vías | `road` | 595 | `width` 0 · `paving` 32 · `lanes` 54 · `pedestrian` 6 · `pedestrian_width` 0 · `bicycle` 0 · `lighting` 3 · `directions` 100 · `partial_view` 10 · `width_paving_lanes` 0 · `none` 525 · `held_view` 1 |
| Ramales | `ramp` | 10 | `width` 0 · `paving` 1 · `lanes` 1 · `directions` 10 · `vertical` 0 |
| Recorridos a pie | `walk` | 53 | `width` 0 · `paving` 1 · `accessible` 0 · `lighting` 0 |
| Escaleras | `stairs` | 10 | `width` 0 · `accessible` 0 · `paving` 0 · `protection` 0 · `vertical` 1 |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 14 | `vertical` 14 · `width` 0 · `lighting` 0 · `protection` 0 · `partial_view` 1 |
| Túneles | `tunnel` | 8 | `vertical` 8 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 10 | `crossing` 8 · `signal` 0 · `accessible` 2 · `lighting` 0 |
| Señales luminosas | `signal` | 0 | Sin registros |
| Transporte público | `transit` | 26 | `transport` 21 · `accessible` 0 · `lighting` 1 · `partial_view` 1 |
| Parques y deporte | `park-sport` | 41 | `park` 41 · `accessible` 0 · `lighting` 0 |
| Vegetación | `vegetation` | 163 | `green` 125 · `trees` 4 |
| Red hídrica | `water` | 17 | `drain` 17 · `width` 0 · `vertical` 7 |
| Industria | `industry` | 203 | `roof` 44 · `height` 1 · `levels` 122 · `construction` 1 · `prior_refs` 4 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 24 unidades con posibles cubiertas, 6 que requieren un recorrido de borde, 2 para revisar el uso de suelo y 40 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
