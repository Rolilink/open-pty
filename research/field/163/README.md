[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#137](https://github.com/Rolilink/open-pty/issues/137) → [#163](https://github.com/Rolilink/open-pty/issues/163)

# Belisario Porras

San Miguelito · [r11482888](https://www.openstreetmap.org/relation/11482888) v10 · 24 barrios urbanos y 0 lugares adicionales · 8 de 24 con pista de ubicación

[1,498 puntos](objects.csv) · [30 manzanas](blocks.csv) · [945 trazas](streets.csv) · [25 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#163`. En el archivo descomprimido entra en `areas/137/163/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Belisario Porras](../maps/districts/163.webp)

Según el INEC hay 13,283 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 354 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Trace Samaria, Don Bosco and the slopes toward Tinajitas. Inspect mapped stairs at both ends and compare the local street pattern before extending procedural detail.

### Secuencia

Start with street and path connections, especially both ends of Vereda B and crossings where plan intersections leave grade unresolved. Use the mall and plaza street faces as individual landmarks because opposite approaches reveal different relief. Keep the bus platform and elevated Metro separate, and leave transfer routes, engineered elevations and unseen elevations of buildings on hold.

### Revisión independiente

Frames 4–6 all come from west of Los Andes Mall. Only Plaza Ojo de Agua has approaches from opposite ends of the same frontage in 10 and 12. The mall's adjoining volumes and the bus station's vertical connections remain unresolved.

### A pie de calle

At these stations, treat walking links and changes in grade as local features. The Louis Martinz views support short apron and bank transitions. The unnamed tertiary has contrasting open and retained edges in views of uncertain overlap. The unnamed residential pair contrasts a parking edge with a landscaped corner and gives no shared frontage rule. The district's mapped stairs and drains are leads. Check the landings, road connections and runoff at each site before extending a treatment.

### Límites y casos especiales

The sample now covers both sides of Los Andes Mall. The east bays do not establish continuity with the west corner or ownership of adjacent volumes.

### Primeras tareas verificables

- [ ] Trace both Vereda B stair segments through any intermediate landing. Record the path or street connection at each end and flag any gap or unsupported landing grade before joining segments. [w1287434624](https://www.openstreetmap.org/way/1287434624) · [w1287434628](https://www.openstreetmap.org/way/1287434628)
- [ ] Audit the two marked uncontrolled crossing nodes. Identify the carriageway and pedestrian endpoints for each, and confirm any shared refuge before linking them into a continuous route. Leave curb-ramp details open without views. [n12691487030](https://www.openstreetmap.org/node/12691487030) · [n12691487031](https://www.openstreetmap.org/node/12691487031)
- [ ] Check Calle Turin at the flagged stream intersection. Preserve the tagged one-lane, two-way alignment and require both approaches plus a section verifying road and channel continuity before assigning a ford, culvert or bridge. [w179978301](https://www.openstreetmap.org/way/179978301) · [w584276883](https://www.openstreetmap.org/way/584276883)
- [ ] Audit the concrete footway tagged 10% incline and bicycle=no. Compare its endpoint connections and longitudinal profile with the pinned terrain, record any mismatch, and verify routing retains the bicycle restriction. [w560350665](https://www.openstreetmap.org/way/560350665)

### Continuidad entre equipos

- **Interchange spanning teams** · 6 · `CR1124445327` · [#163](https://github.com/Rolilink/open-pty/issues/163), [#169](https://github.com/Rolilink/open-pty/issues/169). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Adjacent structures** · 1 · `Fw533186421-w533186424` · [#163](https://github.com/Rolilink/open-pty/issues/163), [#169](https://github.com/Rolilink/open-pty/issues/169). Confirm linked parts, base volumes and actual party walls. A narrow gap does not imply a walkway. Preserve the original geometry until the relationship is verified.
- **Change of work area along the same way** · 23 · `Sw1256708792-2` · [#163](https://github.com/Rolilink/open-pty/issues/163), [#169](https://github.com/Rolilink/open-pty/issues/169). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 51 · `Tn11731400040` · [#163](https://github.com/Rolilink/open-pty/issues/163), [#168](https://github.com/Rolilink/open-pty/issues/168). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 85 · `J11099850133` · [#163](https://github.com/Rolilink/open-pty/issues/163), [#169](https://github.com/Rolilink/open-pty/issues/169). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 36 · `LX00415` · [#163](https://github.com/Rolilink/open-pty/issues/163), [#168](https://github.com/Rolilink/open-pty/issues/168). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J11099850133
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#219](https://github.com/Rolilink/open-pty/issues/219) | Altos del Mirador | Samaria · `b2-3500` | Por ubicar | — |
| [#220](https://github.com/Rolilink/open-pty/issues/220) | Río Palomo | Samaria · `b2-3501` | Por ubicar | — |
| [#182](https://github.com/Rolilink/open-pty/issues/182) | Samaria | Samaria · `b2-3502` | [n4680859140](https://www.openstreetmap.org/node/4680859140) | [w179978224](https://www.openstreetmap.org/way/179978224) · 154 m |
| [#221](https://github.com/Rolilink/open-pty/issues/221) | Sinaí | Samaria · `b2-3503` | Por ubicar | — |
| [#222](https://github.com/Rolilink/open-pty/issues/222) | Cerro Batea (parte) | Cerro Batea · `b2-3507` | [gn12246022](https://www.geonames.org/12246022/) | [w762956138](https://www.openstreetmap.org/way/762956138) · 44 m |
| [#223](https://github.com/Rolilink/open-pty/issues/223) | Alta Vista | Don Bosco · `b2-3510` | [gn12246023](https://www.geonames.org/12246023/) | — |
| [#224](https://github.com/Rolilink/open-pty/issues/224) | Altos de Don Bosco | Don Bosco · `b2-3511` | Por ubicar | — |
| [#225](https://github.com/Rolilink/open-pty/issues/225) | Altos de La Esperanza | Don Bosco · `b2-3512` | Por ubicar | — |
| [#226](https://github.com/Rolilink/open-pty/issues/226) | Don Bosco | Don Bosco · `b2-3513` | [gn12246024](https://www.geonames.org/12246024/) | — |
| [#227](https://github.com/Rolilink/open-pty/issues/227) | San Martin | Don Bosco · `b2-3514` | [n5410629661](https://www.openstreetmap.org/node/5410629661) | — |
| [#228](https://github.com/Rolilink/open-pty/issues/228) | Fuentes de Mallorca Park | Mallorca Park · `b2-3518` | Por ubicar | — |
| [#229](https://github.com/Rolilink/open-pty/issues/229) | Fuentes de Mallorca Park II | Mallorca Park · `b2-3519` | [w1307167636](https://www.openstreetmap.org/way/1307167636) · variante | — |
| [#230](https://github.com/Rolilink/open-pty/issues/230) | Mallorca Park Gardens | Mallorca Park · `b2-3520` | Por ubicar | — |
| [#231](https://github.com/Rolilink/open-pty/issues/231) | Mallorca Park Gardens II | Mallorca Park · `b2-3521` | [w1307167638](https://www.openstreetmap.org/way/1307167638) · variante | — |
| [#232](https://github.com/Rolilink/open-pty/issues/232) | Mallorca Park Village | Mallorca Park · `b2-3522` | [w1307167641](https://www.openstreetmap.org/way/1307167641) · variante | — |
| [#233](https://github.com/Rolilink/open-pty/issues/233) | P.H. Calas de Mallorca | Mallorca Park · `b2-3523` | [w1307167630](https://www.openstreetmap.org/way/1307167630) | — |
| [#234](https://github.com/Rolilink/open-pty/issues/234) | Barriada San José | Pan de Azúcar · `b2-3527` | Por ubicar | — |
| [#235](https://github.com/Rolilink/open-pty/issues/235) | Colinas de San José | Pan de Azúcar · `b2-3528` | Por ubicar | — |
| [#236](https://github.com/Rolilink/open-pty/issues/236) | La Victoria | Pan de Azúcar · `b2-3529` | Por ubicar | — |
| [#237](https://github.com/Rolilink/open-pty/issues/237) | Nuevo Veranillo (parte) | Pan de Azúcar · `b2-3530` | [gn12280272](https://www.geonames.org/12280272/) | [w563407934](https://www.openstreetmap.org/way/563407934) · 176 m |
| [#238](https://github.com/Rolilink/open-pty/issues/238) | Quintas de San José | Pan de Azúcar · `b2-3531` | Por ubicar | — |
| [#239](https://github.com/Rolilink/open-pty/issues/239) | Residencial San José | Pan de Azúcar · `b2-3532` | Por ubicar | — |
| [#240](https://github.com/Rolilink/open-pty/issues/240) | San José (parte) | Pan de Azúcar · `b2-3533` | [w1288077000](https://www.openstreetmap.org/way/1288077000) | [w1317721363](https://www.openstreetmap.org/way/1317721363) · 47 m |
| [#241](https://github.com/Rolilink/open-pty/issues/241) | Tinajitas (parte) | San Isidro · `b2-3537` | Por ubicar | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 354 | `height` 5 · `levels` 121 · `facade` 2 · `roof` 2 · `roof_detail` 2 · `partial_view` 3 |
| Volúmenes parciales | `part` | 0 | Sin registros |
| Vías | `road` | 548 | `width` 0 · `paving` 20 · `lanes` 11 · `pedestrian` 0 · `pedestrian_width` 0 · `bicycle` 0 · `lighting` 0 · `directions` 65 · `width_paving_lanes` 0 · `none` 528 · `partial_view` 5 · `held_view` 2 |
| Ramales | `ramp` | 8 | `width` 0 · `paving` 4 · `lanes` 0 · `directions` 6 · `vertical` 0 |
| Recorridos a pie | `walk` | 365 | `width` 1 · `paving` 2 · `accessible` 1 · `lighting` 0 |
| Escaleras | `stairs` | 67 | `width` 1 · `accessible` 1 · `paving` 0 · `protection` 0 · `vertical` 0 |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 34 | `vertical` 34 · `width` 0 · `lighting` 0 · `protection` 0 |
| Túneles | `tunnel` | 0 | Sin registros |
| Cruces | `crossing` | 3 | `crossing` 3 · `signal` 0 · `accessible` 0 · `lighting` 0 |
| Señales luminosas | `signal` | 1 | `signal` 1 · `accessible` 0 · `lighting` 0 |
| Transporte público | `transit` | 52 | `transport` 20 · `accessible` 18 · `lighting` 0 · `partial_view` 1 |
| Parques y deporte | `park-sport` | 25 | `park` 25 · `accessible` 0 · `lighting` 0 |
| Vegetación | `vegetation` | 14 | `green` 7 · `trees` 0 |
| Red hídrica | `water` | 12 | `drain` 12 · `width` 0 · `vertical` 0 |
| Industria | `industry` | 28 | `roof` 0 · `height` 2 · `levels` 16 · `construction` 0 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 23 unidades con posibles cubiertas, 6 que requieren un recorrido de borde, 0 para revisar el uso de suelo y 1 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
