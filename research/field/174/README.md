[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#138](https://github.com/Rolilink/open-pty/issues/138) → [#174](https://github.com/Rolilink/open-pty/issues/174)

# Chilibre

Panamá · [r11480533](https://www.openstreetmap.org/relation/11480533) v15 · 35 barrios urbanos y 11 lugares adicionales · 27 de 46 con pista de ubicación

[1,361 puntos](objects.csv) · [90 manzanas](blocks.csv) · [872 trazas](streets.csv) · [40 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#174`. En el archivo descomprimido entra en `areas/138/174/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Chilibre](../maps/districts/174.webp)

Según el INEC hay 14,975 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 107 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Review the Chagres crossings, San Vicente, Parque Norte and the northern approach to Colón. Confirm bridge clearance and coverage beyond each bank.

### Secuencia

Start with the Chagres deck, both bank tie-ins and the Don Bosco pedestrian transfer. Use the 26 December 2026 OSM extract for topology and the 2024–2025 frames for dated comparisons. Check residential crossings and drainage before grading approaches. Treat GLO-30 EGM2008 as a surface model with vegetation and roof returns. Hold engineered elevations, unverified access and off-target building detail.

### Revisión independiente

The Chagres plan supports one road deck. Frames 17–19 leave the underside and bank transitions unresolved. At Zona Paga, matching roof edges in 21 and 22 could belong to different bays. A pedestrian transfer to Don Bosco remains unverified.

### A pie de calle

Treat the grass bank by the parallel residential line, the marked primary approach with roadside platform context, and La Cantera's grass-separated walk as distinct settings. Grass recurs at the two outer samples, with different pedestrian provision. Verify the hidden line from within it and trace the visible walk to the stream crossing before extending either treatment.

### Límites y casos especiales

NORTH01 had no Transbal photo. EDGE01 shows the eastern edge beside Carretera Transístmica. Both plans crop the industrial polygon, so the full boundary and wall ownership remain unverified.

### Primeras tareas verificables

- [ ] Locate the tagged crossing relative to the Puente Chilibrillo deck ends in cell (-86,-194). Accept a pedestrian connection only after both landing points and its deck or approach level are confirmed. Record any missing sidewalk or curb evidence. [n11691993080](https://www.openstreetmap.org/node/11691993080) · [w1257617932](https://www.openstreetmap.org/way/1257617932)
- [ ] Profile the layer 1 residential bridge over Quebrada del Macho at (-47,-139). Check that both approaches meet the deck, the stream continues underneath and no road-to-stream junction is introduced. Hold clearance and bank edits pending measured levels. [w1250494573](https://www.openstreetmap.org/way/1250494573) · [w834720572](https://www.openstreetmap.org/way/834720572)
- [ ] Audit the stream and Panamá–Colón motorway overlap at (-105,-172). Trace the stream on both sides of the carriageway and require evidence of the crossing structure before modeling it. Keep the drainage route and motorway separate and record the unresolved crossing type. [w1551765161](https://www.openstreetmap.org/way/1551765161) · [w380676221](https://www.openstreetmap.org/way/380676221)
- [ ] Review the issue 171 seam at (-59,-132), where the residential way itself carries tunnel=culvert and layer=-1. Confirm which feature is enclosed and where both ends surface before assigning a tunnel or changing the grade. Keep road and stream connectivity separate pending review. [w1269165085](https://www.openstreetmap.org/way/1269165085) · [w842451741](https://www.openstreetmap.org/way/842451741)

### Continuidad entre equipos

- **Change of work area along the same way** · 39 · `Sw1077543003-2` · [#150](https://github.com/Rolilink/open-pty/issues/150), [#174](https://github.com/Rolilink/open-pty/issues/174). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 62 · `Tn11694981140` · [#174](https://github.com/Rolilink/open-pty/issues/174), [#175](https://github.com/Rolilink/open-pty/issues/175). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 49 · `J11623889612` · [#173](https://github.com/Rolilink/open-pty/issues/173), [#174](https://github.com/Rolilink/open-pty/issues/174). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 22 · `LX00328` · [#150](https://github.com/Rolilink/open-pty/issues/150), [#174](https://github.com/Rolilink/open-pty/issues/174). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J11623889612
~~~

## Parques y vegetación

Hay 8 entradas municipales de 2022 para este corregimiento. La comparación se hizo por nombre. Revisa la fecha, accesos y límites en fuentes actuales. Las jornadas de plantación orientan la selección de especies. Confirma el estado actual de cada ejemplar por separado.

[Inventario de parques y jornadas de plantación](GREEN.md) · [Dirección de Gestión Ambiental](https://www.datosabiertos.gob.pa/dataset/alcaldia-de-panama-mupa-direccion-de-gestion-ambiental) · CC0

~~~sh
python3 field.py park 174 --all
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#599](https://github.com/Rolilink/open-pty/issues/599) | Barrio Lindo | Chilibre Centro · `b2-2748` | [n5545685905](https://www.openstreetmap.org/node/5545685905) | — |
| [#600](https://github.com/Rolilink/open-pty/issues/600) | Chilibre Centro | Chilibre Centro · `b2-2749` | Por ubicar | — |
| [#601](https://github.com/Rolilink/open-pty/issues/601) | Don Bosco | Chilibre Centro · `b2-2750` | [n7789972776](https://www.openstreetmap.org/node/7789972776) | — |
| [#602](https://github.com/Rolilink/open-pty/issues/602) | Llano Verde | Chilibre Centro · `b2-2751` | [gn12245847](https://www.geonames.org/12245847/) | — |
| [#603](https://github.com/Rolilink/open-pty/issues/603) | Los Caobos | Chilibre Centro · `b2-2752` | Por ubicar | — |
| [#604](https://github.com/Rolilink/open-pty/issues/604) | María Eugenia | Chilibre Centro · `b2-2753` | [gn3704545](https://www.geonames.org/3704545/) | [w621616541](https://www.openstreetmap.org/way/621616541) · 5 m |
| [#605](https://github.com/Rolilink/open-pty/issues/605) | Agua Buena | San Vicente · `b2-2757` | [n2909917317](https://www.openstreetmap.org/node/2909917317) | — |
| [#606](https://github.com/Rolilink/open-pty/issues/606) | Alto Lino | San Vicente · `b2-2758` | [gn12245845](https://www.geonames.org/12245845/) | — |
| [#607](https://github.com/Rolilink/open-pty/issues/607) | Altos del Río | San Vicente · `b2-2759` | Por ubicar | — |
| [#608](https://github.com/Rolilink/open-pty/issues/608) | El Roble | San Vicente · `b2-2760` | [gn12245824](https://www.geonames.org/12245824/) | — |
| [#609](https://github.com/Rolilink/open-pty/issues/609) | El Sitio | San Vicente · `b2-2761` | [gn13449628](https://www.geonames.org/13449628/) | — |
| [#610](https://github.com/Rolilink/open-pty/issues/610) | La Esmeralda | San Vicente · `b2-2762` | [gn12245846](https://www.geonames.org/12245846/) | — |
| [#611](https://github.com/Rolilink/open-pty/issues/611) | La Fe | San Vicente · `b2-2763` | [gn12245844](https://www.geonames.org/12245844/) | — |
| [#612](https://github.com/Rolilink/open-pty/issues/612) | La Unión | San Vicente · `b2-2764` | [n7792737112](https://www.openstreetmap.org/node/7792737112) | — |
| [#613](https://github.com/Rolilink/open-pty/issues/613) | Pedernal | San Vicente · `b2-2765` | [gn10180031](https://www.geonames.org/10180031/) | [w622800596](https://www.openstreetmap.org/way/622800596) · 152 m |
| [#614](https://github.com/Rolilink/open-pty/issues/614) | Quebrada Ancha (parte) | San Vicente · `b2-2766` | Por ubicar | — |
| [#615](https://github.com/Rolilink/open-pty/issues/615) | San Vicente | San Vicente · `b2-2767` | [n7792737113](https://www.openstreetmap.org/node/7792737113) | — |
| [#616](https://github.com/Rolilink/open-pty/issues/616) | Villa Nueva | San Vicente · `b2-2768` | Por ubicar | — |
| [#617](https://github.com/Rolilink/open-pty/issues/617) | Agua Bendita | Villa Unida · `b2-2772` | [gn3715129](https://www.geonames.org/3715129/) | [w620933472](https://www.openstreetmap.org/way/620933472) · 198 m |
| [#618](https://github.com/Rolilink/open-pty/issues/618) | Alto de Jalisco | Villa Unida · `b2-2773` | [gn12247929](https://www.geonames.org/12247929/) | — |
| [#619](https://github.com/Rolilink/open-pty/issues/619) | Brisas del Chagres | Villa Unida · `b2-2774` | Por ubicar | — |
| [#620](https://github.com/Rolilink/open-pty/issues/620) | Buenos Aires | Villa Unida · `b2-2775` | [n7789972756](https://www.openstreetmap.org/node/7789972756) | [w554041173](https://www.openstreetmap.org/way/554041173) · 84 m |
| [#621](https://github.com/Rolilink/open-pty/issues/621) | Chilibrillo | Villa Unida · `b2-2778` | [gn3712450](https://www.geonames.org/3712450/) | [w365762201](https://www.openstreetmap.org/way/365762201) · 15 m |
| [#622](https://github.com/Rolilink/open-pty/issues/622) | Jesús de Nazareth | Villa Unida · `b2-2779` | Por ubicar | — |
| [#623](https://github.com/Rolilink/open-pty/issues/623) | La Esperanza | Villa Unida · `b2-2780` | [gn12247931](https://www.geonames.org/12247931/) | — |
| [#624](https://github.com/Rolilink/open-pty/issues/624) | La Primavera | Villa Unida · `b2-2781` | Por ubicar | — |
| [#625](https://github.com/Rolilink/open-pty/issues/625) | La Vaquita | Villa Unida · `b2-2782` | [gn12247930](https://www.geonames.org/12247930/) | [w620938641](https://www.openstreetmap.org/way/620938641) · 66 m |
| [#626](https://github.com/Rolilink/open-pty/issues/626) | Las Huacas (parte) | Villa Unida · `b2-2783` | [gn3706486](https://www.geonames.org/3706486/) | — |
| [#627](https://github.com/Rolilink/open-pty/issues/627) | Las Palmitas | Villa Unida · `b2-2784` | [gn12247928](https://www.geonames.org/12247928/) | [w622800641](https://www.openstreetmap.org/way/622800641) · 2 m |
| [#628](https://github.com/Rolilink/open-pty/issues/628) | Lucha Franco o Viento Franco | Villa Unida · `b2-2785` | [gn3700104](https://www.geonames.org/3700104/) · variante | — |
| [#629](https://github.com/Rolilink/open-pty/issues/629) | Nuevo Chagres | Villa Unida · `b2-2786` | [gn12247923](https://www.geonames.org/12247923/) | [w1257612385](https://www.openstreetmap.org/way/1257612385) · 158 m |
| [#630](https://github.com/Rolilink/open-pty/issues/630) | Nuevo Progreso | Villa Unida · `b2-2787` | [gn12247924](https://www.geonames.org/12247924/) | [w177689246](https://www.openstreetmap.org/way/177689246) · 87 m |
| [#631](https://github.com/Rolilink/open-pty/issues/631) | Villa Unida | Villa Unida · `b2-2788` | [n7792737206](https://www.openstreetmap.org/node/7792737206) | [w554039757](https://www.openstreetmap.org/way/554039757) · 56 m |
| [#632](https://github.com/Rolilink/open-pty/issues/632) | Praderas del Norte (parte) | Las Cumbres · `b2-2792` | Por ubicar | — |
| [#633](https://github.com/Rolilink/open-pty/issues/633) | Ciudad Atenas | Ciudad Atenas · `b2-2796` | Por ubicar | — |
| [#1390](https://github.com/Rolilink/open-pty/issues/1390) | Alcalde Díaz Rural | Alcalde Díaz Rural · `p3-east-613` | [gn12245823](https://www.geonames.org/12245823/) | — |
| [#1391](https://github.com/Rolilink/open-pty/issues/1391) | Altos de Ñajú | Altos de Ñajú · `p3-east-614` | Por ubicar | — |
| [#1392](https://github.com/Rolilink/open-pty/issues/1392) | Cerro Bachiche (parte) | Cerro Bachiche · `p3-east-615` | Por ubicar | — |
| [#1393](https://github.com/Rolilink/open-pty/issues/1393) | El Triángulo o El Piñal (parte) | El Triángulo o El Piñal · `p3-east-618` | Por ubicar | — |
| [#1394](https://github.com/Rolilink/open-pty/issues/1394) | El Ñajú Adentro | El Ñajú Adentro · `p3-east-619` | Por ubicar | — |
| [#1395](https://github.com/Rolilink/open-pty/issues/1395) | El Ñajú o Sabanas de Chilibre | El Ñajú o Sabanas de Chilibre · `p3-east-620` | Por ubicar | — |
| [#1396](https://github.com/Rolilink/open-pty/issues/1396) | La Cabima Arriba o El Cedro | La Cabima Arriba o El Cedro · `p3-east-621` | [gn10180039](https://www.geonames.org/10180039/) · variante | — |
| [#1397](https://github.com/Rolilink/open-pty/issues/1397) | Manteca | Manteca · `p3-east-623` | Por ubicar | — |
| [#1398](https://github.com/Rolilink/open-pty/issues/1398) | Quebrada El Gallo | Quebrada El Gallo · `p3-east-624` | Por ubicar | — |
| [#1399](https://github.com/Rolilink/open-pty/issues/1399) | Quebrada Ñajú | Quebrada Ñajú · `p3-east-625` | [gn3702291](https://www.geonames.org/3702291/) | [w835071393](https://www.openstreetmap.org/way/835071393) · 118 m |
| [#1400](https://github.com/Rolilink/open-pty/issues/1400) | Sabanas de Chilibre | Sabanas de Chilibre · `p3-east-626` | [gn3701705](https://www.geonames.org/3701705/) | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 107 | `height` 0 · `levels` 5 · `facade` 0 · `roof` 0 · `roof_detail` 0 · `partial_view` 1 |
| Volúmenes parciales | `part` | 0 | Sin registros |
| Vías | `road` | 797 | `width` 0 · `paving` 113 · `lanes` 55 · `pedestrian` 0 · `pedestrian_width` 0 · `bicycle` 0 · `lighting` 0 · `directions` 39 · `width_paving_lanes` 0 · `none` 680 · `held_view` 6 · `partial_view` 8 |
| Ramales | `ramp` | 4 | `width` 0 · `paving` 0 · `lanes` 0 · `directions` 4 · `vertical` 0 |
| Recorridos a pie | `walk` | 34 | `width` 0 · `paving` 0 · `accessible` 0 · `lighting` 0 |
| Escaleras | `stairs` | 9 | `width` 0 · `accessible` 0 · `paving` 0 · `protection` 0 · `vertical` 0 |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 38 | `vertical` 35 · `width` 0 · `lighting` 0 · `protection` 0 · `partial_view` 1 |
| Túneles | `tunnel` | 13 | `vertical` 13 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 6 | `crossing` 6 · `signal` 0 · `accessible` 0 · `lighting` 0 |
| Señales luminosas | `signal` | 0 | Sin registros |
| Transporte público | `transit` | 68 | `transport` 66 · `accessible` 3 · `lighting` 0 · `partial_view` 1 |
| Parques y deporte | `park-sport` | 25 | `park` 25 · `accessible` 1 · `lighting` 0 · `held_view` 1 |
| Vegetación | `vegetation` | 9 | `green` 9 · `trees` 0 |
| Red hídrica | `water` | 46 | `drain` 42 · `width` 0 · `vertical` 13 |
| Industria | `industry` | 12 | `roof` 0 · `height` 0 · `levels` 0 · `construction` 0 · `held_view` 1 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 81 unidades con posibles cubiertas, 7 que requieren un recorrido de borde, 2 para revisar el uso de suelo y 0 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
