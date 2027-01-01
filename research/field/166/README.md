[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#137](https://github.com/Rolilink/open-pty/issues/137) → [#166](https://github.com/Rolilink/open-pty/issues/166)

# Victoriano Lorenzo

San Miguelito · [r8389112](https://www.openstreetmap.org/relation/8389112) v22 · 14 barrios urbanos y 0 lugares adicionales · 7 de 14 con pista de ubicación

[2,735 puntos](objects.csv) · [14 manzanas](blocks.csv) · [502 trazas](streets.csv) · [21 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#166`. En el archivo descomprimido entra en `areas/137/166/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Victoriano Lorenzo](../maps/districts/166.webp)

Según el INEC hay 5,018 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 1,944 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Inspect junctions between Monte Oscuro, industrial streets and the eastern approaches to the interchange. Keep earlier models and check ownership at the S1 boundary.

### Secuencia

Start by reconciling existing S1 ownership and tracing San Miguelito road, rail and pedestrian routes separately by tagged level and actual connections. Use the opposing Paraiso views for station relief, then audit hospital access independently of campus massing. Check stair crossings, residential walking links and drainage against local terrain. Keep display grades provisional and hold unseen geometry and unverified connections.

### Revisión independiente

The stadium frontage in frame 36 helps locate Paraiso. Frame 37 cannot establish its rear grade. At the interchange, preserve the existing S1 work and respect the hold on the older station model. Check the yard alignment independently of the station and highway decks.

### A pie de calle

The samples agree that roadway edges vary with frontage and separation. Calle 16 has a wall-side verge with driveway breaks, Transístmica has a station-side pedestrian edge beside elevated rail, and Alfaro has parallel roads and planted separation with unresolved carriageway assignment. Verify side and extent before any reuse. Treat mapped stop points as location evidence and check shelter and crossing hardware on foot.

### Primeras tareas verificables

- [ ] Audit San Miguelito station ownership and the transfer route. Identify shared station geometry once and trace each landing and level change. The wheelchair tag is station-level evidence. Require continuous step-free evidence before marking a route accessible and zero pedestrian links onto the foot=no highway deck. [r19661996](https://www.openstreetmap.org/relation/19661996) · [w581769337](https://www.openstreetmap.org/way/581769337) · [n13186119270](https://www.openstreetmap.org/node/13186119270) · [w29425185](https://www.openstreetmap.org/way/29425185)
- [ ] Trace both Paraiso steps and footway intersections with the one-way link. Record shared nodes or separate landings for each plan crossing. Keep both disconnected from traffic routing where grade or physical access is unresolved. [w1258747171](https://www.openstreetmap.org/way/1258747171) · [w1258747173](https://www.openstreetmap.org/way/1258747173) · [w44821544](https://www.openstreetmap.org/way/44821544)
- [ ] Audit the Calle Las Palmeras residential approaches and nearby uncontrolled crossing. Trace pedestrian links in both directions and record gaps or unverified curb transitions. Connect the crossing only if its mapped endpoints meet the audited route. [w1264199076](https://www.openstreetmap.org/way/1264199076) · [w180591737](https://www.openstreetmap.org/way/180591737) · [n11749119804](https://www.openstreetmap.org/node/11749119804)
- [ ] Profile the Quebrada at the rail crossing and check whether the mapped culvert is connected by endpoint topology. Label ground, channel and deck separately. Require channel continuity where mapped and zero terrain or rail fill blocking it. Keep unverified inverts and clearance on hold. [w1266278560](https://www.openstreetmap.org/way/1266278560) · [w684887065](https://www.openstreetmap.org/way/684887065) · [w673873758](https://www.openstreetmap.org/way/673873758)

### Continuidad entre equipos

- **Interchange spanning teams** · 2 · `CR1119415950` · [#145](https://github.com/Rolilink/open-pty/issues/145), [#166](https://github.com/Rolilink/open-pty/issues/166). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Adjacent structures** · 1 · `Fw1324840697-w684868253` · [#165](https://github.com/Rolilink/open-pty/issues/165), [#166](https://github.com/Rolilink/open-pty/issues/166). Confirm linked parts, base volumes and actual party walls. A narrow gap does not imply a walkway. Preserve the original geometry until the relationship is verified.
- **Change of work area along the same way** · 46 · `Sw1252426260-2` · [#162](https://github.com/Rolilink/open-pty/issues/162), [#166](https://github.com/Rolilink/open-pty/issues/166). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 67 · `Tn11731399400` · [#144](https://github.com/Rolilink/open-pty/issues/144), [#166](https://github.com/Rolilink/open-pty/issues/166). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 79 · `J10879654766` · [#162](https://github.com/Rolilink/open-pty/issues/162), [#166](https://github.com/Rolilink/open-pty/issues/166). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 58 · `LX01615` · [#154](https://github.com/Rolilink/open-pty/issues/154), [#166](https://github.com/Rolilink/open-pty/issues/166). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J10879654766
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#315](https://github.com/Rolilink/open-pty/issues/315) | Altamira | Monte Oscuro · `b2-3650` | [w1454557948](https://www.openstreetmap.org/way/1454557948) | — |
| [#316](https://github.com/Rolilink/open-pty/issues/316) | El Progreso | Monte Oscuro · `b2-3651` | Por ubicar | — |
| [#317](https://github.com/Rolilink/open-pty/issues/317) | Las Quinientas | Monte Oscuro · `b2-3652` | [w1454553617](https://www.openstreetmap.org/way/1454553617) | [w29425444](https://www.openstreetmap.org/way/29425444) · 141 m |
| [#318](https://github.com/Rolilink/open-pty/issues/318) | Monte Oscuro (parte) | Monte Oscuro · `b2-3653` | Por ubicar | — |
| [#319](https://github.com/Rolilink/open-pty/issues/319) | Santa Clara | Monte Oscuro · `b2-3654` | [w1454557949](https://www.openstreetmap.org/way/1454557949) | [w1262648401](https://www.openstreetmap.org/way/1262648401) · 164 m |
| [#320](https://github.com/Rolilink/open-pty/issues/320) | Gelabert o El Martillo (parte) | Pan de Azúcar · `b2-3658` | Por ubicar | — |
| [#321](https://github.com/Rolilink/open-pty/issues/321) | La Parusía (parte) | Pan de Azúcar · `b2-3659` | Por ubicar | — |
| [#322](https://github.com/Rolilink/open-pty/issues/322) | San Antonio | Pan de Azúcar · `b2-3660` | [w1454674457](https://www.openstreetmap.org/way/1454674457) | [w559463923](https://www.openstreetmap.org/way/559463923) · 89 m |
| [#323](https://github.com/Rolilink/open-pty/issues/323) | Santa Rosa | Pan de Azúcar · `b2-3661` | [w1454674458](https://www.openstreetmap.org/way/1454674458) | — |
| [#324](https://github.com/Rolilink/open-pty/issues/324) | Barriada Luzcando | Urbanización Industrial · `b2-3665` | [w927157624](https://www.openstreetmap.org/way/927157624) | — |
| [#325](https://github.com/Rolilink/open-pty/issues/325) | Residencial El Bosque | Urbanización Industrial · `b2-3666` | [w700374985](https://www.openstreetmap.org/way/700374985) | — |
| [#326](https://github.com/Rolilink/open-pty/issues/326) | Urbanización Alto de La Montaña | Urbanización Industrial · `b2-3667` | Por ubicar | — |
| [#327](https://github.com/Rolilink/open-pty/issues/327) | Urbanización El Doral | Urbanización Industrial · `b2-3668` | Por ubicar | — |
| [#328](https://github.com/Rolilink/open-pty/issues/328) | Urbanización Industrial | Urbanización Industrial · `b2-3669` | Por ubicar | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 1,944 | `height` 8 · `levels` 1,574 · `facade` 0 · `roof` 9 · `roof_detail` 0 · `prior_refs` 16 · `partial_view` 1 |
| Volúmenes parciales | `part` | 15 | `height` 0 · `levels` 14 · `facade` 0 · `roof` 6 |
| Vías | `road` | 274 | `width` 0 · `paving` 39 · `lanes` 28 · `pedestrian` 0 · `pedestrian_width` 0 · `bicycle` 4 · `lighting` 0 · `directions` 87 · `width_paving_lanes` 0 · `none` 234 · `partial_view` 5 · `held_view` 1 |
| Ramales | `ramp` | 25 | `width` 0 · `paving` 7 · `lanes` 7 · `directions` 24 · `vertical` 0 |
| Recorridos a pie | `walk` | 169 | `width` 0 · `paving` 0 · `accessible` 0 · `lighting` 0 |
| Escaleras | `stairs` | 10 | `width` 0 · `accessible` 0 · `paving` 0 · `protection` 0 · `vertical` 0 |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 36 | `vertical` 36 · `width` 0 · `lighting` 0 · `protection` 0 · `held_view` 1 |
| Túneles | `tunnel` | 1 | `vertical` 1 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 23 | `crossing` 20 · `signal` 0 · `accessible` 0 · `lighting` 0 |
| Señales luminosas | `signal` | 3 | `signal` 3 · `accessible` 0 · `lighting` 0 |
| Transporte público | `transit` | 33 | `transport` 11 · `accessible` 2 · `lighting` 2 · `prior_refs` 1 · `partial_view` 1 |
| Parques y deporte | `park-sport` | 33 | `park` 33 · `accessible` 0 · `lighting` 0 |
| Vegetación | `vegetation` | 36 | `green` 30 · `trees` 0 |
| Red hídrica | `water` | 8 | `drain` 6 · `width` 0 · `vertical` 1 |
| Industria | `industry` | 38 | `roof` 1 · `height` 0 · `levels` 8 · `construction` 0 · `prior_refs` 2 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 9 unidades con posibles cubiertas, 0 que requieren un recorrido de borde, 0 para revisar el uso de suelo y 5 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
