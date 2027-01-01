[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#136](https://github.com/Rolilink/open-pty/issues/136) → [#157](https://github.com/Rolilink/open-pty/issues/157)

# Tocumen

Panamá · [r11377914](https://www.openstreetmap.org/relation/11377914) v3 · 45 barrios urbanos y 5 lugares adicionales · 23 de 50 con pista de ubicación

[13,413 puntos](objects.csv) · [339 manzanas](blocks.csv) · [3,580 trazas](streets.csv) · [37 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#157`. En el archivo descomprimido entra en `areas/136/157/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Tocumen](../maps/districts/157.webp)

Según el INEC hay 27,215 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 8,372 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Separate both airport terminals, public arrivals, service areas and the Metro spur. Check the river and both sides of the highway.

### Secuencia

Start with the airport spur underpass and La Siesta's mapped pedestrian approaches, where the panel shows distinct structures and circulation constraints. Check crossings and culverts before joining paths or adjusting grades. Keep Cargo City, Crowne Plaza, La Siesta and the airport spur as separate work items. Require current, site-matched views for terminal and high-rise detail and retain the pinned surface data.

### Revisión independiente

Frames 34–35 show a road passing under the airport spur, but two rail alignments complicate pier assignment. At La Siesta and Crowne Plaza, nearby views cover different subjects and dates. Verify routes at shared nodes and keep deck heights independent of display grades.

### A pie de calle

Tocumen's samples show different edges at a residential side junction, a divided avenue under construction and a grass-edged roundabout approach. Keep the mapped road, footway and drainage networks separate. Recheck today's bridge landings, stop shade and junction edges at each site before specifying continuous walking routes.

### Primeras tareas verificables

- [ ] Audit both crossing nodes in cell 118,-100 for shared nodes with the street and footways to each curb. Accept each connection only where the mapped graph reaches both sides. Log gaps and hold claims about ramps, signals or a continuous accessible route until verified. [n10853399377](https://www.openstreetmap.org/node/10853399377) · [n10853399383](https://www.openstreetmap.org/node/10853399383)
- [ ] Audit the Río Cabuya culvert under the Calle Jacana plan overlap. In a section, check that the layer -1 culvert stays beneath the road surface and joins the mapped river at both ends. Keep road grade and water level separate. Hold invert and clearance where the surface model cannot resolve them. [w1179641459](https://www.openstreetmap.org/way/1179641459) · [w180008632](https://www.openstreetmap.org/way/180008632)
- [ ] Audit the Aeropuerto passenger approach. Check that the stop position lies on the rail graph and keep the station node distinct. Trace only mapped public links toward each terminal and record endpoints and levels. Hold any missing link, vertical transfer or terminal detail until site-specific evidence resolves it. [n10768684020](https://www.openstreetmap.org/node/10768684020) · [n10768684022](https://www.openstreetmap.org/node/10768684022) · [w1157924956](https://www.openstreetmap.org/way/1157924956) · [w553554329](https://www.openstreetmap.org/way/553554329) · [r17981614](https://www.openstreetmap.org/relation/17981614)

### Continuidad entre equipos

- **Interchange spanning teams** · 4 · `CR1242398127` · [#157](https://github.com/Rolilink/open-pty/issues/157), [#158](https://github.com/Rolilink/open-pty/issues/158). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Adjacent structures** · 1 · `Fw1325291561-w1325291565` · [#156](https://github.com/Rolilink/open-pty/issues/156), [#157](https://github.com/Rolilink/open-pty/issues/157). Confirm linked parts, base volumes and actual party walls. A narrow gap does not imply a walkway. Preserve the original geometry until the relationship is verified.
- **Change of work area along the same way** · 64 · `Sw1053967040-5` · [#156](https://github.com/Rolilink/open-pty/issues/156), [#157](https://github.com/Rolilink/open-pty/issues/157). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 100 · `Tr14500209` · [#157](https://github.com/Rolilink/open-pty/issues/157), [#158](https://github.com/Rolilink/open-pty/issues/158). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 70 · `J1026979111` · [#157](https://github.com/Rolilink/open-pty/issues/157), [#158](https://github.com/Rolilink/open-pty/issues/158). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 98 · `LX00219` · [#156](https://github.com/Rolilink/open-pty/issues/156), [#157](https://github.com/Rolilink/open-pty/issues/157). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J1026979111
~~~

## Parques y vegetación

Hay 42 entradas municipales de 2022 para este corregimiento. La comparación se hizo por nombre. Revisa la fecha, accesos y límites en fuentes actuales. Las jornadas de plantación orientan la selección de especies. Confirma el estado actual de cada ejemplar por separado.

[Inventario de parques y jornadas de plantación](GREEN.md) · [Dirección de Gestión Ambiental](https://www.datosabiertos.gob.pa/dataset/alcaldia-de-panama-mupa-direccion-de-gestion-ambiental) · CC0

~~~sh
python3 field.py park 157 --all
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#1066](https://github.com/Rolilink/open-pty/issues/1066) | Barriada El Triunfador | Nuevo Belén · `b2-2959` | Por ubicar | — |
| [#1067](https://github.com/Rolilink/open-pty/issues/1067) | Barriada Jorge Illueca | Nuevo Belén · `b2-2960` | [n7781937254](https://www.openstreetmap.org/node/7781937254) | [w180030814](https://www.openstreetmap.org/way/180030814) · 78 m |
| [#1068](https://github.com/Rolilink/open-pty/issues/1068) | Barriada Puerta del Este | Nuevo Belén · `b2-2961` | [w1450138525](https://www.openstreetmap.org/way/1450138525) | — |
| [#1069](https://github.com/Rolilink/open-pty/issues/1069) | Barriada Punta del Este | Nuevo Belén · `b2-2962` | [w390332664](https://www.openstreetmap.org/way/390332664) | [w390852886](https://www.openstreetmap.org/way/390852886) · 35 m |
| [#1070](https://github.com/Rolilink/open-pty/issues/1070) | Barriada Santa Eduviges | Nuevo Belén · `b2-2965` | [w1578006243](https://www.openstreetmap.org/way/1578006243) | [w180030673](https://www.openstreetmap.org/way/180030673) · 42 m |
| [#1071](https://github.com/Rolilink/open-pty/issues/1071) | Barriada Santa Teresita | Nuevo Belén · `b2-2966` | Por ubicar | — |
| [#1072](https://github.com/Rolilink/open-pty/issues/1072) | Belén | Nuevo Belén · `b2-2967` | [n7781937253](https://www.openstreetmap.org/node/7781937253) | — |
| [#1073](https://github.com/Rolilink/open-pty/issues/1073) | Ciudad Belén | Nuevo Belén · `b2-2968` | [gn12280314](https://www.geonames.org/12280314/) | — |
| [#1074](https://github.com/Rolilink/open-pty/issues/1074) | Nuevo Belén | Nuevo Belén · `b2-2969` | [n7781937250](https://www.openstreetmap.org/node/7781937250) | — |
| [#1075](https://github.com/Rolilink/open-pty/issues/1075) | Urbanización Torre Molinos | Nuevo Belén · `b2-2970` | [n7781937252](https://www.openstreetmap.org/node/7781937252) | — |
| [#1076](https://github.com/Rolilink/open-pty/issues/1076) | Villa Belén | Nuevo Belén · `b2-2971` | Por ubicar | — |
| [#1077](https://github.com/Rolilink/open-pty/issues/1077) | Villas de Santa Bárbara | Nuevo Belén · `b2-2972` | Por ubicar | — |
| [#1078](https://github.com/Rolilink/open-pty/issues/1078) | 16 de Diciembre | Tocumen · `b2-2976` | [gn12280137](https://www.geonames.org/12280137/) | [w391283109](https://www.openstreetmap.org/way/391283109) · 49 m |
| [#1079](https://github.com/Rolilink/open-pty/issues/1079) | Altos de Villa Marta | Tocumen · `b2-2977` | Por ubicar | — |
| [#1080](https://github.com/Rolilink/open-pty/issues/1080) | Altos del Este | Tocumen · `b2-2978` | Por ubicar | — |
| [#1081](https://github.com/Rolilink/open-pty/issues/1081) | Altos del Lago o Ceremi | Tocumen · `b2-2979` | Por ubicar | — |
| [#1082](https://github.com/Rolilink/open-pty/issues/1082) | Altos del Tocumen III | Tocumen · `b2-2980` | Por ubicar | — |
| [#1083](https://github.com/Rolilink/open-pty/issues/1083) | Barriada Altos de Tocumen | Tocumen · `b2-2981` | [n4941273556](https://www.openstreetmap.org/node/4941273556) | — |
| [#1084](https://github.com/Rolilink/open-pty/issues/1084) | Barriada Brisas del Lago | Tocumen · `b2-2982` | Por ubicar | — |
| [#1085](https://github.com/Rolilink/open-pty/issues/1085) | Barriada Buena Vista | Tocumen · `b2-2983` | Por ubicar | — |
| [#1086](https://github.com/Rolilink/open-pty/issues/1086) | Barriada Emanuel | Tocumen · `b2-2984` | Por ubicar | — |
| [#1087](https://github.com/Rolilink/open-pty/issues/1087) | Brisas del Río | Tocumen · `b2-2985` | Por ubicar | — |
| [#1088](https://github.com/Rolilink/open-pty/issues/1088) | Cabuya | Tocumen · `b2-2986` | [gn3713570](https://www.geonames.org/3713570/) | — |
| [#1089](https://github.com/Rolilink/open-pty/issues/1089) | Dos Ríos | Tocumen · `b2-2987` | [gn12280139](https://www.geonames.org/12280139/) | — |
| [#1090](https://github.com/Rolilink/open-pty/issues/1090) | El Progreso | Tocumen · `b2-2988` | Por ubicar | — |
| [#1091](https://github.com/Rolilink/open-pty/issues/1091) | Hacienda Santa Fe | Tocumen · `b2-2989` | [w1355005366](https://www.openstreetmap.org/way/1355005366) | — |
| [#1092](https://github.com/Rolilink/open-pty/issues/1092) | La Alborada | Tocumen · `b2-2990` | Por ubicar | — |
| [#1093](https://github.com/Rolilink/open-pty/issues/1093) | La Candelaria | Tocumen · `b2-2991` | Por ubicar | — |
| [#1094](https://github.com/Rolilink/open-pty/issues/1094) | La Siesta | Tocumen · `b2-2992` | [w1355005370](https://www.openstreetmap.org/way/1355005370) | [w387429277](https://www.openstreetmap.org/way/387429277) · 63 m |
| [#1095](https://github.com/Rolilink/open-pty/issues/1095) | Los Pilones | Tocumen · `b2-2993` | [gn12280109](https://www.geonames.org/12280109/) | [w620657653](https://www.openstreetmap.org/way/620657653) · 51 m |
| [#1096](https://github.com/Rolilink/open-pty/issues/1096) | Nueva Barriada | Tocumen · `b2-2994` | [gn12280136](https://www.geonames.org/12280136/) | — |
| [#1097](https://github.com/Rolilink/open-pty/issues/1097) | Nueva Esperanza | Tocumen · `b2-2995` | Por ubicar | — |
| [#1098](https://github.com/Rolilink/open-pty/issues/1098) | Pantanal | Tocumen · `b2-2996` | Por ubicar | — |
| [#1099](https://github.com/Rolilink/open-pty/issues/1099) | Parque de Santa Lucía | Tocumen · `b2-2997` | Por ubicar | — |
| [#1100](https://github.com/Rolilink/open-pty/issues/1100) | Reserva Santa Fe | Tocumen · `b2-2998` | Por ubicar | — |
| [#1101](https://github.com/Rolilink/open-pty/issues/1101) | Residencial El Lago | Tocumen · `b2-2999` | Por ubicar | — |
| [#1102](https://github.com/Rolilink/open-pty/issues/1102) | San Antonio | Tocumen · `b2-3000` | [n10853399397](https://www.openstreetmap.org/node/10853399397) | [w560080723](https://www.openstreetmap.org/way/560080723) · 14 m |
| [#1103](https://github.com/Rolilink/open-pty/issues/1103) | Santa Elena | Tocumen · `b2-3001` | [w557154230](https://www.openstreetmap.org/way/557154230) | [w560087311](https://www.openstreetmap.org/way/560087311) · 69 m |
| [#1104](https://github.com/Rolilink/open-pty/issues/1104) | Tocumen | Tocumen · `b2-3002` | [n5427146844](https://www.openstreetmap.org/node/5427146844) | [w180018338](https://www.openstreetmap.org/way/180018338) · 58 m |
| [#1105](https://github.com/Rolilink/open-pty/issues/1105) | Tocumen Sector Sur | Tocumen · `b2-3003` | Por ubicar | — |
| [#1106](https://github.com/Rolilink/open-pty/issues/1106) | Urbanización La Siesta | Tocumen · `b2-3004` | Por ubicar | — |
| [#1107](https://github.com/Rolilink/open-pty/issues/1107) | Urbanización Villa Marta | Tocumen · `b2-3005` | [n7781937256](https://www.openstreetmap.org/node/7781937256) | [w620656818](https://www.openstreetmap.org/way/620656818) · 115 m |
| [#1108](https://github.com/Rolilink/open-pty/issues/1108) | Victoriano Lorenzo | Tocumen · `b2-3006` | [gn12280133](https://www.geonames.org/12280133/) | [w557682176](https://www.openstreetmap.org/way/557682176) · 5 m |
| [#1109](https://github.com/Rolilink/open-pty/issues/1109) | Villa de La Siesta | Tocumen · `b2-3007` | [w390295480](https://www.openstreetmap.org/way/390295480) | — |
| [#1110](https://github.com/Rolilink/open-pty/issues/1110) | Villa Lochín | Tocumen · `b2-3008` | Por ubicar | — |
| [#1460](https://github.com/Rolilink/open-pty/issues/1460) | Caraño | Caraño · `p3-east-717` | [gn12280174](https://www.geonames.org/12280174/) | — |
| [#1461](https://github.com/Rolilink/open-pty/issues/1461) | Finca Domingo Díaz | Finca Domingo Díaz · `p3-east-718` | Por ubicar | — |
| [#1462](https://github.com/Rolilink/open-pty/issues/1462) | Finca Mario Galindo | Finca Mario Galindo · `p3-east-719` | Por ubicar | — |
| [#1463](https://github.com/Rolilink/open-pty/issues/1463) | Finca Ricardo Arosemena | Finca Ricardo Arosemena · `p3-east-720` | Por ubicar | — |
| [#1464](https://github.com/Rolilink/open-pty/issues/1464) | Finca Río Lago | Finca Río Lago · `p3-east-721` | Por ubicar | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 8,372 | `height` 5 · `levels` 8,071 · `facade` 0 · `roof` 50 · `roof_detail` 1 · `held_view` 1 |
| Volúmenes parciales | `part` | 24 | `height` 0 · `levels` 24 · `facade` 0 · `roof` 7 |
| Vías | `road` | 2,276 | `width` 0 · `paving` 653 · `lanes` 226 · `pedestrian` 0 · `pedestrian_width` 0 · `bicycle` 0 · `lighting` 0 · `directions` 506 · `width_paving_lanes` 0 · `none` 1,609 · `partial_view` 9 · `held_view` 5 |
| Ramales | `ramp` | 54 | `width` 0 · `paving` 22 · `lanes` 18 · `directions` 48 · `vertical` 3 |
| Recorridos a pie | `walk` | 325 | `width` 0 · `paving` 0 · `accessible` 45 · `lighting` 0 |
| Escaleras | `stairs` | 31 | `width` 0 · `accessible` 0 · `paving` 0 · `protection` 0 · `vertical` 12 |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 129 | `vertical` 129 · `width` 0 · `lighting` 0 · `protection` 0 · `partial_view` 1 |
| Túneles | `tunnel` | 36 | `vertical` 36 · `width` 1 · `lighting` 0 |
| Cruces | `crossing` | 102 | `crossing` 88 · `signal` 0 · `accessible` 0 · `lighting` 0 |
| Señales luminosas | `signal` | 6 | `signal` 6 · `accessible` 0 · `lighting` 0 |
| Transporte público | `transit` | 83 | `transport` 53 · `accessible` 1 · `lighting` 0 · `partial_view` 1 |
| Parques y deporte | `park-sport` | 82 | `park` 82 · `accessible` 0 · `lighting` 0 |
| Vegetación | `vegetation` | 86 | `green` 30 · `trees` 0 |
| Red hídrica | `water` | 167 | `drain` 136 · `width` 3 · `vertical` 39 |
| Industria | `industry` | 53 | `roof` 0 · `height` 1 · `levels` 4 · `construction` 1 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 213 unidades con posibles cubiertas, 34 que requieren un recorrido de borde, 10 para revisar el uso de suelo y 82 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
