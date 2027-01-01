[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#133](https://github.com/Rolilink/open-pty/issues/133) → [#141](https://github.com/Rolilink/open-pty/issues/141)

# San Francisco

Panamá · [r11381034](https://www.openstreetmap.org/relation/11381034) v16 · 25 barrios urbanos y 0 lugares adicionales · 14 de 25 con pista de ubicación

[5,864 puntos](objects.csv) · [167 manzanas](blocks.csv) · [1,596 trazas](streets.csv) · [40 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#141`. En el archivo descomprimido entra en `areas/133/141/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de San Francisco](../maps/districts/141.webp)

Según el INEC hay 22,823 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 2,278 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Follow Paitilla and Punta Pacífica through the Ocean Reef island links to Coco del Mar. Check Parque Omar, Atlapa and Cincuentenario separately from tower frontages.

### Secuencia

Check mapped paths, elevated-road separation and public entrances before adding furniture. Use paired views on the mall, park and signature towers. Both Ocean Reef island coastlines are inside the OSM San Francisco outline. The marina and a short private bridge use the supplementary marine study extent.

### Revisión independiente

Frames 24–26 show space under two layer-1 roads. Confirm pier assignments independently. The perimeter check against r11381034 v16 resolved island coverage, as recorded on the marina.

### A pie de calle

Each station has a visible break in the roadside edge: driveway aprons on Carrasquilla, a ground-side island beside a stacked road on Balboa and a raised divider beneath the pedestrian span on Brasil. Keep those treatments local. Individual bridge structures and the mall frontage require their own review. Trace pedestrian connections and road levels from both sides.

### Límites y casos especiales

Footway w48298501 lies 0.9 m from the CENTRO01 point and 9.1 m from the EDGE01 point. The eastern spur merits a separate access check. Gate ownership remains unresolved.

### Primeras tareas verificables

- [ ] Audit the marked unsignalized crossing and nearby one-way motorway link. Trace the crossing between both mapped walking endpoints and verify zero pedestrian connections onto the ramp unless supported by explicit topology. Hold curb details pending evidence. [n10282995701](https://www.openstreetmap.org/node/10282995701) · [w1124504381](https://www.openstreetmap.org/way/1124504381)
- [ ] Audit the Calle Otilla Jiminez Sarmiento residential bridge and nearby Boulevard Pacífica bridge approaches. Walk each mapped approach through its deck seam and record gaps. Verify sidewalk side relative to way direction on both boulevard spans and leave residential sidewalk coverage unresolved where untagged. [w369554209](https://www.openstreetmap.org/way/369554209) · [w301023165](https://www.openstreetmap.org/way/301023165) · [w369554205](https://www.openstreetmap.org/way/369554205)
- [ ] Check both Corredor Sur plan overlaps with the canal tagged tunnel and layer minus one. Verify the drainage line stays continuous below both road traces without a surface trench or shared node. Keep culvert invert and road grade unresolved until independently measured. [w254084128](https://www.openstreetmap.org/way/254084128) · [w26488074](https://www.openstreetmap.org/way/26488074) · [w26488152](https://www.openstreetmap.org/way/26488152)
- [ ] Check both island edges against the OSM outline, associate the marina with the additional marine scope and confirm each causeway endpoint. Leave water open between the two shores. Track public and private access separately. [w301023234](https://www.openstreetmap.org/way/301023234) · [w554936615](https://www.openstreetmap.org/way/554936615) · [w1488463345](https://www.openstreetmap.org/way/1488463345)

### Continuidad entre equipos

- **Interchange spanning teams** · 10 · `CR1263025920` · [#141](https://github.com/Rolilink/open-pty/issues/141), [#144](https://github.com/Rolilink/open-pty/issues/144), [#146](https://github.com/Rolilink/open-pty/issues/146). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Adjacent structures** · 2 · `Fw1315963721-w385314616` · [#140](https://github.com/Rolilink/open-pty/issues/140), [#141](https://github.com/Rolilink/open-pty/issues/141). Confirm linked parts, base volumes and actual party walls. A narrow gap does not imply a walkway. Preserve the original geometry until the relationship is verified.
- **Change of work area along the same way** · 49 · `Sw1053787340-3` · [#141](https://github.com/Rolilink/open-pty/issues/141), [#146](https://github.com/Rolilink/open-pty/issues/146). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 99 · `Tn10873535862` · [#141](https://github.com/Rolilink/open-pty/issues/141), [#144](https://github.com/Rolilink/open-pty/issues/144). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 111 · `J10873535862` · [#141](https://github.com/Rolilink/open-pty/issues/141), [#144](https://github.com/Rolilink/open-pty/issues/144). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 30 · `LX00135` · [#141](https://github.com/Rolilink/open-pty/issues/141), [#146](https://github.com/Rolilink/open-pty/issues/146). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J10873535862
~~~

## Parques y vegetación

Hay 14 entradas municipales de 2022 para este corregimiento. La comparación se hizo por nombre. Revisa la fecha, accesos y límites en fuentes actuales. Las jornadas de plantación orientan la selección de especies. Confirma el estado actual de cada ejemplar por separado.

[Inventario de parques y jornadas de plantación](GREEN.md) · [Dirección de Gestión Ambiental](https://www.datosabiertos.gob.pa/dataset/alcaldia-de-panama-mupa-direccion-de-gestion-ambiental) · CC0

~~~sh
python3 field.py park 141 --all
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#666](https://github.com/Rolilink/open-pty/issues/666) | Barriada Contraloría General | San Francisco · `b2-2347` | Por ubicar | — |
| [#667](https://github.com/Rolilink/open-pty/issues/667) | Boca La Caja | San Francisco · `b2-2348` | [n7784962741](https://www.openstreetmap.org/node/7784962741) | — |
| [#183](https://github.com/Rolilink/open-pty/issues/183) | Coco del Mar | San Francisco · `b2-2349` | [n7784937699](https://www.openstreetmap.org/node/7784937699) | [w619186383](https://www.openstreetmap.org/way/619186383) · 75 m |
| [#668](https://github.com/Rolilink/open-pty/issues/668) | Loma Alegre | San Francisco · `b2-2350` | [gn3705662](https://www.geonames.org/3705662/) | [w179831098](https://www.openstreetmap.org/way/179831098) · 156 m |
| [#669](https://github.com/Rolilink/open-pty/issues/669) | San Francisco | San Francisco · `b2-2351` | [n7784902490](https://www.openstreetmap.org/node/7784902490) | [w382351216](https://www.openstreetmap.org/way/382351216) · 48 m |
| [#670](https://github.com/Rolilink/open-pty/issues/670) | San Francisco de La Caleta | San Francisco · `b2-2352` | Por ubicar | — |
| [#671](https://github.com/Rolilink/open-pty/issues/671) | Villa Lilla | San Francisco · `b2-2355` | [n7784937698](https://www.openstreetmap.org/node/7784937698) | [w618973203](https://www.openstreetmap.org/way/618973203) · 64 m |
| [#672](https://github.com/Rolilink/open-pty/issues/672) | Villa Linda | San Francisco · `b2-2356` | Por ubicar | — |
| [#673](https://github.com/Rolilink/open-pty/issues/673) | Viña del Mar | San Francisco · `b2-2357` | Por ubicar | — |
| [#674](https://github.com/Rolilink/open-pty/issues/674) | Altos de Carrasquilla | Carrasquilla · `b2-2361` | [w386391315](https://www.openstreetmap.org/way/386391315) | [w223225987](https://www.openstreetmap.org/way/223225987) · 161 m |
| [#675](https://github.com/Rolilink/open-pty/issues/675) | Altos del Golf | Carrasquilla · `b2-2362` | [gn3714769](https://www.geonames.org/3714769/) | [w619186357](https://www.openstreetmap.org/way/619186357) · 156 m |
| [#676](https://github.com/Rolilink/open-pty/issues/676) | Carrasquilla | Carrasquilla · `b2-2363` | [gn3708002](https://www.geonames.org/3708002/) | — |
| [#677](https://github.com/Rolilink/open-pty/issues/677) | Residencial El Parque | Carrasquilla · `b2-2364` | [gn12246041](https://www.geonames.org/12246041/) | [w561370254](https://www.openstreetmap.org/way/561370254) · 148 m |
| [#678](https://github.com/Rolilink/open-pty/issues/678) | Urbanización Adson Wall | Carrasquilla · `b2-2365` | Por ubicar | — |
| [#679](https://github.com/Rolilink/open-pty/issues/679) | Villa del Golf | Carrasquilla · `b2-2366` | Por ubicar | — |
| [#680](https://github.com/Rolilink/open-pty/issues/680) | Villa Dora | Carrasquilla · `b2-2367` | Por ubicar | — |
| [#681](https://github.com/Rolilink/open-pty/issues/681) | Vista del Golf | Carrasquilla · `b2-2368` | [w1487312860](https://www.openstreetmap.org/way/1487312860) | — |
| [#682](https://github.com/Rolilink/open-pty/issues/682) | Nuevo Paitilla | Paitilla · `b2-2372` | Por ubicar | — |
| [#683](https://github.com/Rolilink/open-pty/issues/683) | Paitilla | Paitilla · `b2-2373` | [gn3703631](https://www.geonames.org/3703631/) | [w372145818](https://www.openstreetmap.org/way/372145818) · 8 m |
| [#684](https://github.com/Rolilink/open-pty/issues/684) | Punta Paitilla | Paitilla · `b2-2374` | [n641842892](https://www.openstreetmap.org/node/641842892) | [w179816280](https://www.openstreetmap.org/way/179816280) · 59 m |
| [#685](https://github.com/Rolilink/open-pty/issues/685) | San Sebastián | Paitilla · `b2-2375` | Por ubicar | — |
| [#187](https://github.com/Rolilink/open-pty/issues/187) | Ocean Reef Islands I | Punta Pacífica · `b2-2379` | Por ubicar | — |
| [#188](https://github.com/Rolilink/open-pty/issues/188) | Ocean Reef Islands II | Punta Pacífica · `b2-2380` | Por ubicar | — |
| [#686](https://github.com/Rolilink/open-pty/issues/686) | Punta Pacífica | Punta Pacífica · `b2-2381` | [n113116536](https://www.openstreetmap.org/node/113116536) | [w179816297](https://www.openstreetmap.org/way/179816297) · 13 m |
| [#687](https://github.com/Rolilink/open-pty/issues/687) | Residencial Gold Point | Punta Pacífica · `b2-2382` | [w384900357](https://www.openstreetmap.org/way/384900357) | [w26486932](https://www.openstreetmap.org/way/26486932) · 91 m |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 2,278 | `height` 21 · `levels` 665 · `facade` 1 · `roof` 18 · `roof_detail` 0 · `prior_refs` 69 · `held_view` 1 · `partial_view` 1 |
| Volúmenes parciales | `part` | 144 | `height` 0 · `levels` 129 · `facade` 1 · `roof` 10 |
| Vías | `road` | 1,140 | `width` 0 · `paving` 398 · `lanes` 128 · `pedestrian` 16 · `pedestrian_width` 0 · `bicycle` 0 · `lighting` 26 · `directions` 462 · `width_paving_lanes` 0 · `none` 729 · `prior_refs` 1 · `partial_view` 14 · `held_view` 1 |
| Ramales | `ramp` | 70 | `width` 0 · `paving` 50 · `lanes` 12 · `directions` 70 · `vertical` 9 · `prior_refs` 1 |
| Recorridos a pie | `walk` | 169 | `width` 0 · `paving` 15 · `accessible` 1 · `lighting` 5 · `prior_refs` 1 |
| Escaleras | `stairs` | 24 | `width` 0 · `accessible` 0 · `paving` 0 · `protection` 3 · `vertical` 9 |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 55 | `vertical` 55 · `width` 0 · `lighting` 0 · `protection` 0 · `prior_refs` 2 · `partial_view` 1 |
| Túneles | `tunnel` | 13 | `vertical` 13 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 106 | `crossing` 96 · `signal` 7 · `accessible` 7 · `lighting` 0 |
| Señales luminosas | `signal` | 43 | `signal` 43 · `accessible` 0 · `lighting` 0 |
| Transporte público | `transit` | 51 | `transport` 49 · `accessible` 0 · `lighting` 10 |
| Parques y deporte | `park-sport` | 183 | `park` 183 · `accessible` 0 · `lighting` 3 · `held_view` 1 · `prior_refs` 4 |
| Vegetación | `vegetation` | 411 | `green` 340 · `trees` 1 |
| Red hídrica | `water` | 22 | `drain` 8 · `width` 0 · `vertical` 1 |
| Industria | `industry` | 28 | `roof` 0 · `height` 1 · `levels` 2 · `construction` 0 · `prior_refs` 2 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 118 unidades con posibles cubiertas, 15 que requieren un recorrido de borde, 9 para revisar el uso de suelo y 25 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
