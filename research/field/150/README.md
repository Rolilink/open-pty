[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#135](https://github.com/Rolilink/open-pty/issues/135) → [#150](https://github.com/Rolilink/open-pty/issues/150)

# Ancón

Panamá · [r11382233](https://www.openstreetmap.org/relation/11382233) v20 · 50 barrios urbanos y 17 lugares adicionales · 26 de 67 con pista de ubicación

[18,597 puntos](objects.csv) · [252 manzanas](blocks.csv) · [7,123 trazas](streets.csv) · [50 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#150`. En el archivo descomprimido entra en `areas/135/150/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Ancón](../maps/districts/150.webp)

Según el INEC hay 11,234 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 6,721 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Connect Cerro Ancón, Balboa, Albrook, Amador and the Causeway to Corozal, Clayton, Miraflores, Pedro Miguel, Summit and Gamboa. Keep water levels, port access and raised decks separate.

### Secuencia

In epic #135, trace both bridge approaches across the Ancón seam first, keeping engineered decks, water and pinned terrain at distinct levels. Use the January 2024 frames to check visible bridge and mall details, then audit bus and metro access independently. Keep port work to mapped topology and hold details that need a matched elevation or newer evidence.

### Revisión independiente

Frames 24–29 sample short deck sections. The 25.1–64.6 m display range near Centenario describes local relief only. Both bank transitions and clearances above water and lower roads remain unverified.

### A pie de calle

Keep carriageway, verge and mapped footpaths distinct. The three residential ways have asphalt tags, yet the photos show a junction with painted curb returns, a shaded lawn edge on the Parke approach and an older walled frontage near Calle 2da. Only the Bonilla approach has a close view of a curb return. Check present curb and footpath continuity at each station before extending any treatment.

### Límites y casos especiales

CANAL01 had no port frame. EDGE01 adds an eastern street junction. Both plans crop the port outline. Gate identity and the waterfront remain on hold.

### Primeras tareas verificables

- [ ] Check Río Curundú beneath Avenida Omar Torrijos Herrera at cell (-31, 6). The river is tagged tunnel=yes and layer=-1. Accept when flow topology stays continuous, the ramp and road have no false connection to the river, and portal positions and elevations remain on hold where unverified. [w1013537808](https://www.openstreetmap.org/way/1013537808) · [w618627354](https://www.openstreetmap.org/way/618627354) · [w61956425](https://www.openstreetmap.org/way/61956425)
- [ ] Audit the Corozal-area crossing nodes against their host ways and pedestrian approaches. Accept a routed crossing only where both sides have mapped pedestrian connections. Record gaps and hold curb ramps, markings and controls without direct evidence. [n10204241399](https://www.openstreetmap.org/node/10204241399) · [n10204241400](https://www.openstreetmap.org/node/10204241400) · [n10204241409](https://www.openstreetmap.org/node/10204241409) · [n10204241410](https://www.openstreetmap.org/node/10204241410)
- [ ] Use the Clayton Village match to locate one residential street in the pinned extract. Accept a terrain fit when the segment joins its mapped neighbors at both ends and its pavement profile has no jumps at tile edges. Record any unverified sidewalk or grade break. [w655078224](https://www.openstreetmap.org/way/655078224)
- [ ] Trace a mall-to-bus-terminal path and a separate bus-terminal-to-metro path through a confirmed entrance. List shared nodes, levels, crossings and accessibility gaps for each leg. Accept a continuous route only when each link is mapped and access is supported. Station wheelchair tags apply to the stations. [r19407286](https://www.openstreetmap.org/relation/19407286) · [n5208805276](https://www.openstreetmap.org/node/5208805276) · [n4894715823](https://www.openstreetmap.org/node/4894715823) · [w72503652](https://www.openstreetmap.org/way/72503652)

### Continuidad entre equipos

- **Interchange spanning teams** · 18 · `CR1124433640` · [#142](https://github.com/Rolilink/open-pty/issues/142), [#150](https://github.com/Rolilink/open-pty/issues/150). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Change of work area along the same way** · 135 · `Sw1054120599-2` · [#142](https://github.com/Rolilink/open-pty/issues/142), [#150](https://github.com/Rolilink/open-pty/issues/150). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 207 · `Tr11524739` · [#150](https://github.com/Rolilink/open-pty/issues/150), [#174](https://github.com/Rolilink/open-pty/issues/174). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 156 · `J10873535902` · [#149](https://github.com/Rolilink/open-pty/issues/149), [#150](https://github.com/Rolilink/open-pty/issues/150). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 115 · `LX00296` · [#150](https://github.com/Rolilink/open-pty/issues/150), [#152](https://github.com/Rolilink/open-pty/issues/152). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J10873535902
~~~

## Parques y vegetación

Hay 76 entradas municipales de 2022 para este corregimiento. La comparación se hizo por nombre. Revisa la fecha, accesos y límites en fuentes actuales. Las jornadas de plantación orientan la selección de especies. Confirma el estado actual de cada ejemplar por separado.

[Inventario de parques y jornadas de plantación](GREEN.md) · [Dirección de Gestión Ambiental](https://www.datosabiertos.gob.pa/dataset/alcaldia-de-panama-mupa-direccion-de-gestion-ambiental) · CC0

~~~sh
python3 field.py park 150 --all
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#1235](https://github.com/Rolilink/open-pty/issues/1235) | Albrook | Ancón · `b2-2677` | [n7785928699](https://www.openstreetmap.org/node/7785928699) | [w619188398](https://www.openstreetmap.org/way/619188398) · 57 m |
| [#1236](https://github.com/Rolilink/open-pty/issues/1236) | Albrook Gardens | Ancón · `b2-2678` | Por ubicar | — |
| [#1237](https://github.com/Rolilink/open-pty/issues/1237) | Alto de Diablo O Alto Jesús | Ancón · `b2-2679` | Por ubicar | — |
| [#1238](https://github.com/Rolilink/open-pty/issues/1238) | Amador | Ancón · `b2-2680` | Por ubicar | — |
| [#1239](https://github.com/Rolilink/open-pty/issues/1239) | Ancón | Ancón · `b2-2681` | [n3120543852](https://www.openstreetmap.org/node/3120543852) | [w380801977](https://www.openstreetmap.org/way/380801977) · 62 m |
| [#1240](https://github.com/Rolilink/open-pty/issues/1240) | Balboa | Ancón · `b2-2684` | [n2606132097](https://www.openstreetmap.org/node/2606132097) | — |
| [#1241](https://github.com/Rolilink/open-pty/issues/1241) | Caminos de Cruces | Ancón · `b2-2685` | Por ubicar | — |
| [#1242](https://github.com/Rolilink/open-pty/issues/1242) | Corozal | Ancón · `b2-2686` | [gn3711917](https://www.geonames.org/3711917/) | [w620351906](https://www.openstreetmap.org/way/620351906) · 1 m |
| [#1243](https://github.com/Rolilink/open-pty/issues/1243) | Curundu Heights o Altos de Curundú | Ancón · `b2-2687` | Por ubicar | — |
| [#1244](https://github.com/Rolilink/open-pty/issues/1244) | Curundú o Llanos de Curundú | Ancón · `b2-2688` | [r11719060](https://www.openstreetmap.org/relation/11719060) · variante | — |
| [#1245](https://github.com/Rolilink/open-pty/issues/1245) | El Chorrillo (parte) | Ancón · `b2-2689` | Por ubicar | — |
| [#1246](https://github.com/Rolilink/open-pty/issues/1246) | Green Valley | Ancón · `b2-2690` | [w1588433617](https://www.openstreetmap.org/way/1588433617) | [w180300645](https://www.openstreetmap.org/way/180300645) · 13 m |
| [#1247](https://github.com/Rolilink/open-pty/issues/1247) | La Boca | Ancón · `b2-2691` | [n7785928698](https://www.openstreetmap.org/node/7785928698) | — |
| [#1248](https://github.com/Rolilink/open-pty/issues/1248) | Los Ríos | Ancón · `b2-2692` | [n961118039](https://www.openstreetmap.org/node/961118039) | [w860392896](https://www.openstreetmap.org/way/860392896) · 150 m |
| [#1249](https://github.com/Rolilink/open-pty/issues/1249) | Nuevo Amanecer (parte) | Ancón · `b2-2693` | Por ubicar | — |
| [#1250](https://github.com/Rolilink/open-pty/issues/1250) | Ville Di Firenze | Ancón · `b2-2694` | Por ubicar | — |
| [#1251](https://github.com/Rolilink/open-pty/issues/1251) | Pedro Miguel | Pedro Miguel · `b2-2698` | [n5886417249](https://www.openstreetmap.org/node/5886417249) | [w62161611](https://www.openstreetmap.org/way/62161611) · 23 m |
| [#1252](https://github.com/Rolilink/open-pty/issues/1252) | Paraíso | Paraíso · `b2-2702` | [n5866636842](https://www.openstreetmap.org/node/5866636842) | [w62161515](https://www.openstreetmap.org/way/62161515) · 54 m |
| [#1253](https://github.com/Rolilink/open-pty/issues/1253) | Clayton | Clayton · `b2-2706` | [n2348060868](https://www.openstreetmap.org/node/2348060868) | [w631889555](https://www.openstreetmap.org/way/631889555) · 96 m |
| [#1254](https://github.com/Rolilink/open-pty/issues/1254) | Clayton Park | Clayton · `b2-2707` | Por ubicar | — |
| [#1255](https://github.com/Rolilink/open-pty/issues/1255) | Clayton Village | Clayton · `b2-2708` | [w655078224](https://www.openstreetmap.org/way/655078224) | — |
| [#1256](https://github.com/Rolilink/open-pty/issues/1256) | Cárdenas | Clayton · `b2-2709` | Por ubicar | — |
| [#1257](https://github.com/Rolilink/open-pty/issues/1257) | Embassy Gardens | Clayton · `b2-2710` | [w1308452347](https://www.openstreetmap.org/way/1308452347) | [w619201352](https://www.openstreetmap.org/way/619201352) · 84 m |
| [#1258](https://github.com/Rolilink/open-pty/issues/1258) | Embassy Village | Clayton · `b2-2711` | [w387221828](https://www.openstreetmap.org/way/387221828) | — |
| [#1259](https://github.com/Rolilink/open-pty/issues/1259) | Green Fields | Clayton · `b2-2712` | [w655077647](https://www.openstreetmap.org/way/655077647) | — |
| [#1260](https://github.com/Rolilink/open-pty/issues/1260) | Residencial Embassy Club | Clayton · `b2-2713` | [w1588433616](https://www.openstreetmap.org/way/1588433616) | — |
| [#1261](https://github.com/Rolilink/open-pty/issues/1261) | Urbanización Clayton Forest | Clayton · `b2-2714` | Por ubicar | — |
| [#1262](https://github.com/Rolilink/open-pty/issues/1262) | Urbanización Los Senderos de Camino de Cruces | Clayton · `b2-2715` | Por ubicar | — |
| [#1263](https://github.com/Rolilink/open-pty/issues/1263) | Altamira Gardens | Urbanización Condado del Rey · `b2-2719` | [w521419710](https://www.openstreetmap.org/way/521419710) · variante | — |
| [#1264](https://github.com/Rolilink/open-pty/issues/1264) | Altos del Parque | Urbanización Condado del Rey · `b2-2720` | [w1273186138](https://www.openstreetmap.org/way/1273186138) · variante | — |
| [#1265](https://github.com/Rolilink/open-pty/issues/1265) | Colina Real | Urbanización Condado del Rey · `b2-2721` | [w388918715](https://www.openstreetmap.org/way/388918715) | [w152587030](https://www.openstreetmap.org/way/152587030) · 40 m |
| [#1266](https://github.com/Rolilink/open-pty/issues/1266) | Condado Country Club | Urbanización Condado del Rey · `b2-2722` | [w1273206145](https://www.openstreetmap.org/way/1273206145) | [w1264867960](https://www.openstreetmap.org/way/1264867960) · 147 m |
| [#1267](https://github.com/Rolilink/open-pty/issues/1267) | Condado del Rey (parte) | Urbanización Condado del Rey · `b2-2723` | [w620961513](https://www.openstreetmap.org/way/620961513) | [w1264867962](https://www.openstreetmap.org/way/1264867962) · 152 m |
| [#1268](https://github.com/Rolilink/open-pty/issues/1268) | Condado Gardens | Urbanización Condado del Rey · `b2-2724` | Por ubicar | — |
| [#1269](https://github.com/Rolilink/open-pty/issues/1269) | Crystal Spring | Urbanización Condado del Rey · `b2-2725` | Por ubicar | — |
| [#1270](https://github.com/Rolilink/open-pty/issues/1270) | Dorado Lakes | Urbanización Condado del Rey · `b2-2726` | [w734799651](https://www.openstreetmap.org/way/734799651) | [w1261915361](https://www.openstreetmap.org/way/1261915361) · 122 m |
| [#1271](https://github.com/Rolilink/open-pty/issues/1271) | Dorado Spring | Urbanización Condado del Rey · `b2-2727` | Por ubicar | — |
| [#1272](https://github.com/Rolilink/open-pty/issues/1272) | Golden Spring | Urbanización Condado del Rey · `b2-2728` | Por ubicar | — |
| [#1273](https://github.com/Rolilink/open-pty/issues/1273) | Green Park | Urbanización Condado del Rey · `b2-2731` | Por ubicar | — |
| [#1274](https://github.com/Rolilink/open-pty/issues/1274) | Mc Gregor Hill | Urbanización Condado del Rey · `b2-2732` | Por ubicar | — |
| [#1275](https://github.com/Rolilink/open-pty/issues/1275) | Parque de Toscana | Urbanización Condado del Rey · `b2-2733` | [w1282225396](https://www.openstreetmap.org/way/1282225396) | [w620712332](https://www.openstreetmap.org/way/620712332) · 92 m |
| [#1276](https://github.com/Rolilink/open-pty/issues/1276) | Rainforest Villas | Urbanización Condado del Rey · `b2-2734` | [gn12245971](https://www.geonames.org/12245971/) | — |
| [#1277](https://github.com/Rolilink/open-pty/issues/1277) | Residencial Dorado Village | Urbanización Condado del Rey · `b2-2735` | Por ubicar | — |
| [#1278](https://github.com/Rolilink/open-pty/issues/1278) | Residencial El Country Park | Urbanización Condado del Rey · `b2-2736` | Por ubicar | — |
| [#1279](https://github.com/Rolilink/open-pty/issues/1279) | Residencial Royal Country | Urbanización Condado del Rey · `b2-2737` | [w864741134](https://www.openstreetmap.org/way/864741134) | [w1264867961](https://www.openstreetmap.org/way/1264867961) · 133 m |
| [#1280](https://github.com/Rolilink/open-pty/issues/1280) | San José (parte) | Urbanización Condado del Rey · `b2-2738` | Por ubicar | — |
| [#1281](https://github.com/Rolilink/open-pty/issues/1281) | Terrazas del Rey | Urbanización Condado del Rey · `b2-2739` | Por ubicar | — |
| [#1282](https://github.com/Rolilink/open-pty/issues/1282) | Torres de Milán | Urbanización Condado del Rey · `b2-2740` | [w1278673453](https://www.openstreetmap.org/way/1278673453) · variante | — |
| [#1283](https://github.com/Rolilink/open-pty/issues/1283) | Torres de Toscana | Urbanización Condado del Rey · `b2-2741` | [w1280185060](https://www.openstreetmap.org/way/1280185060) · variante | — |
| [#1284](https://github.com/Rolilink/open-pty/issues/1284) | Urbanización Paseo Dorado | Urbanización Condado del Rey · `b2-2742` | Por ubicar | — |
| [#1543](https://github.com/Rolilink/open-pty/issues/1543) | Altos de Villa Cárdenas | Altos de Villa Cárdenas · `p3-east-589` | Por ubicar | — |
| [#1544](https://github.com/Rolilink/open-pty/issues/1544) | Barriada Gunguiler Nega | Barriada Gunguiler Nega · `p3-east-591` | Por ubicar | — |
| [#1545](https://github.com/Rolilink/open-pty/issues/1545) | Barriada Kunanega | Barriada Kunanega · `p3-east-592` | Por ubicar | — |
| [#1546](https://github.com/Rolilink/open-pty/issues/1546) | Barriada La Paz | Barriada La Paz · `p3-east-593` | [gn12245966](https://www.geonames.org/12245966/) | — |
| [#1547](https://github.com/Rolilink/open-pty/issues/1547) | Calle 50 | Calle 50 · `p3-east-594` | Por ubicar | — |
| [#1548](https://github.com/Rolilink/open-pty/issues/1548) | Colinas del Progreso | Colinas del Progreso · `p3-east-596` | Por ubicar | — |
| [#1549](https://github.com/Rolilink/open-pty/issues/1549) | El Valle de San Francisco | El Valle de San Francisco · `p3-east-597` | [gn12245967](https://www.geonames.org/12245967/) | — |
| [#1550](https://github.com/Rolilink/open-pty/issues/1550) | Gamboa (parte) | Gamboa · `p3-east-598` | Por ubicar | — |
| [#1551](https://github.com/Rolilink/open-pty/issues/1551) | La Bendición | La Bendición · `p3-east-599` | Por ubicar | — |
| [#1552](https://github.com/Rolilink/open-pty/issues/1552) | La Cotorra | La Cotorra · `p3-east-600` | Por ubicar | — |
| [#1553](https://github.com/Rolilink/open-pty/issues/1553) | La Invasión | La Invasión · `p3-east-601` | Por ubicar | — |
| [#1554](https://github.com/Rolilink/open-pty/issues/1554) | La Isla | La Isla · `p3-east-602` | Por ubicar | — |
| [#1555](https://github.com/Rolilink/open-pty/issues/1555) | Mata Redonda | Mata Redonda · `p3-east-603` | [gn12245972](https://www.geonames.org/12245972/) | [w1177967928](https://www.openstreetmap.org/way/1177967928) · 194 m |
| [#1556](https://github.com/Rolilink/open-pty/issues/1556) | Mocambo Abajo | Mocambo Abajo · `p3-east-604` | [gn3704238](https://www.geonames.org/3704238/) | — |
| [#1557](https://github.com/Rolilink/open-pty/issues/1557) | Mocambo Arriba (parte) | Mocambo Arriba · `p3-east-605` | Por ubicar | — |
| [#1558](https://github.com/Rolilink/open-pty/issues/1558) | Urbanización Génesis | Urbanización Génesis · `p3-east-609` | Por ubicar | — |
| [#1559](https://github.com/Rolilink/open-pty/issues/1559) | Villa Nueva Esperanza | Villa Nueva Esperanza · `p3-east-610` | Por ubicar | — |

### Llanos de Curundú

La fila `b2-2688` del INEC contiene dos variantes del nombre. El contorno [r11719060](https://www.openstreetmap.org/relation/11719060/history/1) contiene 138 geometrías lineales o cerradas con la etiqueta de localidad Llanos de Curundú en el extracto de diciembre. Los dos indicios provienen de OSM. Comprueba la correspondencia del barrio en otra fuente antes de asignarle un perímetro. La cifra no representa viviendas.

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 6,721 | `height` 289 · `levels` 2,805 · `facade` 3 · `roof` 565 · `roof_detail` 82 · `prior_refs` 22 |
| Volúmenes parciales | `part` | 165 | `height` 2 · `levels` 139 · `facade` 0 · `roof` 33 |
| Vías | `road` | 4,454 | `width` 2 · `paving` 1,255 · `lanes` 544 · `pedestrian` 44 · `pedestrian_width` 0 · `bicycle` 70 · `lighting` 60 · `directions` 1,510 · `width_paving_lanes` 2 · `none` 3,148 · `held_view` 4 · `partial_view` 16 |
| Ramales | `ramp` | 243 | `width` 0 · `paving` 175 · `lanes` 45 · `directions` 227 · `vertical` 11 |
| Recorridos a pie | `walk` | 886 | `width` 31 · `paving` 129 · `accessible` 18 · `lighting` 5 |
| Escaleras | `stairs` | 50 | `width` 2 · `accessible` 5 · `paving` 17 · `protection` 21 · `vertical` 17 |
| Bicicletas | `cycle` | 29 | `width` 0 · `paving` 14 · `directions` 5 · `lighting` 3 |
| Puentes | `bridge` | 150 | `vertical` 150 · `width` 4 · `lighting` 1 · `protection` 2 · `partial_view` 2 |
| Túneles | `tunnel` | 154 | `vertical` 154 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 486 | `crossing` 407 · `signal` 14 · `accessible` 14 · `lighting` 0 |
| Señales luminosas | `signal` | 22 | `signal` 22 · `accessible` 0 · `lighting` 0 |
| Transporte público | `transit` | 211 | `transport` 196 · `accessible` 3 · `lighting` 13 |
| Parques y deporte | `park-sport` | 412 | `park` 407 · `accessible` 0 · `lighting` 4 |
| Vegetación | `vegetation` | 983 | `green` 722 · `trees` 201 |
| Red hídrica | `water` | 726 | `drain` 634 · `width` 0 · `vertical` 121 · `prior_refs` 1 |
| Industria | `industry` | 311 | `roof` 0 · `height` 6 · `levels` 26 · `construction` 4 · `held_view` 1 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 93 unidades con posibles cubiertas, 49 que requieren un recorrido de borde, 48 para revisar el uso de suelo y 62 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
