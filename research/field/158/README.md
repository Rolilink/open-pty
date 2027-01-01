[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#136](https://github.com/Rolilink/open-pty/issues/136) → [#158](https://github.com/Rolilink/open-pty/issues/158)

# 24 de Diciembre

Panamá · [r11377429](https://www.openstreetmap.org/relation/11377429) v8 · 24 barrios urbanos y 12 lugares adicionales · 20 de 36 con pista de ubicación

[4,348 puntos](objects.csv) · [473 manzanas](blocks.csv) · [2,356 trazas](streets.csv) · [27 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#158`. En el archivo descomprimido entra en `areas/136/158/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de 24 de Diciembre](../maps/districts/158.webp)

Según el INEC hay 23,639 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 1,438 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Connect Nuevo Tocumen, Felipillo and the Pan-American corridor to the ascent toward Cerro Azul. Mark changes in grade, cover and settlement density.

### Secuencia

Start with mapped crossings and street approaches along the Pan-American corridor, then fit the Megamall outline against the dated frontage views. Check the depot from public roads. Continue toward Cerro Azul using pinned terrain, keeping display grades separate from deck heights and survey measurements. Hold unsupported elevations, entrances and site details until matching views are available.

### Revisión independiente

The Megamall views cover the same side six years apart. The depot views show internal circulation. Neither set resolves public entry. At Cerro Azul the display sample cannot establish a path slope or entrance elevation.

### A pie de calle

Grass appears in the older residential corners, below the rail corridor and at the Cerro Azul verge, with different relationships to pavement and grade. Use the matched hillside verge only at its sampled frontage. Hold Calle 53 details pending a current station view and locate the Nuevo Tocumen connector independently of the through-road.

### Límites y casos especiales

EDGE01 adds views near the southwest boundary. The clipped outline leaves building containment and drainage unresolved. The depot views cannot establish logistics park access.

### Primeras tareas verificables

- [ ] Trace crossings between the Praderas Azul platforms. For each crossing, identify both connected walk endpoints or record the gap. Check which two are tagged uncontrolled and hold curb ramps and markings until verified. [n10856694452](https://www.openstreetmap.org/node/10856694452) · [n10856694454](https://www.openstreetmap.org/node/10856694454) · [n10856694466](https://www.openstreetmap.org/node/10856694466) · [n10856694467](https://www.openstreetmap.org/node/10856694467) · [n10856694469](https://www.openstreetmap.org/node/10856694469) · [n10856694470](https://www.openstreetmap.org/node/10856694470)
- [ ] Review one end-to-end Calle Zarapito block as a concrete living street. Verify shared access for people walking, cycling and driving and the tagged 10 km/h limit. Locate any separate sidewalk before drawing one. [w180016094](https://www.openstreetmap.org/way/180016094)
- [ ] Audit Vereda Cruza as a footway with a ford and tagged 20% incline. Compare approach profiles against pinned display terrain. Mark the ford and bicycle restriction in the route check and hold water depth and step-free access. [w921110041](https://www.openstreetmap.org/way/921110041)
- [ ] Take a section through each mapped road crossing of Quebrada Cabuyita. Verify deck continuity into both approaches and continuous stream topology beneath the layer 1 spans. Record unresolved clearance separately from estimated ground. [w1167445407](https://www.openstreetmap.org/way/1167445407) · [w1167445409](https://www.openstreetmap.org/way/1167445409) · [w585762939](https://www.openstreetmap.org/way/585762939)

### Continuidad entre equipos

- **Interchange spanning teams** · 1 · `CR1242398127` · [#157](https://github.com/Rolilink/open-pty/issues/157), [#158](https://github.com/Rolilink/open-pty/issues/158). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Change of work area along the same way** · 43 · `Sw1088635171-2` · [#158](https://github.com/Rolilink/open-pty/issues/158), [#159](https://github.com/Rolilink/open-pty/issues/159). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 71 · `Tr14500209` · [#157](https://github.com/Rolilink/open-pty/issues/157), [#158](https://github.com/Rolilink/open-pty/issues/158). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 51 · `J1026979109` · [#158](https://github.com/Rolilink/open-pty/issues/158), [#159](https://github.com/Rolilink/open-pty/issues/159). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 51 · `LX00574` · [#157](https://github.com/Rolilink/open-pty/issues/157), [#158](https://github.com/Rolilink/open-pty/issues/158). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J1026979109
~~~

## Parques y vegetación

Hay 25 entradas municipales de 2022 para este corregimiento. La comparación se hizo por nombre. Revisa la fecha, accesos y límites en fuentes actuales. Las jornadas de plantación orientan la selección de especies. Confirma el estado actual de cada ejemplar por separado.

[Inventario de parques y jornadas de plantación](GREEN.md) · [Dirección de Gestión Ambiental](https://www.datosabiertos.gob.pa/dataset/alcaldia-de-panama-mupa-direccion-de-gestion-ambiental) · CC0

~~~sh
python3 field.py park 158 --all
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#1111](https://github.com/Rolilink/open-pty/issues/1111) | Alto de Cabuya o Cabuyita | Alto de Cabuya o Cabuyita · `b2-3066` | [gn10180071](https://www.geonames.org/10180071/) · variante | — |
| [#1112](https://github.com/Rolilink/open-pty/issues/1112) | El Valle de Cerro Azul | Alto de Cabuya o Cabuyita · `b2-3067` | [gn3714612](https://www.geonames.org/3714612/) | [w380123450](https://www.openstreetmap.org/way/380123450) · 138 m |
| [#1113](https://github.com/Rolilink/open-pty/issues/1113) | Felipillo | Felipillo o Flor de Caña · `b2-3071` | [w1354183736](https://www.openstreetmap.org/way/1354183736) | [w388518506](https://www.openstreetmap.org/way/388518506) · 8 m |
| [#1114](https://github.com/Rolilink/open-pty/issues/1114) | Los Llanos | Felipillo o Flor de Caña · `b2-3072` | [n12542768014](https://www.openstreetmap.org/node/12542768014) | — |
| [#1115](https://github.com/Rolilink/open-pty/issues/1115) | Monte Rico | Monte Rico · `b2-3076` | [n3120547829](https://www.openstreetmap.org/node/3120547829) | — |
| [#1116](https://github.com/Rolilink/open-pty/issues/1116) | Urbanización Los Duraznos | Monte Rico · `b2-3077` | Por ubicar | — |
| [#1117](https://github.com/Rolilink/open-pty/issues/1117) | Vista de Valle Azul | Monte Rico · `b2-3078` | Por ubicar | — |
| [#1118](https://github.com/Rolilink/open-pty/issues/1118) | Nueva Esperanza | Nueva Esperanza · `b2-3082` | [n7779726950](https://www.openstreetmap.org/node/7779726950) | [w620953318](https://www.openstreetmap.org/way/620953318) · 37 m |
| [#1119](https://github.com/Rolilink/open-pty/issues/1119) | Nuevo Progreso | Nueva Esperanza · `b2-3083` | Por ubicar | — |
| [#1120](https://github.com/Rolilink/open-pty/issues/1120) | Sector El Bajo | Nueva Esperanza · `b2-3084` | [n12542768015](https://www.openstreetmap.org/node/12542768015) · variante | — |
| [#1121](https://github.com/Rolilink/open-pty/issues/1121) | Altos del Ángel | Urbanización Nuevo Tocumen · `b2-3088` | [n10856872108](https://www.openstreetmap.org/node/10856872108) | [w387391654](https://www.openstreetmap.org/way/387391654) · 9 m |
| [#1122](https://github.com/Rolilink/open-pty/issues/1122) | Los Cántaros | Urbanización Nuevo Tocumen · `b2-3089` | [w1577525315](https://www.openstreetmap.org/way/1577525315) | — |
| [#1123](https://github.com/Rolilink/open-pty/issues/1123) | Urbanización Nuevo Tocumen | Urbanización Nuevo Tocumen · `b2-3090` | [n4939166059](https://www.openstreetmap.org/node/4939166059) | [w621263596](https://www.openstreetmap.org/way/621263596) · 32 m |
| [#1124](https://github.com/Rolilink/open-pty/issues/1124) | Barriada Rubén Dario Paredes | Barriada Rubén Dario Paredes · `b2-3094` | [n4940206478](https://www.openstreetmap.org/node/4940206478) | — |
| [#1125](https://github.com/Rolilink/open-pty/issues/1125) | Barriada Rubén Dario Paredes No.1 | Barriada Rubén Dario Paredes · `b2-3095` | Por ubicar | — |
| [#1126](https://github.com/Rolilink/open-pty/issues/1126) | Urbanización Villa Aurora | Vista Hermosa · `b2-3099` | Por ubicar | — |
| [#1127](https://github.com/Rolilink/open-pty/issues/1127) | Villas de Altamira | Vista Hermosa · `b2-3100` | Por ubicar | — |
| [#1128](https://github.com/Rolilink/open-pty/issues/1128) | Vista Hermosa | Vista Hermosa · `b2-3101` | [n7781555064](https://www.openstreetmap.org/node/7781555064) | — |
| [#1129](https://github.com/Rolilink/open-pty/issues/1129) | Barriada 24 de Diciembre | Barriada 24 de Diciembre · `b2-3104` | [n4941268891](https://www.openstreetmap.org/node/4941268891) | — |
| [#1130](https://github.com/Rolilink/open-pty/issues/1130) | Ciudad de Dios | Barriada 24 de Diciembre · `b2-3105` | Por ubicar | — |
| [#1131](https://github.com/Rolilink/open-pty/issues/1131) | P.H. Monte Bello | Pradera Azul · `b2-3109` | [w1055231967](https://www.openstreetmap.org/way/1055231967) | — |
| [#1132](https://github.com/Rolilink/open-pty/issues/1132) | P.H. Vallejo | Pradera Azul · `b2-3110` | [w1055233409](https://www.openstreetmap.org/way/1055233409) | [w620953263](https://www.openstreetmap.org/way/620953263) · 76 m |
| [#1133](https://github.com/Rolilink/open-pty/issues/1133) | Residencial Palo Alto | Pradera Azul · `b2-3111` | [w618627365](https://www.openstreetmap.org/way/618627365) · variante | — |
| [#1134](https://github.com/Rolilink/open-pty/issues/1134) | Residencial Verona | Pradera Azul · `b2-3112` | [w1167435958](https://www.openstreetmap.org/way/1167435958) | — |
| [#1465](https://github.com/Rolilink/open-pty/issues/1465) | Altos de Cerro Azul (parte) | Altos de Cerro Azul · `p3-east-741` | [n7781660230](https://www.openstreetmap.org/node/7781660230) | — |
| [#1466](https://github.com/Rolilink/open-pty/issues/1466) | Altos de Utivé (parte) | Altos de Utivé · `p3-east-742` | [gn12275548](https://www.geonames.org/12275548/) | — |
| [#1467](https://github.com/Rolilink/open-pty/issues/1467) | Buena Vista No.1 | Buena Vista No.1 · `p3-east-745` | Por ubicar | — |
| [#1468](https://github.com/Rolilink/open-pty/issues/1468) | Cerro Azul (parte) | Cerro Azul · `p3-east-746` | Por ubicar | — |
| [#1469](https://github.com/Rolilink/open-pty/issues/1469) | El Lago | El Lago · `p3-east-747` | Por ubicar | — |
| [#1470](https://github.com/Rolilink/open-pty/issues/1470) | Finca Felipillo | Finca Felipillo · `p3-east-749` | Por ubicar | — |
| [#1471](https://github.com/Rolilink/open-pty/issues/1471) | Las Nubes | Las Nubes · `p3-east-750` | [gn12275582](https://www.geonames.org/12275582/) | — |
| [#1472](https://github.com/Rolilink/open-pty/issues/1472) | Las Vistas | Las Vistas · `p3-east-751` | [gn12280149](https://www.geonames.org/12280149/) | — |
| [#1473](https://github.com/Rolilink/open-pty/issues/1473) | Praderas de Cerro Azul | Praderas de Cerro Azul · `p3-east-755` | Por ubicar | — |
| [#1474](https://github.com/Rolilink/open-pty/issues/1474) | Rancho Café | Rancho Café · `p3-east-756` | [n7781589074](https://www.openstreetmap.org/node/7781589074) | — |
| [#1475](https://github.com/Rolilink/open-pty/issues/1475) | San Pedro | San Pedro · `p3-east-757` | [gn12280147](https://www.geonames.org/12280147/) | — |
| [#1476](https://github.com/Rolilink/open-pty/issues/1476) | Villa Belén | Villa Belén · `p3-east-759` | Por ubicar | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 1,438 | `height` 19 · `levels` 1,000 · `facade` 0 · `roof` 1 · `roof_detail` 1 · `partial_view` 1 |
| Volúmenes parciales | `part` | 0 | Sin registros |
| Vías | `road` | 1,961 | `width` 2 · `paving` 686 · `lanes` 168 · `pedestrian` 13 · `pedestrian_width` 0 · `bicycle` 2 · `lighting` 11 · `directions` 258 · `width_paving_lanes` 2 · `none` 1,273 · `held_view` 3 · `partial_view` 6 |
| Ramales | `ramp` | 22 | `width` 0 · `paving` 15 · `lanes` 7 · `directions` 22 · `vertical` 2 |
| Recorridos a pie | `walk` | 227 | `width` 3 · `paving` 9 · `accessible` 0 · `lighting` 1 |
| Escaleras | `stairs` | 13 | `width` 0 · `accessible` 0 · `paving` 0 · `protection` 0 · `vertical` 9 |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 65 | `vertical` 65 · `width` 0 · `lighting` 0 · `protection` 0 |
| Túneles | `tunnel` | 24 | `vertical` 24 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 46 | `crossing` 37 · `signal` 0 · `accessible` 0 · `lighting` 0 |
| Señales luminosas | `signal` | 1 | `signal` 1 · `accessible` 0 · `lighting` 0 |
| Transporte público | `transit` | 42 | `transport` 33 · `accessible` 0 · `lighting` 0 · `partial_view` 1 |
| Parques y deporte | `park-sport` | 91 | `park` 91 · `accessible` 0 · `lighting` 6 |
| Vegetación | `vegetation` | 50 | `green` 21 · `trees` 0 |
| Red hídrica | `water` | 88 | `drain` 69 · `width` 2 · `vertical` 24 |
| Industria | `industry` | 93 | `roof` 0 · `height` 0 · `levels` 78 · `construction` 0 · `held_view` 1 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 382 unidades con posibles cubiertas, 83 que requieren un recorrido de borde, 4 para revisar el uso de suelo y 4 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
