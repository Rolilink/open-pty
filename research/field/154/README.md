[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#136](https://github.com/Rolilink/open-pty/issues/136) → [#154](https://github.com/Rolilink/open-pty/issues/154)

# Pedregal

Panamá · [r11378457](https://www.openstreetmap.org/relation/11378457) v2 · 70 barrios urbanos y 3 lugares adicionales · 25 de 73 con pista de ubicación

[1,761 puntos](objects.csv) · [185 manzanas](blocks.csv) · [1,256 trazas](streets.csv) · [44 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#154`. En el archivo descomprimido entra en `areas/136/154/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Pedregal](../maps/districts/154.webp)

Según el INEC hay 17,736 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 247 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Follow the approaches to Line 2 through San Joaquín, Rana de Oro and Villalobos. Check watercourses, verges and grades under raised roads.

### Secuencia

Start with the Villalobos bridge and both approaches because opposite views corroborate the mapped crossing. Then separate Parador's rail deck from the bus interchange and audit pedestrian links at the mall and industrial frontage. Keep display grades provisional and preserve mapped drainage. Hold landmark massing and access details until the relevant faces and routes are visible in confirmed views.

### Revisión independiente

Frames 13–15 support the Villalobos crossing but leave its underside hidden. Frame 12 mainly documents elevated rail. The mall crossing n11745557786 alone cannot establish a route to the boarding edge at w1578368561.

### A pie de calle

Pedregal samples distinguish a fenced station approach, a traffic corridor under elevated rail and a vegetated hillside road. Reuse raised curb edges only where seen at the two urban samples. The hillside instead shows an asymmetric cut and vegetated shoulder. Confirm station-side connections, curb interruptions and runoff at each site. The district grade estimates provide context for the hillside.

### Límites y casos especiales

Closer views confirm the earlier rail interpretation along the southern edge of the Parador bus polygon. Bus boarding and transfer routes remain unresolved.

### Primeras tareas verificables

- [ ] Audit the mall-area crossing to the mapped bus station. Accept when both crossing ends and the approach to a confirmed boarding edge form one walkable trace. Record missing links and leave crossing hardware unassigned. [n11745557786](https://www.openstreetmap.org/node/11745557786) · [w1578368561](https://www.openstreetmap.org/way/1578368561)
- [ ] Check the Calle M and Calle N residential bridges over the same stream. Accept when both road profiles join their approaches and sections keep the channel continuous under both decks without a terrain plug. Keep absolute elevations provisional. [w1264164323](https://www.openstreetmap.org/way/1264164323) · [w1264164326](https://www.openstreetmap.org/way/1264164326) · [w647005126](https://www.openstreetmap.org/way/647005126)
- [ ] Audit the overlooked layer -1 culvert under Calle O. Accept when the drainage alignment passes below the road without cutting its pavement or leaving an artificial surface channel. Hold outlet shape and invert depth until observed. [w1264164322](https://www.openstreetmap.org/way/1264164322) · [w180389478](https://www.openstreetmap.org/way/180389478)
- [ ] Check the uncontrolled crossing and nearby steps as separate endpoints. Confirm whether a mapped walk links them and check both landings against estimated grade. Accept only a continuous observed route or an explicitly marked gap. Leave any step-free detour unresolved. [n11698975282](https://www.openstreetmap.org/node/11698975282) · [w1258788182](https://www.openstreetmap.org/way/1258788182)

### Continuidad entre equipos

- **Interchange spanning teams** · 4 · `CR1256317610` · [#154](https://github.com/Rolilink/open-pty/issues/154), [#155](https://github.com/Rolilink/open-pty/issues/155). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Adjacent structures** · 2 · `Fw1125762362-w1324846092` · [#154](https://github.com/Rolilink/open-pty/issues/154), [#155](https://github.com/Rolilink/open-pty/issues/155). Confirm linked parts, base volumes and actual party walls. A narrow gap does not imply a walkway. Preserve the original geometry until the relationship is verified.
- **Change of work area along the same way** · 41 · `Sw1256609955-2` · [#154](https://github.com/Rolilink/open-pty/issues/154), [#155](https://github.com/Rolilink/open-pty/issues/155). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 50 · `Tw1028146817` · [#154](https://github.com/Rolilink/open-pty/issues/154), [#172](https://github.com/Rolilink/open-pty/issues/172), [#173](https://github.com/Rolilink/open-pty/issues/173), [#174](https://github.com/Rolilink/open-pty/issues/174), [#175](https://github.com/Rolilink/open-pty/issues/175). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 44 · `J11745756929` · [#154](https://github.com/Rolilink/open-pty/issues/154), [#155](https://github.com/Rolilink/open-pty/issues/155). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 121 · `LX00384` · [#145](https://github.com/Rolilink/open-pty/issues/145), [#154](https://github.com/Rolilink/open-pty/issues/154). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J11745756929
~~~

## Parques y vegetación

Hay 37 entradas municipales de 2022 para este corregimiento. La comparación se hizo por nombre. Revisa la fecha, accesos y límites en fuentes actuales. Las jornadas de plantación orientan la selección de especies. Confirma el estado actual de cada ejemplar por separado.

[Inventario de parques y jornadas de plantación](GREEN.md) · [Dirección de Gestión Ambiental](https://www.datosabiertos.gob.pa/dataset/alcaldia-de-panama-mupa-direccion-de-gestion-ambiental) · CC0

~~~sh
python3 field.py park 154 --all
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#916](https://github.com/Rolilink/open-pty/issues/916) | Buenos Aires | Pedregal · `b2-2583` | [n7782084846](https://www.openstreetmap.org/node/7782084846) | — |
| [#917](https://github.com/Rolilink/open-pty/issues/917) | El Nazareno | Pedregal · `b2-2584` | Por ubicar | — |
| [#918](https://github.com/Rolilink/open-pty/issues/918) | El Porvenir | Pedregal · `b2-2585` | Por ubicar | — |
| [#919](https://github.com/Rolilink/open-pty/issues/919) | El Realengo | Pedregal · `b2-2586` | Por ubicar | — |
| [#920](https://github.com/Rolilink/open-pty/issues/920) | Jesús de Nazaret o Altos de Nazareth | Pedregal · `b2-2587` | Por ubicar | — |
| [#921](https://github.com/Rolilink/open-pty/issues/921) | La Concordia | Pedregal · `b2-2590` | [w562122599](https://www.openstreetmap.org/way/562122599) | — |
| [#922](https://github.com/Rolilink/open-pty/issues/922) | La Florida | Pedregal · `b2-2591` | Por ubicar | — |
| [#923](https://github.com/Rolilink/open-pty/issues/923) | La Riviera | Pedregal · `b2-2592` | [n7782084847](https://www.openstreetmap.org/node/7782084847) | [w179989829](https://www.openstreetmap.org/way/179989829) · 158 m |
| [#924](https://github.com/Rolilink/open-pty/issues/924) | Las Palmeras | Pedregal · `b2-2593` | Por ubicar | — |
| [#925](https://github.com/Rolilink/open-pty/issues/925) | Mirador Balmoral | Pedregal · `b2-2594` | Por ubicar | — |
| [#926](https://github.com/Rolilink/open-pty/issues/926) | Montería | Pedregal · `b2-2595` | Por ubicar | — |
| [#927](https://github.com/Rolilink/open-pty/issues/927) | Remón Cantera | Pedregal · `b2-2596` | [gn12280308](https://www.geonames.org/12280308/) | — |
| [#928](https://github.com/Rolilink/open-pty/issues/928) | Residencial Delta | Pedregal · `b2-2597` | Por ubicar | — |
| [#929](https://github.com/Rolilink/open-pty/issues/929) | San Judas Tadeo | Pedregal · `b2-2598` | Por ubicar | — |
| [#930](https://github.com/Rolilink/open-pty/issues/930) | Santa Isabel | Pedregal · `b2-2599` | [w179989963](https://www.openstreetmap.org/way/179989963) | [w559553160](https://www.openstreetmap.org/way/559553160) · 191 m |
| [#931](https://github.com/Rolilink/open-pty/issues/931) | Urbanización Balmoral | Pedregal · `b2-2600` | [gn12280303](https://www.geonames.org/12280303/) | [w179989871](https://www.openstreetmap.org/way/179989871) · 68 m |
| [#932](https://github.com/Rolilink/open-pty/issues/932) | Villa Cecilia | Pedregal · `b2-2601` | Por ubicar | — |
| [#933](https://github.com/Rolilink/open-pty/issues/933) | Villa Graciela | Pedregal · `b2-2602` | Por ubicar | — |
| [#934](https://github.com/Rolilink/open-pty/issues/934) | Barriada Ersa | San Joaquín · `b2-2606` | Por ubicar | — |
| [#935](https://github.com/Rolilink/open-pty/issues/935) | Barriada Martín Torrijos | San Joaquín · `b2-2607` | Por ubicar | — |
| [#936](https://github.com/Rolilink/open-pty/issues/936) | Barriada Ricardo Martinelli | San Joaquín · `b2-2608` | Por ubicar | — |
| [#937](https://github.com/Rolilink/open-pty/issues/937) | Barriada Roberto Velásquez | San Joaquín · `b2-2609` | Por ubicar | — |
| [#938](https://github.com/Rolilink/open-pty/issues/938) | Barriada San Pablo | San Joaquín · `b2-2610` | Por ubicar | — |
| [#939](https://github.com/Rolilink/open-pty/issues/939) | El Cucuy | San Joaquín · `b2-2611` | Por ubicar | — |
| [#940](https://github.com/Rolilink/open-pty/issues/940) | Residencial Las Villas del Bosque | San Joaquín · `b2-2612` | [gn12280157](https://www.geonames.org/12280157/) · variante | — |
| [#941](https://github.com/Rolilink/open-pty/issues/941) | Residencial Portal del Bosque | San Joaquín · `b2-2613` | Por ubicar | — |
| [#942](https://github.com/Rolilink/open-pty/issues/942) | San Joaquín | San Joaquín · `b2-2614` | [n7782084831](https://www.openstreetmap.org/node/7782084831) | [w620420619](https://www.openstreetmap.org/way/620420619) · 68 m |
| [#943](https://github.com/Rolilink/open-pty/issues/943) | Villa Granada | San Joaquín · `b2-2615` | [w620420616](https://www.openstreetmap.org/way/620420616) | — |
| [#944](https://github.com/Rolilink/open-pty/issues/944) | Villa Isabel | San Joaquín · `b2-2616` | Por ubicar | — |
| [#945](https://github.com/Rolilink/open-pty/issues/945) | Barriada 8 de Diciembre | Rana de Oro · `b2-2620` | Por ubicar | — |
| [#946](https://github.com/Rolilink/open-pty/issues/946) | Barriada Arcoiris | Rana de Oro · `b2-2621` | Por ubicar | — |
| [#947](https://github.com/Rolilink/open-pty/issues/947) | Barriada La Paz | Rana de Oro · `b2-2622` | Por ubicar | — |
| [#948](https://github.com/Rolilink/open-pty/issues/948) | Los Milagros | Rana de Oro · `b2-2623` | Por ubicar | — |
| [#949](https://github.com/Rolilink/open-pty/issues/949) | Los Pinos No.2 | Rana de Oro · `b2-2624` | Por ubicar | — |
| [#950](https://github.com/Rolilink/open-pty/issues/950) | Mystic Town | Rana de Oro · `b2-2625` | Por ubicar | — |
| [#951](https://github.com/Rolilink/open-pty/issues/951) | P.H. Azares | Rana de Oro · `b2-2626` | Por ubicar | — |
| [#952](https://github.com/Rolilink/open-pty/issues/952) | P.H. Palmeras | Rana de Oro · `b2-2627` | Por ubicar | — |
| [#953](https://github.com/Rolilink/open-pty/issues/953) | Rana de Oro | Rana de Oro · `b2-2628` | [n7782084854](https://www.openstreetmap.org/node/7782084854) | — |
| [#954](https://github.com/Rolilink/open-pty/issues/954) | Residencial Naranjal de Oro | Rana de Oro · `b2-2629` | [gn12280311](https://www.geonames.org/12280311/) | [w176380795](https://www.openstreetmap.org/way/176380795) · 159 m |
| [#955](https://github.com/Rolilink/open-pty/issues/955) | Sello de Oro | Rana de Oro · `b2-2630` | Por ubicar | — |
| [#956](https://github.com/Rolilink/open-pty/issues/956) | Urbanización Altos del Naranjal | Rana de Oro · `b2-2631` | Por ubicar | — |
| [#957](https://github.com/Rolilink/open-pty/issues/957) | Villa Cristina | Rana de Oro · `b2-2632` | Por ubicar | — |
| [#958](https://github.com/Rolilink/open-pty/issues/958) | Villa Victoria | Rana de Oro · `b2-2633` | [w180588705](https://www.openstreetmap.org/way/180588705) | — |
| [#959](https://github.com/Rolilink/open-pty/issues/959) | Villas del Naranjal | Rana de Oro · `b2-2634` | Por ubicar | — |
| [#960](https://github.com/Rolilink/open-pty/issues/960) | Alborada | Villalobos · `b2-2637` | Por ubicar | — |
| [#961](https://github.com/Rolilink/open-pty/issues/961) | Barriada Altos de Villalobos | Villalobos · `b2-2638` | [n7782084852](https://www.openstreetmap.org/node/7782084852) | [w385173924](https://www.openstreetmap.org/way/385173924) · 175 m |
| [#962](https://github.com/Rolilink/open-pty/issues/962) | Pacific Place | Villalobos · `b2-2639` | Por ubicar | — |
| [#963](https://github.com/Rolilink/open-pty/issues/963) | P.H. Los Sauces | Villalobos · `b2-2640` | Por ubicar | — |
| [#964](https://github.com/Rolilink/open-pty/issues/964) | Residencial La Marquesa | Villalobos · `b2-2641` | Por ubicar | — |
| [#965](https://github.com/Rolilink/open-pty/issues/965) | Villa Góndola | Villalobos · `b2-2642` | Por ubicar | — |
| [#966](https://github.com/Rolilink/open-pty/issues/966) | Villalobos | Villalobos · `b2-2643` | [n7782084853](https://www.openstreetmap.org/node/7782084853) | [w620375225](https://www.openstreetmap.org/way/620375225) · 163 m |
| [#967](https://github.com/Rolilink/open-pty/issues/967) | Villalobos Sur | Villalobos · `b2-2644` | Por ubicar | — |
| [#968](https://github.com/Rolilink/open-pty/issues/968) | La Bandera | Santa Cruz · `b2-2648` | [gn12280172](https://www.geonames.org/12280172/) | — |
| [#969](https://github.com/Rolilink/open-pty/issues/969) | La Primavera | Santa Cruz · `b2-2649` | [gn12280170](https://www.geonames.org/12280170/) | — |
| [#970](https://github.com/Rolilink/open-pty/issues/970) | Las Colinas | Santa Cruz · `b2-2650` | [gn12280164](https://www.geonames.org/12280164/) · variante | — |
| [#971](https://github.com/Rolilink/open-pty/issues/971) | Los Pinos | Santa Cruz · `b2-2651` | [gn12280167](https://www.geonames.org/12280167/) | — |
| [#972](https://github.com/Rolilink/open-pty/issues/972) | Residencial La Primavera | Santa Cruz · `b2-2652` | [gn12280169](https://www.geonames.org/12280169/) | [w621596207](https://www.openstreetmap.org/way/621596207) · 5 m |
| [#973](https://github.com/Rolilink/open-pty/issues/973) | Santa Cruz | Santa Cruz · `b2-2653` | Por ubicar | — |
| [#974](https://github.com/Rolilink/open-pty/issues/974) | Sector Tapia | Santa Cruz · `b2-2654` | Por ubicar | — |
| [#975](https://github.com/Rolilink/open-pty/issues/975) | Altos de Las Nubes | El Naranjal · `b2-2658` | Por ubicar | — |
| [#976](https://github.com/Rolilink/open-pty/issues/976) | Altos de Pedregal | El Naranjal · `b2-2659` | [gn12280166](https://www.geonames.org/12280166/) | [w621596224](https://www.openstreetmap.org/way/621596224) · 129 m |
| [#977](https://github.com/Rolilink/open-pty/issues/977) | Dieciocho de Abril | El Naranjal · `b2-2660` | Por ubicar | — |
| [#978](https://github.com/Rolilink/open-pty/issues/978) | El Naranjal | El Naranjal · `b2-2661` | [n7782084851](https://www.openstreetmap.org/node/7782084851) | — |
| [#979](https://github.com/Rolilink/open-pty/issues/979) | La Esperanza | El Naranjal · `b2-2662` | [n7782084850](https://www.openstreetmap.org/node/7782084850) | [w180589853](https://www.openstreetmap.org/way/180589853) · 37 m |
| [#980](https://github.com/Rolilink/open-pty/issues/980) | Los Caobos | El Naranjal · `b2-2663` | [gn12280160](https://www.geonames.org/12280160/) | [w621607495](https://www.openstreetmap.org/way/621607495) · 156 m |
| [#981](https://github.com/Rolilink/open-pty/issues/981) | Nuevo Amanecer | El Naranjal · `b2-2664` | Por ubicar | — |
| [#982](https://github.com/Rolilink/open-pty/issues/982) | Villa Esperanza | El Naranjal · `b2-2665` | [gn12280165](https://www.geonames.org/12280165/) | [w621600424](https://www.openstreetmap.org/way/621600424) · 50 m |
| [#983](https://github.com/Rolilink/open-pty/issues/983) | Altos de San José | San Martín · `b2-2669` | [gn12280155](https://www.geonames.org/12280155/) | — |
| [#984](https://github.com/Rolilink/open-pty/issues/984) | San José | San Martín · `b2-2670` | [gn12280154](https://www.geonames.org/12280154/) | [w176381667](https://www.openstreetmap.org/way/176381667) · 2 m |
| [#985](https://github.com/Rolilink/open-pty/issues/985) | San Martín | San Martín · `b2-2671` | [n7782084849](https://www.openstreetmap.org/node/7782084849) | — |
| [#1454](https://github.com/Rolilink/open-pty/issues/1454) | Ciudad Miami | Ciudad Miami · `p3-east-576` | Por ubicar | — |
| [#1455](https://github.com/Rolilink/open-pty/issues/1455) | El Mirador | El Mirador · `p3-east-577` | Por ubicar | — |
| [#1456](https://github.com/Rolilink/open-pty/issues/1456) | La Bendición | La Bendición · `p3-east-579` | Por ubicar | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 247 | `height` 5 · `levels` 82 · `facade` 0 · `roof` 1 · `roof_detail` 0 |
| Volúmenes parciales | `part` | 0 | Sin registros |
| Vías | `road` | 1,154 | `width` 0 · `paving` 106 · `lanes` 51 · `pedestrian` 0 · `pedestrian_width` 0 · `bicycle` 0 · `lighting` 0 · `directions` 183 · `width_paving_lanes` 0 · `none` 1,027 · `partial_view` 13 · `held_view` 4 |
| Ramales | `ramp` | 29 | `width` 0 · `paving` 20 · `lanes` 4 · `directions` 25 · `vertical` 1 |
| Recorridos a pie | `walk` | 51 | `width` 0 · `paving` 5 · `accessible` 0 · `lighting` 0 |
| Escaleras | `stairs` | 8 | `width` 0 · `accessible` 0 · `paving` 1 · `protection` 0 · `vertical` 2 |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 37 | `vertical` 37 · `width` 0 · `lighting` 0 · `protection` 0 · `partial_view` 1 |
| Túneles | `tunnel` | 6 | `vertical` 6 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 6 | `crossing` 5 · `signal` 0 · `accessible` 0 · `lighting` 0 |
| Señales luminosas | `signal` | 3 | `signal` 3 · `accessible` 0 · `lighting` 0 |
| Transporte público | `transit` | 52 | `transport` 42 · `accessible` 3 · `lighting` 5 · `partial_view` 1 |
| Parques y deporte | `park-sport` | 16 | `park` 16 · `accessible` 0 · `lighting` 1 |
| Vegetación | `vegetation` | 13 | `green` 10 · `trees` 0 |
| Red hídrica | `water` | 31 | `drain` 28 · `width` 2 · `vertical` 4 |
| Industria | `industry` | 7 | `roof` 0 · `height` 0 · `levels` 0 · `construction` 0 · `held_view` 1 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 137 unidades con posibles cubiertas, 42 que requieren un recorrido de borde, 2 para revisar el uso de suelo y 4 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
