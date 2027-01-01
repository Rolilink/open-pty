[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#137](https://github.com/Rolilink/open-pty/issues/137) → [#164](https://github.com/Rolilink/open-pty/issues/164)

# José Domingo Espinar

San Miguelito · [r11482967](https://www.openstreetmap.org/relation/11482967) v6 · 67 barrios urbanos y 0 lugares adicionales · 13 de 67 con pista de ubicación

[2,491 puntos](objects.csv) · [167 manzanas](blocks.csv) · [1,104 trazas](streets.csv) · [32 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#164`. En el archivo descomprimido entra en `areas/137/164/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de José Domingo Espinar](../maps/districts/164.webp)

Según el INEC hay 13,797 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 1,075 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Check Villa Lucre, La Pulida, El Crisol and the Line 2 approaches. Compare the entrances of shopping plazas and both sides of Domingo Díaz.

### Secuencia

Start at the Río Matías Hernández crossing and trace road, footway and rail separately before reviewing Villa Lucre access. Keep the pinned terrain as estimated context and check road and bank grades independently. Then verify the El Crisol park frontage and La Pulida walking links. Review Portoalegre last because the clearest tower view leaves the other returns and podium access unresolved.

### Revisión independiente

The overview lists distinct road and footway crossings of Río Matías Hernández. Frames 19–21 emphasize the elevated railway and leave the abutments unseen. GLO-30 includes roofs and vegetation, so the sampled display grades cannot settle deck heights or park slopes.

### A pie de calle

At Villa Lucre and Circunvalación the views distinguish curb, green strip and the frontage or platform behind it. Villa Lucre has a shaded residential bend, while Circunvalación needs separate transit and parallel-road edges. Calle 4ta gives no transferable frontage cue. Restrict variation to matched edges within each sample. Use the district's crossing, bicycle and drainage tags to guide checks of curb breaks and outlets. Confirm stop shade at the boarding edge and verify access connections on foot.

### Primeras tareas verificables

- [ ] Audit the two mapped Villa Lucre crossings and nearby steps. Trace each crossing from curb to curb and verify each landing meets a pedestrian way. Flag isolated ends and hold ramps or signal hardware without direct evidence. [n11541189926](https://www.openstreetmap.org/node/11541189926) · [n11541189928](https://www.openstreetmap.org/node/11541189928) · [w1324872928](https://www.openstreetmap.org/way/1324872928)
- [ ] Section the Río Matías Hernández at the layer-1 road and footway crossings. Verify continuous channel and independent pedestrian routing onto both banks, with zero channel blockage by terrain pads. Keep water level, estimated bank grade and deck elevation distinct. [w29408106](https://www.openstreetmap.org/way/29408106) · [w1294780851](https://www.openstreetmap.org/way/1294780851) · [w81816516](https://www.openstreetmap.org/way/81816516)
- [ ] Audit Calle 1a and Calle 2a La Pulida as residential ways tagged foot=yes. Check connector topology against the pinned OSM ways and plot grade along each approach. Flag pavement breaks, disconnected links and unknown sidewalk provision. [w179886817](https://www.openstreetmap.org/way/179886817) · [w179886820](https://www.openstreetmap.org/way/179886820)
- [ ] Audit the one-level Centro Comercial Punta Fresca footprint against adjacent street and access lines. Require a matched street-level photo and a second angle tying each proposed entrance to its own frontage. Hold door geometry and driveway grades until matched. [w1306651531](https://www.openstreetmap.org/way/1306651531)

### Continuidad entre equipos

- **Interchange spanning teams** · 12 · `CR1119412507` · [#164](https://github.com/Rolilink/open-pty/issues/164), [#170](https://github.com/Rolilink/open-pty/issues/170). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Adjacent structures** · 5 · `Fw1324862089-w1324862090` · [#145](https://github.com/Rolilink/open-pty/issues/145), [#164](https://github.com/Rolilink/open-pty/issues/164). Confirm linked parts, base volumes and actual party walls. A narrow gap does not imply a walkway. Preserve the original geometry until the relationship is verified.
- **Change of work area along the same way** · 75 · `Sw1016469980-2` · [#164](https://github.com/Rolilink/open-pty/issues/164), [#167](https://github.com/Rolilink/open-pty/issues/167). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 99 · `Tn12669284903` · [#164](https://github.com/Rolilink/open-pty/issues/164), [#165](https://github.com/Rolilink/open-pty/issues/165). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 95 · `J10282811068` · [#164](https://github.com/Rolilink/open-pty/issues/164), [#167](https://github.com/Rolilink/open-pty/issues/167). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 60 · `LX00078` · [#164](https://github.com/Rolilink/open-pty/issues/164), [#167](https://github.com/Rolilink/open-pty/issues/167). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J10282811068
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#242](https://github.com/Rolilink/open-pty/issues/242) | Auto Motor | Villa Guadalupe · `b2-3543` | Por ubicar | — |
| [#243](https://github.com/Rolilink/open-pty/issues/243) | Cristo Rey | Villa Guadalupe · `b2-3544` | [w1454667323](https://www.openstreetmap.org/way/1454667323) | [w666708773](https://www.openstreetmap.org/way/666708773) · 55 m |
| [#244](https://github.com/Rolilink/open-pty/issues/244) | Las 600 | Villa Guadalupe · `b2-3545` | Por ubicar | — |
| [#245](https://github.com/Rolilink/open-pty/issues/245) | Villa Guadalupe (parte) | Villa Guadalupe · `b2-3546` | [gn3700078](https://www.geonames.org/3700078/) | [w563407928](https://www.openstreetmap.org/way/563407928) · 137 m |
| [#246](https://github.com/Rolilink/open-pty/issues/246) | Urbanización Altos de La Pulida | Urbanización La Pulida · `b2-3550` | Por ubicar | — |
| [#247](https://github.com/Rolilink/open-pty/issues/247) | Urbanización Colonia Las Lomas | Urbanización La Pulida · `b2-3551` | [w1249685941](https://www.openstreetmap.org/way/1249685941) | [w81816513](https://www.openstreetmap.org/way/81816513) · 177 m |
| [#248](https://github.com/Rolilink/open-pty/issues/248) | Urbanización La Pulida | Urbanización La Pulida · `b2-3552` | Por ubicar | — |
| [#249](https://github.com/Rolilink/open-pty/issues/249) | Alta Villa | Villa Lucre · `b2-3555` | Por ubicar | — |
| [#250](https://github.com/Rolilink/open-pty/issues/250) | Altos de San Rafael | Villa Lucre · `b2-3556` | [w1546626280](https://www.openstreetmap.org/way/1546626280) | [w621537377](https://www.openstreetmap.org/way/621537377) · 144 m |
| [#251](https://github.com/Rolilink/open-pty/issues/251) | Altos de Villa Lucre | Villa Lucre · `b2-3557` | Por ubicar | — |
| [#252](https://github.com/Rolilink/open-pty/issues/252) | Colinas del Boulevard | Villa Lucre · `b2-3558` | Por ubicar | — |
| [#253](https://github.com/Rolilink/open-pty/issues/253) | Las Quintas de Villa Lucre | Villa Lucre · `b2-3559` | Por ubicar | — |
| [#254](https://github.com/Rolilink/open-pty/issues/254) | Mirador Hills | Villa Lucre · `b2-3560` | Por ubicar | — |
| [#255](https://github.com/Rolilink/open-pty/issues/255) | Paseo del Valle | Villa Lucre · `b2-3561` | Por ubicar | — |
| [#256](https://github.com/Rolilink/open-pty/issues/256) | Paseo Real | Villa Lucre · `b2-3562` | Por ubicar | — |
| [#257](https://github.com/Rolilink/open-pty/issues/257) | P.H. Villa Lucía | Villa Lucre · `b2-3563` | [w1548984155](https://www.openstreetmap.org/way/1548984155) | — |
| [#258](https://github.com/Rolilink/open-pty/issues/258) | P.H. Vista del Valle | Villa Lucre · `b2-3564` | Por ubicar | — |
| [#259](https://github.com/Rolilink/open-pty/issues/259) | Tierra Alta | Villa Lucre · `b2-3565` | Por ubicar | — |
| [#260](https://github.com/Rolilink/open-pty/issues/260) | Villa de Las Azores | Villa Lucre · `b2-3566` | Por ubicar | — |
| [#261](https://github.com/Rolilink/open-pty/issues/261) | Villa Lucre | Villa Lucre · `b2-3567` | Por ubicar | — |
| [#262](https://github.com/Rolilink/open-pty/issues/262) | Vista Alta | Villa Lucre · `b2-3568` | Por ubicar | — |
| [#263](https://github.com/Rolilink/open-pty/issues/263) | Vista del Valle | Villa Lucre · `b2-3569` | Por ubicar | — |
| [#264](https://github.com/Rolilink/open-pty/issues/264) | Vista Verde | Villa Lucre · `b2-3570` | Por ubicar | — |
| [#265](https://github.com/Rolilink/open-pty/issues/265) | Altos de La Primavera | Urbanización El Crisol · `b2-3574` | Por ubicar | — |
| [#266](https://github.com/Rolilink/open-pty/issues/266) | La Felicidad | Urbanización El Crisol · `b2-3575` | Por ubicar | — |
| [#267](https://github.com/Rolilink/open-pty/issues/267) | Mystic Valley | Urbanización El Crisol · `b2-3576` | [n8921109547](https://www.openstreetmap.org/node/8921109547) · variante | — |
| [#268](https://github.com/Rolilink/open-pty/issues/268) | P.H. Roca Park | Urbanización El Crisol · `b2-3577` | Por ubicar | — |
| [#269](https://github.com/Rolilink/open-pty/issues/269) | Residencial El Crisol | Urbanización El Crisol · `b2-3578` | Por ubicar | — |
| [#270](https://github.com/Rolilink/open-pty/issues/270) | Urbanización Altos del Crisol | Urbanización El Crisol · `b2-3579` | Por ubicar | — |
| [#271](https://github.com/Rolilink/open-pty/issues/271) | Urbanización El Crisol | Urbanización El Crisol · `b2-3580` | Por ubicar | — |
| [#272](https://github.com/Rolilink/open-pty/issues/272) | Urbanización El Pináculo No.1 | Urbanización El Crisol · `b2-3581` | Por ubicar | — |
| [#273](https://github.com/Rolilink/open-pty/issues/273) | Urbanización La Primavera | Urbanización El Crisol · `b2-3582` | Por ubicar | — |
| [#274](https://github.com/Rolilink/open-pty/issues/274) | Urbanización La Pulida No.1 | Urbanización El Crisol · `b2-3583` | Por ubicar | — |
| [#275](https://github.com/Rolilink/open-pty/issues/275) | Urbanización La Pulida No.2 | Urbanización El Crisol · `b2-3584` | Por ubicar | — |
| [#276](https://github.com/Rolilink/open-pty/issues/276) | Urbanización Los Caciques | Urbanización El Crisol · `b2-3585` | [n6532202963](https://www.openstreetmap.org/node/6532202963) | — |
| [#277](https://github.com/Rolilink/open-pty/issues/277) | Alta Terra | Urbanización Colinas Dorasol · `b2-3589` | Por ubicar | — |
| [#278](https://github.com/Rolilink/open-pty/issues/278) | Barriada Altos de La Castellana | Urbanización Colinas Dorasol · `b2-3590` | Por ubicar | — |
| [#279](https://github.com/Rolilink/open-pty/issues/279) | Bosque de Castilla | Urbanización Colinas Dorasol · `b2-3591` | Por ubicar | — |
| [#280](https://github.com/Rolilink/open-pty/issues/280) | Las Quintas de Gratamira | Urbanización Colinas Dorasol · `b2-3592` | Por ubicar | — |
| [#281](https://github.com/Rolilink/open-pty/issues/281) | Loma Brown | Urbanización Colinas Dorasol · `b2-3593` | Por ubicar | — |
| [#282](https://github.com/Rolilink/open-pty/issues/282) | Mirador del Pacifico | Urbanización Colinas Dorasol · `b2-3594` | Por ubicar | — |
| [#283](https://github.com/Rolilink/open-pty/issues/283) | Mystic Hills | Urbanización Colinas Dorasol · `b2-3595` | Por ubicar | — |
| [#284](https://github.com/Rolilink/open-pty/issues/284) | Sun Village (parte) | Urbanización Colinas Dorasol · `b2-3596` | Por ubicar | — |
| [#285](https://github.com/Rolilink/open-pty/issues/285) | Urbanización Alta Vista | Urbanización Colinas Dorasol · `b2-3597` | Por ubicar | — |
| [#286](https://github.com/Rolilink/open-pty/issues/286) | Urbanización Altos del Crisol II | Urbanización Colinas Dorasol · `b2-3598` | Por ubicar | — |
| [#287](https://github.com/Rolilink/open-pty/issues/287) | Urbanización Colinas de Nazareth | Urbanización Colinas Dorasol · `b2-3599` | Por ubicar | — |
| [#288](https://github.com/Rolilink/open-pty/issues/288) | Urbanización Colinas Dorasol | Urbanización Colinas Dorasol · `b2-3602` | Por ubicar | — |
| [#289](https://github.com/Rolilink/open-pty/issues/289) | Urbanización El Pináculo No.2 | Urbanización Colinas Dorasol · `b2-3603` | Por ubicar | — |
| [#290](https://github.com/Rolilink/open-pty/issues/290) | Urbanización Santa Pera | Urbanización Colinas Dorasol · `b2-3604` | [gn3701154](https://www.geonames.org/3701154/) · variante | — |
| [#291](https://github.com/Rolilink/open-pty/issues/291) | Villa Verónica | Urbanización Colinas Dorasol · `b2-3605` | [w387411406](https://www.openstreetmap.org/way/387411406) | — |
| [#292](https://github.com/Rolilink/open-pty/issues/292) | Villas de Cerro Lindo | Urbanización Colinas Dorasol · `b2-3606` | Por ubicar | — |
| [#293](https://github.com/Rolilink/open-pty/issues/293) | La Arboleda del Golf (parte) | Urbanización Colinas del Golf · `b2-3610` | Por ubicar | — |
| [#294](https://github.com/Rolilink/open-pty/issues/294) | Lomas del Golf | Urbanización Colinas del Golf · `b2-3611` | [w1308541297](https://www.openstreetmap.org/way/1308541297) | [w620430319](https://www.openstreetmap.org/way/620430319) · 83 m |
| [#295](https://github.com/Rolilink/open-pty/issues/295) | Residencial Quintas de Monticello | Urbanización Colinas del Golf · `b2-3612` | Por ubicar | — |
| [#296](https://github.com/Rolilink/open-pty/issues/296) | Residencial Quintas de Monticello II | Urbanización Colinas del Golf · `b2-3613` | [w1249444914](https://www.openstreetmap.org/way/1249444914) | [w860236668](https://www.openstreetmap.org/way/860236668) · 113 m |
| [#297](https://github.com/Rolilink/open-pty/issues/297) | Urbanización Colinas del Golf | Urbanización Colinas del Golf · `b2-3614` | [w1308541300](https://www.openstreetmap.org/way/1308541300) | [w1259106988](https://www.openstreetmap.org/way/1259106988) · 199 m |
| [#298](https://github.com/Rolilink/open-pty/issues/298) | Villa Lido | Urbanización Colinas del Golf · `b2-3615` | [w1454706685](https://www.openstreetmap.org/way/1454706685) | — |
| [#299](https://github.com/Rolilink/open-pty/issues/299) | Villa Navona | Urbanización Colinas del Golf · `b2-3616` | Por ubicar | — |
| [#300](https://github.com/Rolilink/open-pty/issues/300) | Villa Tiber | Urbanización Colinas del Golf · `b2-3617` | Por ubicar | — |
| [#301](https://github.com/Rolilink/open-pty/issues/301) | Villa Tívoli | Urbanización Colinas del Golf · `b2-3618` | [w1249475023](https://www.openstreetmap.org/way/1249475023) | — |
| [#302](https://github.com/Rolilink/open-pty/issues/302) | Villas del Golf | Urbanización Colinas del Golf · `b2-3619` | [w1249475021](https://www.openstreetmap.org/way/1249475021) | — |
| [#303](https://github.com/Rolilink/open-pty/issues/303) | Vista Alta de Brisas del Golf | Urbanización Colinas del Golf · `b2-3620` | Por ubicar | — |
| [#304](https://github.com/Rolilink/open-pty/issues/304) | Alto Belén | Nuevo Belén · `b2-3624` | Por ubicar | — |
| [#305](https://github.com/Rolilink/open-pty/issues/305) | Alto de Las Torres | Nuevo Belén · `b2-3625` | Por ubicar | — |
| [#306](https://github.com/Rolilink/open-pty/issues/306) | Barriada El Futuro (parte) | Nuevo Belén · `b2-3626` | Por ubicar | — |
| [#307](https://github.com/Rolilink/open-pty/issues/307) | Barriada Pancho Alemán (parte) | Nuevo Belén · `b2-3627` | Por ubicar | — |
| [#308](https://github.com/Rolilink/open-pty/issues/308) | Nuevo Belén (parte) | Nuevo Belén · `b2-3628` | Por ubicar | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 1,075 | `height` 21 · `levels` 200 · `facade` 1 · `roof` 6 · `roof_detail` 0 · `partial_view` 1 · `held_view` 1 |
| Volúmenes parciales | `part` | 3 | `height` 1 · `levels` 3 · `facade` 0 · `roof` 1 |
| Vías | `road` | 995 | `width` 0 · `paving` 214 · `lanes` 50 · `pedestrian` 0 · `pedestrian_width` 0 · `bicycle` 37 · `lighting` 0 · `directions` 216 · `width_paving_lanes` 0 · `none` 774 · `partial_view` 9 · `held_view` 2 |
| Ramales | `ramp` | 23 | `width` 0 · `paving` 9 · `lanes` 6 · `directions` 20 · `vertical` 2 |
| Recorridos a pie | `walk` | 74 | `width` 1 · `paving` 12 · `accessible` 0 · `lighting` 0 |
| Escaleras | `stairs` | 14 | `width` 1 · `accessible` 0 · `paving` 2 · `protection` 2 · `vertical` 3 |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 12 | `vertical` 12 · `width` 0 · `lighting` 0 · `protection` 0 · `partial_view` 1 |
| Túneles | `tunnel` | 2 | `vertical` 2 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 46 | `crossing` 36 · `signal` 0 · `accessible` 2 · `lighting` 0 |
| Señales luminosas | `signal` | 9 | `signal` 9 · `accessible` 0 · `lighting` 0 |
| Transporte público | `transit` | 28 | `transport` 19 · `accessible` 1 · `lighting` 3 · `held_view` 1 |
| Parques y deporte | `park-sport` | 52 | `park` 52 · `accessible` 0 · `lighting` 2 · `partial_view` 1 |
| Vegetación | `vegetation` | 17 | `green` 7 · `trees` 3 |
| Red hídrica | `water` | 12 | `drain` 12 · `width` 1 · `vertical` 2 |
| Industria | `industry` | 17 | `roof` 0 · `height` 3 · `levels` 5 · `construction` 0 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 113 unidades con posibles cubiertas, 43 que requieren un recorrido de borde, 6 para revisar el uso de suelo y 5 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
