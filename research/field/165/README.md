[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#137](https://github.com/Rolilink/open-pty/issues/137) → [#165](https://github.com/Rolilink/open-pty/issues/165)

# Mateo Iturralde

San Miguelito · [r8389284](https://www.openstreetmap.org/relation/8389284) v4 · 6 barrios urbanos y 0 lugares adicionales · 2 de 6 con pista de ubicación

[271 puntos](objects.csv) · [26 manzanas](blocks.csv) · [178 trazas](streets.csv) · [19 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#165`. En el archivo descomprimido entra en `areas/137/165/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Mateo Iturralde](../maps/districts/165.webp)

Según el INEC hay 3,044 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 51 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Walk the transition from Paraíso and San Miguel into Villa Guadalupe. Check stepped paths, drainage and the grade at each street exit.

### Secuencia

Start with Avenida Domingo Díaz and the Las Colinas transfer, where opposing views and tagged links help separate pedestrian approaches, roads and elevated rail. Then match the stadium frontage and audit Circunvalación's crossings independently of its vehicle deck. Follow residential paths to their street exits using estimated grade as a screening tool. Keep the school on a visual hold pending a matched view.

### Revisión independiente

Frame 30 identifies the stadium wall. The canopy beside it could serve Paraiso across the avenue in frame 36. Trace the shared crossing once across issues 165 and 166. The 2024 and 2026 views leave the landing and present access uncertain.

### A pie de calle

The samples show three different street edges at changes in grade. The western Circunvalación views show paired barriers, the Villa Guadalupe junction shows a bank and a curb with different treatments on each side, and the Calle K pair gives only tentative frontage clues. Limit every treatment to its checked reach. Verify barrier ends, path landings and runoff with side views before extending anything.

### Límites y casos especiales

The south perimeter views show residential frontage. School identification, the northwest gate and the entrance grade remain unresolved.

### Primeras tareas verificables

- [ ] Audit Las Colinas transfers from the tagged Puerta 1 bus stop. Trace the layer 1 footbridge to its actual landings and the covered parking aisle to its portals. Require explicit endpoints and zero pedestrian shortcuts through the vehicle passage. [w1258747172](https://www.openstreetmap.org/way/1258747172) · [w1299505012](https://www.openstreetmap.org/way/1299505012) · [n12773001426](https://www.openstreetmap.org/node/12773001426)
- [ ] Audit the three tagged uncontrolled crossing nodes and adjacent one-way links separately. Require a match to each crossed carriageway and sidewalk endpoint before connecting walking routes. Hold the crossing markings and any refuge geometry pending a matched view. [n11701386414](https://www.openstreetmap.org/node/11701386414) · [n11731399392](https://www.openstreetmap.org/node/11731399392) · [n11731399393](https://www.openstreetmap.org/node/11731399393) · [w387031494](https://www.openstreetmap.org/way/387031494) · [w387031495](https://www.openstreetmap.org/way/387031495)
- [ ] Profile the four listed footway-road junctions at Vereda E, Calle F, Circunvalación and Calle los Abanicos against pinned display grade. For each, record whether the street exit meets the modeled grade and flag apparent roof returns, breaks and drainage constraints for a ground view before assigning steps or ramps. [w1156807959](https://www.openstreetmap.org/way/1156807959) · [w179854706](https://www.openstreetmap.org/way/179854706) · [w621230307](https://www.openstreetmap.org/way/621230307) · [w1156807961](https://www.openstreetmap.org/way/1156807961) · [w1262290356](https://www.openstreetmap.org/way/1262290356) · [w179854694](https://www.openstreetmap.org/way/179854694)
- [ ] Check both approaches to the tagged marked crossing with raised kerb and no island. Until paired kerb views establish usable transitions, keep step-free routing unresolved and verify the scene adds neither a refuge nor a flush transition by default. [n12815935523](https://www.openstreetmap.org/node/12815935523)

### Continuidad entre equipos

- **Interchange spanning teams** · 2 · `CR1262286618` · [#164](https://github.com/Rolilink/open-pty/issues/164), [#165](https://github.com/Rolilink/open-pty/issues/165). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Adjacent structures** · 1 · `Fw1324840697-w684868253` · [#165](https://github.com/Rolilink/open-pty/issues/165), [#166](https://github.com/Rolilink/open-pty/issues/166). Confirm linked parts, base volumes and actual party walls. A narrow gap does not imply a walkway. Preserve the original geometry until the relationship is verified.
- **Change of work area along the same way** · 27 · `Sw1258747172-2` · [#165](https://github.com/Rolilink/open-pty/issues/165), [#166](https://github.com/Rolilink/open-pty/issues/166). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 35 · `Tn12669284903` · [#164](https://github.com/Rolilink/open-pty/issues/164), [#165](https://github.com/Rolilink/open-pty/issues/165). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 37 · `J11624365293` · [#164](https://github.com/Rolilink/open-pty/issues/164), [#165](https://github.com/Rolilink/open-pty/issues/165). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 18 · `LX00473` · [#164](https://github.com/Rolilink/open-pty/issues/164), [#165](https://github.com/Rolilink/open-pty/issues/165). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J11624365293
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#309](https://github.com/Rolilink/open-pty/issues/309) | Paraíso | Paraíso · `b2-3634` | [gn12280270](https://www.geonames.org/12280270/) | — |
| [#310](https://github.com/Rolilink/open-pty/issues/310) | San Miguel | Paraíso · `b2-3635` | [w1454553618](https://www.openstreetmap.org/way/1454553618) | — |
| [#311](https://github.com/Rolilink/open-pty/issues/311) | San Pancracio | Paraíso · `b2-3636` | Por ubicar | — |
| [#312](https://github.com/Rolilink/open-pty/issues/312) | Altos del Cristo (parte) | Pan de Azúcar · `b2-3640` | Por ubicar | — |
| [#313](https://github.com/Rolilink/open-pty/issues/313) | La Parusía (parte) | Pan de Azúcar · `b2-3641` | Por ubicar | — |
| [#314](https://github.com/Rolilink/open-pty/issues/314) | Villa Guadalupe (parte) | Villa Guadalupe · `b2-3645` | Por ubicar | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 51 | `height` 0 · `levels` 30 · `facade` 0 · `roof` 0 · `roof_detail` 0 · `prior_refs` 3 · `partial_view` 1 |
| Volúmenes parciales | `part` | 0 | Sin registros |
| Vías | `road` | 138 | `width` 0 · `paving` 7 · `lanes` 13 · `pedestrian` 0 · `pedestrian_width` 0 · `bicycle` 0 · `lighting` 0 · `directions` 12 · `width_paving_lanes` 0 · `none` 123 · `partial_view` 3 · `held_view` 1 |
| Ramales | `ramp` | 3 | `width` 0 · `paving` 0 · `lanes` 1 · `directions` 3 · `vertical` 0 |
| Recorridos a pie | `walk` | 34 | `width` 0 · `paving` 0 · `accessible` 0 · `lighting` 0 |
| Escaleras | `stairs` | 7 | `width` 0 · `accessible` 0 · `paving` 0 · `protection` 0 · `vertical` 0 |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 2 | `vertical` 2 · `width` 0 · `lighting` 0 · `protection` 0 · `partial_view` 1 |
| Túneles | `tunnel` | 1 | `vertical` 1 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 10 | `crossing` 7 · `signal` 0 · `accessible` 1 · `lighting` 0 |
| Señales luminosas | `signal` | 0 | Sin registros |
| Transporte público | `transit` | 9 | `transport` 7 · `accessible` 1 · `lighting` 1 · `partial_view` 1 |
| Parques y deporte | `park-sport` | 9 | `park` 9 · `accessible` 0 · `lighting` 0 · `partial_view` 1 |
| Vegetación | `vegetation` | 0 | Sin registros |
| Red hídrica | `water` | 0 | Sin registros |
| Industria | `industry` | 2 | `roof` 0 · `height` 0 · `levels` 0 · `construction` 0 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 26 unidades con posibles cubiertas, 0 que requieren un recorrido de borde, 0 para revisar el uso de suelo y 0 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
