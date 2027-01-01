[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#133](https://github.com/Rolilink/open-pty/issues/133) → [#144](https://github.com/Rolilink/open-pty/issues/144)

# Pueblo Nuevo

Panamá · [r11385357](https://www.openstreetmap.org/relation/11385357) v15 · 20 barrios urbanos y 0 lugares adicionales · 11 de 20 con pista de ubicación

[7,153 puntos](objects.csv) · [55 manzanas](blocks.csv) · [2,282 trazas](streets.csv) · [32 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#144`. En el archivo descomprimido entra en `areas/133/144/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Pueblo Nuevo](../maps/districts/144.webp)

Según el INEC hay 9,192 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 2,862 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Check Hato Pintado, the Vía España frontage and the Line 1 approaches. Follow sidewalk grade through each intersection.

### Secuencia

Start with sidewalk continuity and grade at crossings, then field-check the park edge and transit approaches. Use the paired street angles to refine the mall frontage and San Roque relief after matching corners and neighboring footprints. Keep the pinned terrain as estimated ground, verify deck separation independently, and hold the factory visuals pending matched perimeter and roof views.

### Revisión independiente

Frames 52 and 54 sample one side of the mall, and 56 leaves the podium boundary uncertain. For transit, wheelchair=yes at n5213877062 cannot establish a step-free route. At Calle Primavera, w1137167213 is tagged as a culverted stream without a supplied name. Hold the Santa Elena attribution.

### A pie de calle

Keep the walking edge tied to each frontage. Avenida 3 A Norte has parking aprons, Avenida 12 de Octubre has a crossing approach beside elevated rail, and La Pulida has a wall above a lower frontage. Limit each treatment to its matched reach. Verify path continuity, curb transitions and layer changes from the footway before extending.

### Límites y casos especiales

EDGE01 samples the southeast corner of the industrial area. Both maps crop the full outline. The 5 m offset to w1326084940 applies to the CENTRO01 point, so it cannot locate a corner gate.

### Primeras tareas verificables

- [ ] Audit the Fernández de Córdoba approach. Match the crossing and signal to their actual junction legs and distinguish the rail stop position from the station structure. Document both curb endpoints and grade breaks, leaving ramp geometry pending where unverified. [n10873535875](https://www.openstreetmap.org/node/10873535875) · [n356508479](https://www.openstreetmap.org/node/356508479) · [n13186124658](https://www.openstreetmap.org/node/13186124658) · [w386376785](https://www.openstreetmap.org/way/386376785)
- [ ] Audit walking access around Pueblo Nuevo station. Confirm that pedestrian routing excludes both foot=no links, check both ends of the covered steps independently, and verify a continuous step-free route before encoding one from the station's wheelchair tag. [n5213877062](https://www.openstreetmap.org/node/5213877062) · [n13186119245](https://www.openstreetmap.org/node/13186119245) · [w1294793302](https://www.openstreetmap.org/way/1294793302) · [w1053790220](https://www.openstreetmap.org/way/1053790220) · [w1053790221](https://www.openstreetmap.org/way/1053790221)
- [ ] Section residential Calle Primavera at the Quebrada Santa Elena plan overlap. Check road and sidewalk grade on both approaches, preserve the layer -1 culvert below the road with no shared junction, and hold invert and portal heights until measured. [w623142674](https://www.openstreetmap.org/way/623142674) · [w1137167213](https://www.openstreetmap.org/way/1137167213)
- [ ] Check both tagged footway bridges against Río Matasnillo. Trace each deck to its landings, verify ground contact on both banks and keep the stream below. Record any unresolved landing, continuity or clearance separately from estimated terrain. [w1282532044](https://www.openstreetmap.org/way/1282532044) · [w1282532048](https://www.openstreetmap.org/way/1282532048) · [w1169334621](https://www.openstreetmap.org/way/1169334621)

### Continuidad entre equipos

- **Interchange spanning teams** · 15 · `CR1053790220` · [#143](https://github.com/Rolilink/open-pty/issues/143), [#144](https://github.com/Rolilink/open-pty/issues/144). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Adjacent structures** · 2 · `Fw581774546-w581774547` · [#143](https://github.com/Rolilink/open-pty/issues/143), [#144](https://github.com/Rolilink/open-pty/issues/144). Confirm linked parts, base volumes and actual party walls. A narrow gap does not imply a walkway. Preserve the original geometry until the relationship is verified.
- **Change of work area along the same way** · 43 · `Sw1053790220-3` · [#143](https://github.com/Rolilink/open-pty/issues/143), [#144](https://github.com/Rolilink/open-pty/issues/144). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 101 · `Tn10873535862` · [#141](https://github.com/Rolilink/open-pty/issues/141), [#144](https://github.com/Rolilink/open-pty/issues/144). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 151 · `J10158809629` · [#140](https://github.com/Rolilink/open-pty/issues/140), [#144](https://github.com/Rolilink/open-pty/issues/144). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 94 · `LX00193` · [#143](https://github.com/Rolilink/open-pty/issues/143), [#144](https://github.com/Rolilink/open-pty/issues/144). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J10158809629
~~~

## Parques y vegetación

Hay 14 entradas municipales de 2022 para este corregimiento. La comparación se hizo por nombre. Revisa la fecha, accesos y límites en fuentes actuales. Las jornadas de plantación orientan la selección de especies. Confirma el estado actual de cada ejemplar por separado.

[Inventario de parques y jornadas de plantación](GREEN.md) · [Dirección de Gestión Ambiental](https://www.datosabiertos.gob.pa/dataset/alcaldia-de-panama-mupa-direccion-de-gestion-ambiental) · CC0

~~~sh
python3 field.py park 144 --all
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#731](https://github.com/Rolilink/open-pty/issues/731) | Alto de Los Sauces | Pueblo Nuevo · `b2-2322` | Por ubicar | — |
| [#732](https://github.com/Rolilink/open-pty/issues/732) | Hato Pintado | Pueblo Nuevo · `b2-2323` | [n13226955712](https://www.openstreetmap.org/node/13226955712) | [w179835840](https://www.openstreetmap.org/way/179835840) · 143 m |
| [#733](https://github.com/Rolilink/open-pty/issues/733) | La Florida | Pueblo Nuevo · `b2-2324` | Por ubicar | — |
| [#734](https://github.com/Rolilink/open-pty/issues/734) | La Loma | Pueblo Nuevo · `b2-2325` | [n13226955711](https://www.openstreetmap.org/node/13226955711) | — |
| [#735](https://github.com/Rolilink/open-pty/issues/735) | La Pradera | Pueblo Nuevo · `b2-2326` | [w1491268656](https://www.openstreetmap.org/way/1491268656) | — |
| [#736](https://github.com/Rolilink/open-pty/issues/736) | Las Sabanas | Pueblo Nuevo · `b2-2327` | Por ubicar | — |
| [#737](https://github.com/Rolilink/open-pty/issues/737) | Los Antares | Pueblo Nuevo · `b2-2328` | [w1327119872](https://www.openstreetmap.org/way/1327119872) | — |
| [#738](https://github.com/Rolilink/open-pty/issues/738) | Los Guayacanes | Pueblo Nuevo · `b2-2329` | Por ubicar | — |
| [#739](https://github.com/Rolilink/open-pty/issues/739) | Los Pinos | Pueblo Nuevo · `b2-2330` | [n13228734782](https://www.openstreetmap.org/node/13228734782) | [w623167660](https://www.openstreetmap.org/way/623167660) · 136 m |
| [#740](https://github.com/Rolilink/open-pty/issues/740) | Nidia Endara | Pueblo Nuevo · `b2-2331` | Por ubicar | — |
| [#741](https://github.com/Rolilink/open-pty/issues/741) | P.H. Central Park | Pueblo Nuevo · `b2-2332` | [w1282532031](https://www.openstreetmap.org/way/1282532031) | [w555297608](https://www.openstreetmap.org/way/555297608) · 92 m |
| [#742](https://github.com/Rolilink/open-pty/issues/742) | Pueblo Nuevo | Pueblo Nuevo · `b2-2333` | [n7788693466](https://www.openstreetmap.org/node/7788693466) | [w179835840](https://www.openstreetmap.org/way/179835840) · 26 m |
| [#743](https://github.com/Rolilink/open-pty/issues/743) | Residencial Hampton Court | Pueblo Nuevo · `b2-2334` | [w1287168080](https://www.openstreetmap.org/way/1287168080) | [w386249709](https://www.openstreetmap.org/way/386249709) · 137 m |
| [#744](https://github.com/Rolilink/open-pty/issues/744) | Residencial San Fernando | Pueblo Nuevo · `b2-2335` | [w1286968719](https://www.openstreetmap.org/way/1286968719) | [w1264283462](https://www.openstreetmap.org/way/1264283462) · 183 m |
| [#745](https://github.com/Rolilink/open-pty/issues/745) | Sector Chelca | Pueblo Nuevo · `b2-2336` | Por ubicar | — |
| [#746](https://github.com/Rolilink/open-pty/issues/746) | Urbanización El Nácar | Pueblo Nuevo · `b2-2337` | Por ubicar | — |
| [#747](https://github.com/Rolilink/open-pty/issues/747) | Urbanización La Colina | Pueblo Nuevo · `b2-2338` | Por ubicar | — |
| [#748](https://github.com/Rolilink/open-pty/issues/748) | Villa Bonanza | Pueblo Nuevo · `b2-2339` | Por ubicar | — |
| [#749](https://github.com/Rolilink/open-pty/issues/749) | Villa Lucena | Pueblo Nuevo · `b2-2340` | [w1327055623](https://www.openstreetmap.org/way/1327055623) | [w1264268716](https://www.openstreetmap.org/way/1264268716) · 196 m |
| [#750](https://github.com/Rolilink/open-pty/issues/750) | Vista Hermosa | Pueblo Nuevo · `b2-2341` | [n13233855399](https://www.openstreetmap.org/node/13233855399) | [w82306601](https://www.openstreetmap.org/way/82306601) · 5 m |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 2,862 | `height` 39 · `levels` 2,800 · `facade` 1 · `roof` 128 · `roof_detail` 9 · `prior_refs` 17 · `partial_view` 2 |
| Volúmenes parciales | `part` | 299 | `height` 2 · `levels` 270 · `facade` 0 · `roof` 35 |
| Vías | `road` | 845 | `width` 0 · `paving` 140 · `lanes` 70 · `pedestrian` 0 · `pedestrian_width` 0 · `bicycle` 0 · `lighting` 0 · `directions` 169 · `width_paving_lanes` 0 · `none` 698 · `partial_view` 9 · `held_view` 1 |
| Ramales | `ramp` | 18 | `width` 0 · `paving` 10 · `lanes` 1 · `directions` 18 · `vertical` 0 |
| Recorridos a pie | `walk` | 89 | `width` 0 · `paving` 4 · `accessible` 0 · `lighting` 2 |
| Escaleras | `stairs` | 7 | `width` 0 · `accessible` 0 · `paving` 0 · `protection` 0 · `vertical` 0 |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 30 | `vertical` 30 · `width` 0 · `lighting` 0 · `protection` 0 |
| Túneles | `tunnel` | 10 | `vertical` 10 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 62 | `crossing` 58 · `signal` 0 · `accessible` 0 · `lighting` 0 |
| Señales luminosas | `signal` | 17 | `signal` 17 · `accessible` 0 · `lighting` 0 |
| Transporte público | `transit` | 53 | `transport` 36 · `accessible` 1 · `lighting` 1 |
| Parques y deporte | `park-sport` | 71 | `park` 71 · `accessible` 1 · `lighting` 0 · `partial_view` 1 |
| Vegetación | `vegetation` | 190 | `green` 110 · `trees` 1 |
| Red hídrica | `water` | 28 | `drain` 28 · `width` 0 · `vertical` 10 |
| Industria | `industry` | 99 | `roof` 7 · `height` 6 · `levels` 57 · `construction` 2 · `held_view` 1 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 18 unidades con posibles cubiertas, 2 que requieren un recorrido de borde, 7 para revisar el uso de suelo y 28 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
