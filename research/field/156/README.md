[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#136](https://github.com/Rolilink/open-pty/issues/136) → [#156](https://github.com/Rolilink/open-pty/issues/156)

# Las Mañanitas

Panamá · [r11378321](https://www.openstreetmap.org/relation/11378321) v5 · 31 barrios urbanos y 3 lugares adicionales · 19 de 34 con pista de ubicación

[1,974 puntos](objects.csv) · [204 manzanas](blocks.csv) · [1,373 trazas](streets.csv) · [34 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#156`. En el archivo descomprimido entra en `areas/136/156/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Las Mañanitas](../maps/districts/156.webp)

Según el INEC hay 12,970 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 297 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Verify both sides of the Metro and Pan-American corridor. Check footbridges, bus stops and the grade between residential lanes and the main road.

### Secuencia

Start with the Avenida Domingo Díaz cross section at Corredor Sur. The January 2024 frames support an elevated station and open roadway below. Trace each carriageway, rail deck, ramp and pedestrian approach independently before adding supports. Check culvert continuity and residential approach grades against the pinned terrain. Hold exact elevations and site details where the photos lack a matched view.

### Revisión independiente

January 2024 frames 27–32 show traffic beneath elevated structures at Corredor Sur. The rays point to target centers and cannot identify individual decks or prove a pedestrian connection. Layer numbers give relative order only.

### A pie de calle

At these stations, grass can abut a hard edge on both the divided avenue and the graded tertiary road. Avenida Domingo Díaz has a median and separately mapped elevated routes, while Calle Unamuno has an asymmetric roadside strip. Parque Real needs a fresh frontage match. Check both road edges before extending any treatment past the visible reach.

### Límites y casos especiales

EAST01 had no matched site views. EDGE01 shows two road frontages beside elevated Línea 2. Both outlines are clipped. Neither perimeter point establishes a gate or public route.

### Primeras tareas verificables

- [ ] Check the two mapped Quebrada Las Mañanitas culvert crossings beneath the one-way links. Accept when each culvert joins the mapped open channel at both ends and each ramp profile stays continuous above it, with no open ditch cut through pavement. Hold portal geometry and invert elevations. [w1167189752](https://www.openstreetmap.org/way/1167189752) · [w29409097](https://www.openstreetmap.org/way/29409097) · [w1167189754](https://www.openstreetmap.org/way/1167189754) · [w29409058](https://www.openstreetmap.org/way/29409058)
- [ ] Audit the Las Mañanitas Metro approach. Trace both ends of the tagged steps, each one-way trunk link and the crossing and signal nodes independently. Accept a pedestrian route only where shared nodes or matched views establish each connection. List breaks and hold any inferred signal control. [w684868241](https://www.openstreetmap.org/way/684868241) · [w1256625909](https://www.openstreetmap.org/way/1256625909) · [w387214574](https://www.openstreetmap.org/way/387214574) · [w387214575](https://www.openstreetmap.org/way/387214575) · [n11761189434](https://www.openstreetmap.org/node/11761189434) · [n3905555039](https://www.openstreetmap.org/node/3905555039)
- [ ] Check whether these steps connect local residential streets in cell 98,-123. Verify both endpoints and interpret opposite incline tags in each way's digitized direction. Compare approach profiles with pinned display terrain. Accept only documented connections and flag unsupported landings or abrupt grade changes. [w1228058775](https://www.openstreetmap.org/way/1228058775) · [w1228058777](https://www.openstreetmap.org/way/1228058777)
- [ ] Audit existing outlines for the two tagged warehouses and the apartment building. Accept when each keeps its own footprint, building type and tagged levels. Require a matched roof view and separate street access evidence before assigning warehouse roof spans, loading lanes or residential entry details. [w1212430889](https://www.openstreetmap.org/way/1212430889) · [w1212430915](https://www.openstreetmap.org/way/1212430915) · [w1578096265](https://www.openstreetmap.org/way/1578096265)

### Continuidad entre equipos

- **Interchange spanning teams** · 3 · `CR1256622914` · [#156](https://github.com/Rolilink/open-pty/issues/156), [#157](https://github.com/Rolilink/open-pty/issues/157). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Adjacent structures** · 1 · `Fw1325291561-w1325291565` · [#156](https://github.com/Rolilink/open-pty/issues/156), [#157](https://github.com/Rolilink/open-pty/issues/157). Confirm linked parts, base volumes and actual party walls. A narrow gap does not imply a walkway. Preserve the original geometry until the relationship is verified.
- **Change of work area along the same way** · 51 · `Sw1053967040-5` · [#156](https://github.com/Rolilink/open-pty/issues/156), [#157](https://github.com/Rolilink/open-pty/issues/157). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 70 · `Tw1053967040` · [#156](https://github.com/Rolilink/open-pty/issues/156), [#157](https://github.com/Rolilink/open-pty/issues/157). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 48 · `J11682055031` · [#156](https://github.com/Rolilink/open-pty/issues/156), [#157](https://github.com/Rolilink/open-pty/issues/157). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 104 · `LX00219` · [#156](https://github.com/Rolilink/open-pty/issues/156), [#157](https://github.com/Rolilink/open-pty/issues/157). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J11682055031
~~~

## Parques y vegetación

Hay 21 entradas municipales de 2022 para este corregimiento. La comparación se hizo por nombre. Revisa la fecha, accesos y límites en fuentes actuales. Las jornadas de plantación orientan la selección de especies. Confirma el estado actual de cada ejemplar por separado.

[Inventario de parques y jornadas de plantación](GREEN.md) · [Dirección de Gestión Ambiental](https://www.datosabiertos.gob.pa/dataset/alcaldia-de-panama-mupa-direccion-de-gestion-ambiental) · CC0

~~~sh
python3 field.py park 156 --all
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#1034](https://github.com/Rolilink/open-pty/issues/1034) | 3 de Mayo | Ciudad Jardín Las Mañanitas · `b2-3013` | [gn12280128](https://www.geonames.org/12280128/) | [w620428788](https://www.openstreetmap.org/way/620428788) · 1 m |
| [#1035](https://github.com/Rolilink/open-pty/issues/1035) | 8 de Septiembre | Ciudad Jardín Las Mañanitas · `b2-3014` | Por ubicar | — |
| [#1036](https://github.com/Rolilink/open-pty/issues/1036) | Asentamientos Campesinos | Ciudad Jardín Las Mañanitas · `b2-3015` | Por ubicar | — |
| [#1037](https://github.com/Rolilink/open-pty/issues/1037) | Barriada Nuevo Amanecer | Ciudad Jardín Las Mañanitas · `b2-3016` | [gn12280156](https://www.geonames.org/12280156/) | [w176381684](https://www.openstreetmap.org/way/176381684) · 3 m |
| [#1038](https://github.com/Rolilink/open-pty/issues/1038) | Barriada Villa Oti | Ciudad Jardín Las Mañanitas · `b2-3017` | Por ubicar | — |
| [#1039](https://github.com/Rolilink/open-pty/issues/1039) | Ciudad Jardín Las Mañanitas | Ciudad Jardín Las Mañanitas · `b2-3018` | [n7781988673](https://www.openstreetmap.org/node/7781988673) | — |
| [#1040](https://github.com/Rolilink/open-pty/issues/1040) | Divino Niño | Ciudad Jardín Las Mañanitas · `b2-3019` | Por ubicar | — |
| [#1041](https://github.com/Rolilink/open-pty/issues/1041) | El Valle de La Primavera | Ciudad Jardín Las Mañanitas · `b2-3020` | [gn12280153](https://www.geonames.org/12280153/) | — |
| [#1042](https://github.com/Rolilink/open-pty/issues/1042) | Jardines del Este | Ciudad Jardín Las Mañanitas · `b2-3021` | Por ubicar | — |
| [#1043](https://github.com/Rolilink/open-pty/issues/1043) | La Esperanza | Ciudad Jardín Las Mañanitas · `b2-3022` | [gn12280131](https://www.geonames.org/12280131/) | — |
| [#1044](https://github.com/Rolilink/open-pty/issues/1044) | La Primavera | Ciudad Jardín Las Mañanitas · `b2-3023` | Por ubicar | — |
| [#1045](https://github.com/Rolilink/open-pty/issues/1045) | La Unión | Ciudad Jardín Las Mañanitas · `b2-3024` | [w180392912](https://www.openstreetmap.org/way/180392912) | [w620635227](https://www.openstreetmap.org/way/620635227) · 185 m |
| [#1046](https://github.com/Rolilink/open-pty/issues/1046) | Las Mañanitas | Ciudad Jardín Las Mañanitas · `b2-3025` | [n7781939253](https://www.openstreetmap.org/node/7781939253) | [w620629958](https://www.openstreetmap.org/way/620629958) · 35 m |
| [#1047](https://github.com/Rolilink/open-pty/issues/1047) | Monte Martínez No.1 | Ciudad Jardín Las Mañanitas · `b2-3026` | Por ubicar | — |
| [#1048](https://github.com/Rolilink/open-pty/issues/1048) | Monte Martínez No.2 | Ciudad Jardín Las Mañanitas · `b2-3027` | Por ubicar | — |
| [#1049](https://github.com/Rolilink/open-pty/issues/1049) | San José | Ciudad Jardín Las Mañanitas · `b2-3028` | Por ubicar | — |
| [#1050](https://github.com/Rolilink/open-pty/issues/1050) | San Lorenzo | Ciudad Jardín Las Mañanitas · `b2-3029` | [gn12280132](https://www.geonames.org/12280132/) | [w620629971](https://www.openstreetmap.org/way/620629971) · 130 m |
| [#1051](https://github.com/Rolilink/open-pty/issues/1051) | Sector Norte | Ciudad Jardín Las Mañanitas · `b2-3030` | Por ubicar | — |
| [#1052](https://github.com/Rolilink/open-pty/issues/1052) | Villa Nazareno | Ciudad Jardín Las Mañanitas · `b2-3031` | [gn12280134](https://www.geonames.org/12280134/) | — |
| [#1053](https://github.com/Rolilink/open-pty/issues/1053) | Altos de Génesis | Barriada Génesis · `b2-3035` | [w833639580](https://www.openstreetmap.org/way/833639580) | [w620651211](https://www.openstreetmap.org/way/620651211) · 92 m |
| [#1054](https://github.com/Rolilink/open-pty/issues/1054) | Barriada 16 de Julio | Barriada Génesis · `b2-3036` | Por ubicar | — |
| [#1055](https://github.com/Rolilink/open-pty/issues/1055) | Barriada Génesis | Barriada Génesis · `b2-3037` | [n7781988627](https://www.openstreetmap.org/node/7781988627) | [w620651219](https://www.openstreetmap.org/way/620651219) · 82 m |
| [#1056](https://github.com/Rolilink/open-pty/issues/1056) | Barriada Villa de Amor | Barriada Génesis · `b2-3038` | Por ubicar | — |
| [#1057](https://github.com/Rolilink/open-pty/issues/1057) | Residencial Las Américas | Residencial Las Américas · `b2-3042` | [w1212430929](https://www.openstreetmap.org/way/1212430929) | — |
| [#1059](https://github.com/Rolilink/open-pty/issues/1059) | Barriada Los Nogales | Barriada Los Nogales · `b2-3046` | [w740821812](https://www.openstreetmap.org/way/740821812) | — |
| [#1060](https://github.com/Rolilink/open-pty/issues/1060) | Barriada Los Nogales II | Barriada Los Nogales · `b2-3047` | Por ubicar | — |
| [#1061](https://github.com/Rolilink/open-pty/issues/1061) | Parque de Alicante | Barriada Los Nogales · `b2-3048` | [w1482005683](https://www.openstreetmap.org/way/1482005683) | — |
| [#1062](https://github.com/Rolilink/open-pty/issues/1062) | Urbanización Parque Real | Urbanización Parque Real · `b2-3052` | [w561127609](https://www.openstreetmap.org/way/561127609) | — |
| [#1063](https://github.com/Rolilink/open-pty/issues/1063) | Barriada Santa Mónica | Barriada Santa Mónica · `b2-3056` | [w254084148](https://www.openstreetmap.org/way/254084148) | — |
| [#1064](https://github.com/Rolilink/open-pty/issues/1064) | Barriada Tapia | Villa Daniela · `b2-3059` | [gn12280135](https://www.geonames.org/12280135/) | [w180392932](https://www.openstreetmap.org/way/180392932) · 181 m |
| [#1065](https://github.com/Rolilink/open-pty/issues/1065) | Villa Daniela | Villa Daniela · `b2-3060` | Por ubicar | — |
| [#1457](https://github.com/Rolilink/open-pty/issues/1457) | El Valle de La Colorada | El Valle de La Colorada · `p3-east-731` | Por ubicar | — |
| [#1458](https://github.com/Rolilink/open-pty/issues/1458) | La Colorada | La Colorada · `p3-east-732` | [n7781988666](https://www.openstreetmap.org/node/7781988666) | — |
| [#1459](https://github.com/Rolilink/open-pty/issues/1459) | Río Tapia Arriba | Río Tapia Arriba · `p3-east-734` | [gn12280151](https://www.geonames.org/12280151/) | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 297 | `height` 2 · `levels` 142 · `facade` 1 · `roof` 0 · `roof_detail` 0 · `partial_view` 1 |
| Volúmenes parciales | `part` | 10 | `height` 0 · `levels` 5 · `facade` 0 · `roof` 6 |
| Vías | `road` | 1,169 | `width` 0 · `paving` 95 · `lanes` 54 · `pedestrian` 0 · `pedestrian_width` 0 · `bicycle` 0 · `lighting` 0 · `directions` 149 · `width_paving_lanes` 0 · `none` 1,073 · `partial_view` 8 · `held_view` 3 |
| Ramales | `ramp` | 19 | `width` 0 · `paving` 12 · `lanes` 7 · `directions` 15 · `vertical` 0 |
| Recorridos a pie | `walk` | 75 | `width` 0 · `paving` 0 · `accessible` 0 · `lighting` 0 |
| Escaleras | `stairs` | 19 | `width` 0 · `accessible` 0 · `paving` 0 · `protection` 0 · `vertical` 8 |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 42 | `vertical` 42 · `width` 0 · `lighting` 0 · `protection` 0 · `partial_view` 1 |
| Túneles | `tunnel` | 12 | `vertical` 12 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 4 | `crossing` 4 · `signal` 0 · `accessible` 0 · `lighting` 0 |
| Señales luminosas | `signal` | 4 | `signal` 4 · `accessible` 0 · `lighting` 0 |
| Transporte público | `transit` | 39 | `transport` 23 · `accessible` 0 · `lighting` 0 · `partial_view` 1 |
| Parques y deporte | `park-sport` | 28 | `park` 28 · `accessible` 0 · `lighting` 0 · `held_view` 1 |
| Vegetación | `vegetation` | 19 | `green` 12 · `trees` 0 |
| Red hídrica | `water` | 38 | `drain` 35 · `width` 0 · `vertical` 12 |
| Industria | `industry` | 118 | `roof` 0 · `height` 1 · `levels` 40 · `construction` 0 · `held_view` 1 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 202 unidades con posibles cubiertas, 2 que requieren un recorrido de borde, 0 para revisar el uso de suelo y 0 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
