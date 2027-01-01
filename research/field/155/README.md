[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#136](https://github.com/Rolilink/open-pty/issues/136) → [#155](https://github.com/Rolilink/open-pty/issues/155)

# Don Bosco

Panamá · [r11378601](https://www.openstreetmap.org/relation/11378601) v6 · 48 barrios urbanos y 0 lugares adicionales · 19 de 48 con pista de ubicación

[4,545 puntos](objects.csv) · [214 manzanas](blocks.csv) · [1,770 trazas](streets.csv) · [52 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#155`. En el archivo descomprimido entra en `areas/136/155/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Don Bosco](../maps/districts/155.webp)

Según el INEC hay 15,746 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 2,110 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Check Versalles, Costa Sur and the connections between the Metro, Corredor Sur and residential streets. Preserve gated entries and drainage routes.

### Secuencia

Start with Costanera's mapped road deck, footbridge and stream, where opposing views show the street edges. Then check residential crossings and drainage continuity using the pinned terrain as estimated grade. Match Torre 200's street corner to its outline before detailing relief. Keep the Piquera stopping surface and Zona Uno gate on hold pending direct views.

### Revisión independiente

Frames 21–23 show street edges but cannot identify both pedestrian landings. At Torre 200, nearby towers weaken the visual match. Neither layer tags nor pre-pad terrain samples establish deck or site elevations.

### A pie de calle

Don Bosco samples separate a walled residential edge, a metro-side merge and a residential stub near drainage. Keep segmented tree shade and verge treatment local to Cantabria. Keep the Tercera splitter local to the matched merge. Hold the Verada W frontage pending a view from the stub. Use mapped gates and drains only at their recorded features.

### Límites y casos especiales

EAST01 had no matched view. EDGE01 adds a junction near the northeastern perimeter. Both maps crop Zona Uno, so the distant building remains unidentified.

### Primeras tareas verificables

- [ ] Audit the plan crossing of the layer-minus-one stream culvert and the motorway link. In plan and section, confirm the drainage route continues through the road footprint with no shared junction or terrain fill across its channel. Leave invert, cover and road grade unresolved. [w1126364898](https://www.openstreetmap.org/way/1126364898) · [w561363461](https://www.openstreetmap.org/way/561363461)
- [ ] Audit Costanera crossings near Plaza Versailles. For each uncontrolled crossing, identify two mapped pedestrian ends and the traversed carriageway or flag the missing end. Keep curb ramps, refuge islands and a mall entrance connection provisional until observed. [n11695504502](https://www.openstreetmap.org/node/11695504502) · [n11695504503](https://www.openstreetmap.org/node/11695504503) · [w386528713](https://www.openstreetmap.org/way/386528713)
- [ ] Audit the Calle 11 residential bridge at both mapped road joins. Check deck-to-street continuity and identify any unmapped sidewalk continuation. Keep adjoining property edges separate from the pedestrian graph until an entrance or connection is verified. [w1290515768](https://www.openstreetmap.org/way/1290515768)
- [ ] Check the E566 stop against the nearby private gravel parking polygon. Confirm which curb receives buses and trace the pedestrian approach up to the boarding point, or record the missing view. Exclude the private lot from public routing. [n12784007501](https://www.openstreetmap.org/node/12784007501) · [w885382050](https://www.openstreetmap.org/way/885382050)

### Continuidad entre equipos

- **Interchange spanning teams** · 4 · `CR1256317610` · [#154](https://github.com/Rolilink/open-pty/issues/154), [#155](https://github.com/Rolilink/open-pty/issues/155). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Adjacent structures** · 2 · `Fw1125762362-w1324846092` · [#154](https://github.com/Rolilink/open-pty/issues/154), [#155](https://github.com/Rolilink/open-pty/issues/155). Confirm linked parts, base volumes and actual party walls. A narrow gap does not imply a walkway. Preserve the original geometry until the relationship is verified.
- **Change of work area along the same way** · 39 · `Sw1255782047-2` · [#153](https://github.com/Rolilink/open-pty/issues/153), [#155](https://github.com/Rolilink/open-pty/issues/155). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 63 · `Tn10270682013` · [#153](https://github.com/Rolilink/open-pty/issues/153), [#155](https://github.com/Rolilink/open-pty/issues/155). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 49 · `J11417935451` · [#153](https://github.com/Rolilink/open-pty/issues/153), [#155](https://github.com/Rolilink/open-pty/issues/155). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 39 · `LX00418` · [#153](https://github.com/Rolilink/open-pty/issues/153), [#155](https://github.com/Rolilink/open-pty/issues/155). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J11417935451
~~~

## Parques y vegetación

Hay 60 entradas municipales de 2022 para este corregimiento. La comparación se hizo por nombre. Revisa la fecha, accesos y límites en fuentes actuales. Las jornadas de plantación orientan la selección de especies. Confirma el estado actual de cada ejemplar por separado.

[Inventario de parques y jornadas de plantación](GREEN.md) · [Dirección de Gestión Ambiental](https://www.datosabiertos.gob.pa/dataset/alcaldia-de-panama-mupa-direccion-de-gestion-ambiental) · CC0

~~~sh
python3 field.py park 155 --all
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#986](https://github.com/Rolilink/open-pty/issues/986) | Bello Horizonte | Urbanización Don Bosco · `b2-3376` | [n7782379406](https://www.openstreetmap.org/node/7782379406) | [w842456147](https://www.openstreetmap.org/way/842456147) · 47 m |
| [#987](https://github.com/Rolilink/open-pty/issues/987) | La Ponderosa | Urbanización Don Bosco · `b2-3377` | Por ubicar | — |
| [#988](https://github.com/Rolilink/open-pty/issues/988) | La Riviera | Urbanización Don Bosco · `b2-3378` | [n7782379407](https://www.openstreetmap.org/node/7782379407) | [w179996946](https://www.openstreetmap.org/way/179996946) · 32 m |
| [#989](https://github.com/Rolilink/open-pty/issues/989) | Residencial Mystic Village | Urbanización Don Bosco · `b2-3379` | [w1307308578](https://www.openstreetmap.org/way/1307308578) | [w387201933](https://www.openstreetmap.org/way/387201933) · 131 m |
| [#990](https://github.com/Rolilink/open-pty/issues/990) | Urbanización Colonias del Prado | Urbanización Don Bosco · `b2-3380` | Por ubicar | — |
| [#991](https://github.com/Rolilink/open-pty/issues/991) | Urbanización Don Bosco | Urbanización Don Bosco · `b2-3381` | [n1709307977](https://www.openstreetmap.org/node/1709307977) | [w180464207](https://www.openstreetmap.org/way/180464207) · 70 m |
| [#992](https://github.com/Rolilink/open-pty/issues/992) | Urbanización Don Bosco No.2 | Urbanización Don Bosco · `b2-3382` | Por ubicar | — |
| [#993](https://github.com/Rolilink/open-pty/issues/993) | Urbanización Los Caobos | Urbanización Don Bosco · `b2-3383` | Por ubicar | — |
| [#994](https://github.com/Rolilink/open-pty/issues/994) | Urbanización Teremar | Urbanización Don Bosco · `b2-3384` | Por ubicar | — |
| [#995](https://github.com/Rolilink/open-pty/issues/995) | Urbanización Villa Don Bosco | Urbanización Don Bosco · `b2-3385` | Por ubicar | — |
| [#996](https://github.com/Rolilink/open-pty/issues/996) | Urbanización Villa Lucia | Urbanización Don Bosco · `b2-3386` | Por ubicar | — |
| [#997](https://github.com/Rolilink/open-pty/issues/997) | Urbanización Villas del Mediterráneo | Urbanización Don Bosco · `b2-3387` | Por ubicar | — |
| [#998](https://github.com/Rolilink/open-pty/issues/998) | Villa Catalina | Urbanización Don Bosco · `b2-3388` | [n7782379397](https://www.openstreetmap.org/node/7782379397) | [w180582144](https://www.openstreetmap.org/way/180582144) · 31 m |
| [#999](https://github.com/Rolilink/open-pty/issues/999) | Altos de Las Acacias | Altos de Las Acacias · `b2-3392` | Por ubicar | — |
| [#1000](https://github.com/Rolilink/open-pty/issues/1000) | Cantabria | Altos de Las Acacias · `b2-3393` | Por ubicar | — |
| [#1001](https://github.com/Rolilink/open-pty/issues/1001) | Quintas de Cantabria | Altos de Las Acacias · `b2-3394` | Por ubicar | — |
| [#1002](https://github.com/Rolilink/open-pty/issues/1002) | Quintas de Las Acacias | Altos de Las Acacias · `b2-3395` | [w1308295053](https://www.openstreetmap.org/way/1308295053) | [w176380854](https://www.openstreetmap.org/way/176380854) · 28 m |
| [#1003](https://github.com/Rolilink/open-pty/issues/1003) | Torres de Cantabria | Altos de Las Acacias · `b2-3396` | Por ubicar | — |
| [#1004](https://github.com/Rolilink/open-pty/issues/1004) | Urbanización Anasa o Villas Las Acacias | Altos de Las Acacias · `b2-3397` | Por ubicar | — |
| [#1005](https://github.com/Rolilink/open-pty/issues/1005) | Villa Alcalá | Altos de Las Acacias · `b2-3398` | Por ubicar | — |
| [#1006](https://github.com/Rolilink/open-pty/issues/1006) | Villas de Cantabria | Altos de Las Acacias · `b2-3399` | Por ubicar | — |
| [#1007](https://github.com/Rolilink/open-pty/issues/1007) | P.H. Lirios de Costa Linda | Costa Linda · `b2-3403` | Por ubicar | — |
| [#1008](https://github.com/Rolilink/open-pty/issues/1008) | P.H. Orquídeas de Costa Linda | Costa Linda · `b2-3404` | Por ubicar | — |
| [#1009](https://github.com/Rolilink/open-pty/issues/1009) | Costa Esmeralda | Costa Sur · `b2-3408` | Por ubicar | — |
| [#1010](https://github.com/Rolilink/open-pty/issues/1010) | Costa Sur Village | Costa Sur · `b2-3409` | [w692068701](https://www.openstreetmap.org/way/692068701) | [w247528764](https://www.openstreetmap.org/way/247528764) · 55 m |
| [#1011](https://github.com/Rolilink/open-pty/issues/1011) | Costamare | Costa Sur · `b2-3410` | [w1278051566](https://www.openstreetmap.org/way/1278051566) | [w1260679604](https://www.openstreetmap.org/way/1260679604) · 190 m |
| [#1012](https://github.com/Rolilink/open-pty/issues/1012) | Puerto Juan Díaz (parte) | Costa Sur · `b2-3411` | Por ubicar | — |
| [#1013](https://github.com/Rolilink/open-pty/issues/1013) | Urbanización El Doral | Costa Sur · `b2-3412` | [w386419799](https://www.openstreetmap.org/way/386419799) | [w1260667744](https://www.openstreetmap.org/way/1260667744) · 107 m |
| [#1014](https://github.com/Rolilink/open-pty/issues/1014) | Urbanización Sunset Coast | Costa Sur · `b2-3413` | [w386417791](https://www.openstreetmap.org/way/386417791) | [w1030179666](https://www.openstreetmap.org/way/1030179666) · 136 m |
| [#1015](https://github.com/Rolilink/open-pty/issues/1015) | Urbanización Villa Valencia | Costa Sur · `b2-3414` | Por ubicar | — |
| [#1016](https://github.com/Rolilink/open-pty/issues/1016) | Villa Sur | Costa Sur · `b2-3415` | Por ubicar | — |
| [#1017](https://github.com/Rolilink/open-pty/issues/1017) | Concepción Municipal (parte) | Juan Díaz · `b2-3418` | Por ubicar | — |
| [#1018](https://github.com/Rolilink/open-pty/issues/1018) | Nueva Concepción (parte) | Juan Díaz · `b2-3419` | Por ubicar | — |
| [#1019](https://github.com/Rolilink/open-pty/issues/1019) | Portobelo 5 | Juan Díaz · `b2-3420` | Por ubicar | — |
| [#1020](https://github.com/Rolilink/open-pty/issues/1020) | Urbanización El Encanto | Juan Díaz · `b2-3421` | [w1308846125](https://www.openstreetmap.org/way/1308846125) | [w561930064](https://www.openstreetmap.org/way/561930064) · 149 m |
| [#1021](https://github.com/Rolilink/open-pty/issues/1021) | Urbanización Pedregalito | Juan Díaz · `b2-3422` | [w1308846069](https://www.openstreetmap.org/way/1308846069) | [w1489524926](https://www.openstreetmap.org/way/1489524926) · 163 m |
| [#1022](https://github.com/Rolilink/open-pty/issues/1022) | P.H. Torres de Versalles I | Residencial Versalles · `b2-3426` | [w1308025513](https://www.openstreetmap.org/way/1308025513) · variante | — |
| [#1023](https://github.com/Rolilink/open-pty/issues/1023) | P.H. Torres de Versalles II | Residencial Versalles · `b2-3427` | [w1308025518](https://www.openstreetmap.org/way/1308025518) · variante | — |
| [#1024](https://github.com/Rolilink/open-pty/issues/1024) | P.H. Torres de Versalles III | Residencial Versalles · `b2-3428` | Por ubicar | — |
| [#1025](https://github.com/Rolilink/open-pty/issues/1025) | Quintas de Versalles | Residencial Versalles · `b2-3429` | Por ubicar | — |
| [#1026](https://github.com/Rolilink/open-pty/issues/1026) | Reserva de Versalles | Residencial Versalles · `b2-3430` | [w579336150](https://www.openstreetmap.org/way/579336150) | — |
| [#1027](https://github.com/Rolilink/open-pty/issues/1027) | Residencial Versalles | Residencial Versalles · `b2-3431` | [gn12280300](https://www.geonames.org/12280300/) | [w621481446](https://www.openstreetmap.org/way/621481446) · 203 m |
| [#1028](https://github.com/Rolilink/open-pty/issues/1028) | Altos de Plaza Tocumen | Urbanización Los Robles · `b2-3435` | [w1290515756](https://www.openstreetmap.org/way/1290515756) | [w1256366707](https://www.openstreetmap.org/way/1256366707) · 167 m |
| [#1029](https://github.com/Rolilink/open-pty/issues/1029) | Altos de Plaza Tocumen II | Urbanización Los Robles · `b2-3436` | Por ubicar | — |
| [#1030](https://github.com/Rolilink/open-pty/issues/1030) | Los Robles Sur | Urbanización Los Robles · `b2-3437` | [n7782379412](https://www.openstreetmap.org/node/7782379412) | [w380443204](https://www.openstreetmap.org/way/380443204) · 33 m |
| [#1031](https://github.com/Rolilink/open-pty/issues/1031) | Torres del Este | Urbanización Los Robles · `b2-3438` | [w1319564806](https://www.openstreetmap.org/way/1319564806) | [w561434998](https://www.openstreetmap.org/way/561434998) · 60 m |
| [#1032](https://github.com/Rolilink/open-pty/issues/1032) | Urbanización Los Robles | Urbanización Los Robles · `b2-3439` | [n1709306810](https://www.openstreetmap.org/node/1709306810) | [w560127227](https://www.openstreetmap.org/way/560127227) · 35 m |
| [#1033](https://github.com/Rolilink/open-pty/issues/1033) | Villas de Andalucía | Urbanización Los Robles · `b2-3440` | [w386563350](https://www.openstreetmap.org/way/386563350) | [w1256366707](https://www.openstreetmap.org/way/1256366707) · 41 m |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 2,110 | `height` 30 · `levels` 1,036 · `facade` 0 · `roof` 12 · `roof_detail` 1 · `partial_view` 1 |
| Volúmenes parciales | `part` | 8 | `height` 0 · `levels` 8 · `facade` 0 · `roof` 0 |
| Vías | `road` | 1,242 | `width` 0 · `paving` 231 · `lanes` 27 · `pedestrian` 3 · `pedestrian_width` 0 · `bicycle` 0 · `lighting` 0 · `directions` 267 · `width_paving_lanes` 0 · `none` 1,007 · `partial_view` 17 · `held_view` 4 |
| Ramales | `ramp` | 42 | `width` 0 · `paving` 24 · `lanes` 7 · `directions` 29 · `vertical` 0 |
| Recorridos a pie | `walk` | 88 | `width` 2 · `paving` 6 · `accessible` 0 · `lighting` 0 |
| Escaleras | `stairs` | 7 | `width` 0 · `accessible` 0 · `paving` 0 · `protection` 0 · `vertical` 2 |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 24 | `vertical` 24 · `width` 0 · `lighting` 0 · `protection` 0 · `partial_view` 1 |
| Túneles | `tunnel` | 26 | `vertical` 26 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 18 | `crossing` 15 · `signal` 0 · `accessible` 0 · `lighting` 0 |
| Señales luminosas | `signal` | 1 | `signal` 1 · `accessible` 0 · `lighting` 0 |
| Transporte público | `transit` | 18 | `transport` 10 · `accessible` 1 · `lighting` 1 · `held_view` 1 |
| Parques y deporte | `park-sport` | 142 | `park` 142 · `accessible` 1 · `lighting` 5 |
| Vegetación | `vegetation` | 78 | `green` 58 · `trees` 10 |
| Red hídrica | `water` | 95 | `drain` 89 · `width` 1 · `vertical` 26 |
| Industria | `industry` | 38 | `roof` 0 · `height` 2 · `levels` 10 · `construction` 2 · `held_view` 1 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 142 unidades con posibles cubiertas, 37 que requieren un recorrido de borde, 9 para revisar el uso de suelo y 26 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
