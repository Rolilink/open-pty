[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#133](https://github.com/Rolilink/open-pty/issues/133) → [#146](https://github.com/Rolilink/open-pty/issues/146)

# Parque Lefevre

Panamá · [r11380922](https://www.openstreetmap.org/relation/11380922) v18 · 24 barrios urbanos y 0 lugares adicionales · 9 de 24 con pista de ubicación

[4,555 puntos](objects.csv) · [167 manzanas](blocks.csv) · [1,672 trazas](streets.csv) · [30 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#146`. En el archivo descomprimido entra en `areas/133/146/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Parque Lefevre](../maps/districts/146.webp)

Según el INEC hay 15,632 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 1,800 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Review Chanis, the shore and the transition to Panamá Viejo and Costa del Este. Preserve the open areas around ruins and the drainage edges.

### Secuencia

Start with mapped road, crossing and drainage connections, checking both Cincuentenario approaches before linking pedestrian routes. Keep the pinned terrain and audit deck and channel separation. Preserve open ground around the archaeological sites. At Costa del Este, keep industrial land use and retail footprints distinct. Resolve frontage identity and current access before detailing either.

### Revisión independiente

All nine photographs date to January 2024. The rays point to selected map locations and do not certify camera headings. Frames 70–72 leave park access uncertain, and 76–78 leave the retail façade unidentified. The 26 December 2026 OSM snapshot supplies topology. Surface samples cannot resolve bridge clearance or tidal levels.

### A pie de calle

The three Parque Lefevre settings show different frontage interruptions. The Carrara leads show gates and driveway aprons across a drainage separation, the Calle 102 Este view shows a long walled walk with a shelter on an adjoining approach, and the Vía España views alternate a fenced open edge and built frontage. Gate and apron breaks are useful cues only where the way and frontage are matched. Verify both verges and their junctions before extending shade, planting, material or drainage details.

### Límites y casos especiales

EDGE01 samples a northwestern corner by Calle 3. CENTRO01 covered the interior near Calle 2. Neither crop shows the entire industrial area or establishes which buildings belong to it.

### Primeras tareas verificables

- [ ] Audit both sides of Cincuentenario at the paired Salida stops and nearby signalized crossing. For each side record what a pedestrian can see toward the opposite landing and trace stop-to-crossing continuity, kerb transitions and barrier gaps. Treat the separate kerb node as a lead. Accept a connection only with documented endpoints and a passable route. [n10879654748](https://www.openstreetmap.org/node/10879654748) · [n10879654749](https://www.openstreetmap.org/node/10879654749) · [n10879654750](https://www.openstreetmap.org/node/10879654750) · [n10909216861](https://www.openstreetmap.org/node/10909216861)
- [ ] Audit the private layer-1 residential bridge at cell 16,-30. Trace both road approaches and the stream through the overlap. Verify that the public route graph excludes the private through link and that the stream has no at-grade junction with the road. [w1257557299](https://www.openstreetmap.org/way/1257557299) · [w833940136](https://www.openstreetmap.org/way/833940136)
- [ ] Check Calle 99 Este and Rio Sierpre with an along-road and a cross-channel profile. Verify roadway continuity to both banks and channel continuity beneath the tagged layer-1 bridge. Flag any deck pad filling the channel and hold deck elevation until independently measured. [w1262338207](https://www.openstreetmap.org/way/1262338207) · [w833928678](https://www.openstreetmap.org/way/833928678)
- [ ] Audit the tidal flat and Río Abajo mouth mangroves against the pinned terrain. Compare cross-sections at the mapped wetland edges and across affected tile seams. Flag abrupt dry platforms and possible roof or canopy returns. Accept grading only with retained wetland extent, continuous seams and documented vertical evidence. [w1478721556](https://www.openstreetmap.org/way/1478721556) · [w225936416](https://www.openstreetmap.org/way/225936416)

### Continuidad entre equipos

- **Interchange spanning teams** · 4 · `CR1237643817` · [#144](https://github.com/Rolilink/open-pty/issues/144), [#146](https://github.com/Rolilink/open-pty/issues/146). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Change of work area along the same way** · 63 · `Sw1031877223-2` · [#145](https://github.com/Rolilink/open-pty/issues/145), [#146](https://github.com/Rolilink/open-pty/issues/146). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 101 · `Tn11741694958` · [#141](https://github.com/Rolilink/open-pty/issues/141), [#146](https://github.com/Rolilink/open-pty/issues/146). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 120 · `J10250921658` · [#145](https://github.com/Rolilink/open-pty/issues/145), [#146](https://github.com/Rolilink/open-pty/issues/146). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 28 · `LX00135` · [#141](https://github.com/Rolilink/open-pty/issues/141), [#146](https://github.com/Rolilink/open-pty/issues/146). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J10250921658
~~~

## Parques y vegetación

Hay 29 entradas municipales de 2022 para este corregimiento. La comparación se hizo por nombre. Revisa la fecha, accesos y límites en fuentes actuales. Las jornadas de plantación orientan la selección de especies. Confirma el estado actual de cada ejemplar por separado.

[Inventario de parques y jornadas de plantación](GREEN.md) · [Dirección de Gestión Ambiental](https://www.datosabiertos.gob.pa/dataset/alcaldia-de-panama-mupa-direccion-de-gestion-ambiental) · CC0

~~~sh
python3 field.py park 146 --all
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#785](https://github.com/Rolilink/open-pty/issues/785) | Barriada Morelos | Parque Lefevre · `b2-2388` | Por ubicar | — |
| [#786](https://github.com/Rolilink/open-pty/issues/786) | Barriada Santa Elena | Parque Lefevre · `b2-2389` | [n869867129](https://www.openstreetmap.org/node/869867129) | [w179837872](https://www.openstreetmap.org/way/179837872) · 22 m |
| [#787](https://github.com/Rolilink/open-pty/issues/787) | Boulevard Los Laureles | Parque Lefevre · `b2-2390` | [w50020762](https://www.openstreetmap.org/way/50020762) | — |
| [#788](https://github.com/Rolilink/open-pty/issues/788) | Chanis | Parque Lefevre · `b2-2391` | [n5485565546](https://www.openstreetmap.org/node/5485565546) | — |
| [#789](https://github.com/Rolilink/open-pty/issues/789) | Costa del Este (parte) | Parque Lefevre · `b2-2392` | Por ubicar | — |
| [#790](https://github.com/Rolilink/open-pty/issues/790) | La Unión | Parque Lefevre · `b2-2393` | Por ubicar | — |
| [#791](https://github.com/Rolilink/open-pty/issues/791) | Nuevo Reparto Panamá | Parque Lefevre · `b2-2394` | Por ubicar | — |
| [#792](https://github.com/Rolilink/open-pty/issues/792) | Panama Viejo Residences | Parque Lefevre · `b2-2395` | Por ubicar | — |
| [#793](https://github.com/Rolilink/open-pty/issues/793) | Panamá Viejo | Parque Lefevre · `b2-2396` | [w558376351](https://www.openstreetmap.org/way/558376351) | [w619171818](https://www.openstreetmap.org/way/619171818) · 37 m |
| [#794](https://github.com/Rolilink/open-pty/issues/794) | Parque del Industrial Costa del Este | Parque Lefevre · `b2-2397` | Por ubicar | — |
| [#795](https://github.com/Rolilink/open-pty/issues/795) | Parque Lefevre | Parque Lefevre · `b2-2398` | [n7784778415](https://www.openstreetmap.org/node/7784778415) | [w749970390](https://www.openstreetmap.org/way/749970390) · 11 m |
| [#796](https://github.com/Rolilink/open-pty/issues/796) | Puente del Rey | Parque Lefevre · `b2-2399` | [n9581716050](https://www.openstreetmap.org/node/9581716050) | [w619180334](https://www.openstreetmap.org/way/619180334) · 55 m |
| [#797](https://github.com/Rolilink/open-pty/issues/797) | Residencial Casa Blanca | Parque Lefevre · `b2-2402` | [w1479371857](https://www.openstreetmap.org/way/1479371857) | — |
| [#798](https://github.com/Rolilink/open-pty/issues/798) | Residencial La Fontana | Parque Lefevre · `b2-2403` | [w1479371856](https://www.openstreetmap.org/way/1479371856) | [w621300790](https://www.openstreetmap.org/way/621300790) · 117 m |
| [#799](https://github.com/Rolilink/open-pty/issues/799) | Urbanización Altos del Romeral | Parque Lefevre · `b2-2404` | [w611237908](https://www.openstreetmap.org/way/611237908) | [w621297138](https://www.openstreetmap.org/way/621297138) · 137 m |
| [#800](https://github.com/Rolilink/open-pty/issues/800) | Urbanización Chanis | Parque Lefevre · `b2-2405` | [n5485565546](https://www.openstreetmap.org/node/5485565546) · compartida | — |
| [#801](https://github.com/Rolilink/open-pty/issues/801) | Urbanización Don Ahorro | Parque Lefevre · `b2-2406` | Por ubicar | — |
| [#802](https://github.com/Rolilink/open-pty/issues/802) | Urbanización Los Pinos | Parque Lefevre · `b2-2407` | Por ubicar | — |
| [#803](https://github.com/Rolilink/open-pty/issues/803) | Urbanización San Gerardo de Mayela | Parque Lefevre · `b2-2408` | Por ubicar | — |
| [#804](https://github.com/Rolilink/open-pty/issues/804) | Urbanización Santa Marta | Parque Lefevre · `b2-2409` | [gn12280264](https://www.geonames.org/12280264/) · variante | — |
| [#805](https://github.com/Rolilink/open-pty/issues/805) | Urbanopat | Parque Lefevre · `b2-2410` | Por ubicar | — |
| [#806](https://github.com/Rolilink/open-pty/issues/806) | Villa del Rey | Parque Lefevre · `b2-2411` | Por ubicar | — |
| [#807](https://github.com/Rolilink/open-pty/issues/807) | Villa Susana | Parque Lefevre · `b2-2412` | Por ubicar | — |
| [#808](https://github.com/Rolilink/open-pty/issues/808) | Villas Costa del Este | Parque Lefevre · `b2-2413` | Por ubicar | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 1,800 | `height` 16 · `levels` 900 · `facade` 0 · `roof` 36 · `roof_detail` 3 · `prior_refs` 42 · `held_view` 1 |
| Volúmenes parciales | `part` | 171 | `height` 1 · `levels` 166 · `facade` 0 · `roof` 3 |
| Vías | `road` | 1,041 | `width` 0 · `paving` 192 · `lanes` 66 · `pedestrian` 10 · `pedestrian_width` 0 · `bicycle` 0 · `lighting` 1 · `directions` 328 · `width_paving_lanes` 0 · `none` 839 · `partial_view` 6 · `held_view` 4 · `prior_refs` 1 |
| Ramales | `ramp` | 47 | `width` 0 · `paving` 10 · `lanes` 2 · `directions` 40 · `vertical` 0 |
| Recorridos a pie | `walk` | 167 | `width` 0 · `paving` 11 · `accessible` 3 · `lighting` 0 |
| Escaleras | `stairs` | 4 | `width` 0 · `accessible` 0 · `paving` 0 · `protection` 1 · `vertical` 1 |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 43 | `vertical` 43 · `width` 0 · `lighting` 0 · `protection` 0 · `partial_view` 1 · `prior_refs` 1 |
| Túneles | `tunnel` | 13 | `vertical` 13 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 95 | `crossing` 87 · `signal` 7 · `accessible` 3 · `lighting` 0 |
| Señales luminosas | `signal` | 24 | `signal` 24 · `accessible` 0 · `lighting` 0 |
| Transporte público | `transit` | 40 | `transport` 40 · `accessible` 0 · `lighting` 0 |
| Parques y deporte | `park-sport` | 97 | `park` 96 · `accessible` 1 · `lighting` 5 · `partial_view` 1 |
| Vegetación | `vegetation` | 95 | `green` 67 · `trees` 8 |
| Red hídrica | `water` | 49 | `drain` 40 · `width` 0 · `vertical` 13 |
| Industria | `industry` | 114 | `roof` 1 · `height` 1 · `levels` 82 · `construction` 6 · `held_view` 1 · `prior_refs` 1 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 113 unidades con posibles cubiertas, 30 que requieren un recorrido de borde, 13 para revisar el uso de suelo y 11 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
