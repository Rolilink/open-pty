[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#136](https://github.com/Rolilink/open-pty/issues/136) → [#159](https://github.com/Rolilink/open-pty/issues/159)

# Pacora

Panamá · [r11375677](https://www.openstreetmap.org/relation/11375677) v7 · 46 barrios urbanos y 31 lugares adicionales · 35 de 77 con pista de ubicación

[8,068 puntos](objects.csv) · [385 manzanas](blocks.csv) · [2,574 trazas](streets.csv) · [34 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#159`. En el archivo descomprimido entra en `areas/136/159/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Pacora](../maps/districts/159.webp)

Según el INEC hay 20,414 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 4,647 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Check both approaches to the Pacora crossings. Follow foothill roads, mapped waterways and forest margins. Identify frame gaps before placing rural buildings.

### Secuencia

Start with the Río Tataré road and footway crossing, then trace the San Juan stop approaches and pedestrian overpass. Keep retail and industrial work to mapped land use and roads pending matched frontage views. Audit channel crossings and low-ground profiles before grading. The local 25 m display samples are estimates derived from a surface model and cannot resolve kerbs, ditch inverts or deck levels.

### Revisión independiente

Frames 48–50 leave the walking surface beside the pipe unresolved. At San Juan-I, frame 52 shows the overhead span, but the link from its stairs to the boarding edge remains unverified.

### A pie de calle

Vary roadside edges by reach. The old village sample has an open drain opposite short built frontage edges. The foothill pair shows planted separation and grade changes in the corridor, while the highway junction has separate pedestrian approaches. Keep ordinary frontage cues within the matched block. Check present edges, crossing connections and stop shade from ground level.

### Límites y casos especiales

EAST01 had no matched photos for either parcel. EDGE01 supports a named industrial approach and a possible retail frontage. The outlines are clipped and neither view establishes public passage.

### Primeras tareas verificables

- [ ] Audit Cruce de Pacora-I to the retail edge across the mapped trunk links. List each connected pedestrian segment and every missing link. Access passes only with continuous mapped or confirmed walkable connections across each road interface. [w548772408](https://www.openstreetmap.org/way/548772408) · [w1058708097](https://www.openstreetmap.org/way/1058708097) · [n10892870025](https://www.openstreetmap.org/node/10892870025) · [w1172360444](https://www.openstreetmap.org/way/1172360444) · [w1172360445](https://www.openstreetmap.org/way/1172360445)
- [ ] Trace both San Juan footbridge landings to the surface path network. Check that steps meet each deck end and reach the verge at grade. Inspect the nearby crossing separately and hold any gap between the stop and either route. [n10892869920](https://www.openstreetmap.org/node/10892869920) · [n10892869930](https://www.openstreetmap.org/node/10892869930) · [w1172360415](https://www.openstreetmap.org/way/1172360415) · [w1172360416](https://www.openstreetmap.org/way/1172360416) · [w1172360417](https://www.openstreetmap.org/way/1172360417) · [w1172360418](https://www.openstreetmap.org/way/1172360418)
- [ ] At cell 181,-130, profile the residential road approaches and both Río Tataré banks. Record estimated display grade, water level and any supported crossing elevation separately. Leave the crossing type and height on hold until a side view or tags resolve the plan intersection. [w1207044045](https://www.openstreetmap.org/way/1207044045) · [w246237699](https://www.openstreetmap.org/way/246237699)
- [ ] Audit the two layer-minus-one industrial-area drains for buried continuity before grading. Trace each tagged segment to its own ends. A terrain section should keep the buried reaches below surface grade and avoid open trenches. Hold inlet and outlet ties and invert grades where unresolved. [w1353050324](https://www.openstreetmap.org/way/1353050324) · [w1353050327](https://www.openstreetmap.org/way/1353050327)

### Continuidad entre equipos

- **Change of work area along the same way** · 63 · `Sw1079894940-15` · [#159](https://github.com/Rolilink/open-pty/issues/159), [#160](https://github.com/Rolilink/open-pty/issues/160). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 56 · `Tr21932827` · [#155](https://github.com/Rolilink/open-pty/issues/155), [#157](https://github.com/Rolilink/open-pty/issues/157), [#159](https://github.com/Rolilink/open-pty/issues/159). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 38 · `J1026979109` · [#158](https://github.com/Rolilink/open-pty/issues/158), [#159](https://github.com/Rolilink/open-pty/issues/159). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 19 · `LX00337` · [#159](https://github.com/Rolilink/open-pty/issues/159), [#160](https://github.com/Rolilink/open-pty/issues/160). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J1026979109
~~~

## Parques y vegetación

Hay 54 entradas municipales de 2022 para este corregimiento. La comparación se hizo por nombre. Revisa la fecha, accesos y límites en fuentes actuales. Las jornadas de plantación orientan la selección de especies. Confirma el estado actual de cada ejemplar por separado.

[Inventario de parques y jornadas de plantación](GREEN.md) · [Dirección de Gestión Ambiental](https://www.datosabiertos.gob.pa/dataset/alcaldia-de-panama-mupa-direccion-de-gestion-ambiental) · CC0

~~~sh
python3 field.py park 159 --all
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#1135](https://github.com/Rolilink/open-pty/issues/1135) | Cabra No.1 | Cabra No.1 · `b2-2865` | [n7779726953](https://www.openstreetmap.org/node/7779726953) · variante | — |
| [#1136](https://github.com/Rolilink/open-pty/issues/1136) | Castilla Real I | Los Lotes · `b2-2869` | [w721948406](https://www.openstreetmap.org/way/721948406) · variante | — |
| [#1137](https://github.com/Rolilink/open-pty/issues/1137) | Castilla Real II | Los Lotes · `b2-2870` | [w721948407](https://www.openstreetmap.org/way/721948407) · variante | — |
| [#1138](https://github.com/Rolilink/open-pty/issues/1138) | Castilla Real IV | Los Lotes · `b2-2873` | Por ubicar | — |
| [#1139](https://github.com/Rolilink/open-pty/issues/1139) | Los Lotes | Los Lotes · `b2-2874` | [n7779727642](https://www.openstreetmap.org/node/7779727642) | — |
| [#1140](https://github.com/Rolilink/open-pty/issues/1140) | Residencial Colinas del Este | Los Lotes · `b2-2875` | Por ubicar | — |
| [#1141](https://github.com/Rolilink/open-pty/issues/1141) | Entrada a Pacora | Pacora · `b2-2879` | Por ubicar | — |
| [#1142](https://github.com/Rolilink/open-pty/issues/1142) | Inmaculada Concepción | Pacora · `b2-2880` | [w868462949](https://www.openstreetmap.org/way/868462949) | — |
| [#1143](https://github.com/Rolilink/open-pty/issues/1143) | Juventud Rosales | Pacora · `b2-2881` | Por ubicar | — |
| [#1144](https://github.com/Rolilink/open-pty/issues/1144) | Las Colinas de Pacora | Pacora · `b2-2882` | [w1354738152](https://www.openstreetmap.org/way/1354738152) | — |
| [#1145](https://github.com/Rolilink/open-pty/issues/1145) | Los Ángeles | Pacora · `b2-2883` | [gn12280236](https://www.geonames.org/12280236/) | — |
| [#1146](https://github.com/Rolilink/open-pty/issues/1146) | Pacora | Pacora · `b2-2884` | [n931383178](https://www.openstreetmap.org/node/931383178) | [w192701889](https://www.openstreetmap.org/way/192701889) · 73 m |
| [#1147](https://github.com/Rolilink/open-pty/issues/1147) | Villas Pacora River | Pacora · `b2-2885` | Por ubicar | — |
| [#1148](https://github.com/Rolilink/open-pty/issues/1148) | Ángel Guardián | Pacora · `b2-2886` | Por ubicar | — |
| [#1149](https://github.com/Rolilink/open-pty/issues/1149) | Barriada Arnulfo Arias Madrid | Barriada Arnulfo Arias Madrid · `b2-2890` | [n7779726952](https://www.openstreetmap.org/node/7779726952) | [w388779850](https://www.openstreetmap.org/way/388779850) · 53 m |
| [#1150](https://github.com/Rolilink/open-pty/issues/1150) | Barriada Caminos de Omar | Barriada Caminos de Omar · `b2-2894` | [n7779726951](https://www.openstreetmap.org/node/7779726951) | [w620929046](https://www.openstreetmap.org/way/620929046) · 98 m |
| [#1151](https://github.com/Rolilink/open-pty/issues/1151) | Residencial Los Portales | Residencial Los Portales · `b2-2898` | [w380116426](https://www.openstreetmap.org/way/380116426) | [w620917559](https://www.openstreetmap.org/way/620917559) · 21 m |
| [#1152](https://github.com/Rolilink/open-pty/issues/1152) | Barriada San Juan | Barriada San Juan · `b2-2902` | [w731164461](https://www.openstreetmap.org/way/731164461) | — |
| [#1153](https://github.com/Rolilink/open-pty/issues/1153) | Ciudad Parque de San Juan | Barriada San Juan · `b2-2903` | Por ubicar | — |
| [#1154](https://github.com/Rolilink/open-pty/issues/1154) | Las Coronas de San Juan | Barriada San Juan · `b2-2904` | Por ubicar | — |
| [#1155](https://github.com/Rolilink/open-pty/issues/1155) | Altos de Azul | Ciudad Santa Fe · `b2-2908` | Por ubicar | — |
| [#1156](https://github.com/Rolilink/open-pty/issues/1156) | Brisas del Mirador deluxe I | Ciudad Santa Fe · `b2-2909` | Por ubicar | — |
| [#1157](https://github.com/Rolilink/open-pty/issues/1157) | Brisas del Mirador deluxe II | Ciudad Santa Fe · `b2-2910` | Por ubicar | — |
| [#1158](https://github.com/Rolilink/open-pty/issues/1158) | Brisas del Mirador I | Ciudad Santa Fe · `b2-2911` | Por ubicar | — |
| [#1159](https://github.com/Rolilink/open-pty/issues/1159) | Brisas del Mirador II | Ciudad Santa Fe · `b2-2912` | Por ubicar | — |
| [#1160](https://github.com/Rolilink/open-pty/issues/1160) | Brisas del Mirador III | Ciudad Santa Fe · `b2-2913` | Por ubicar | — |
| [#1161](https://github.com/Rolilink/open-pty/issues/1161) | Mirador del Bosque | Ciudad Santa Fe · `b2-2914` | Por ubicar | — |
| [#1162](https://github.com/Rolilink/open-pty/issues/1162) | Residencial Santa Isabel | Ciudad Santa Fe · `b2-2915` | [gn12280099](https://www.geonames.org/12280099/) | [w389936379](https://www.openstreetmap.org/way/389936379) · 120 m |
| [#1163](https://github.com/Rolilink/open-pty/issues/1163) | El Trébol No.1 | Residencial El Trébol · `b2-2918` | Por ubicar | — |
| [#1164](https://github.com/Rolilink/open-pty/issues/1164) | El Trébol No.2 | Residencial El Trébol · `b2-2919` | [w389912582](https://www.openstreetmap.org/way/389912582) · variante | — |
| [#1165](https://github.com/Rolilink/open-pty/issues/1165) | Residencial El Trébol | Residencial El Trébol · `b2-2920` | [w389952605](https://www.openstreetmap.org/way/389952605) | [w388771267](https://www.openstreetmap.org/way/388771267) · 36 m |
| [#1166](https://github.com/Rolilink/open-pty/issues/1166) | Residencial Los Jardines | Residencial Los Jardines del Este · `b2-2924` | [w388771262](https://www.openstreetmap.org/way/388771262) | [w365613561](https://www.openstreetmap.org/way/365613561) · 111 m |
| [#1167](https://github.com/Rolilink/open-pty/issues/1167) | Residencial Los Jardines II | Residencial Los Jardines del Este · `b2-2925` | Por ubicar | — |
| [#1168](https://github.com/Rolilink/open-pty/issues/1168) | Residencial Los Jardines III | Residencial Los Jardines del Este · `b2-2926` | Por ubicar | — |
| [#1169](https://github.com/Rolilink/open-pty/issues/1169) | Residencial Santa Rita | Residencial Santa Rita · `b2-2930` | [w380112951](https://www.openstreetmap.org/way/380112951) | — |
| [#1170](https://github.com/Rolilink/open-pty/issues/1170) | Residencial Santa Rita II | Residencial Santa Rita · `b2-2931` | Por ubicar | — |
| [#1171](https://github.com/Rolilink/open-pty/issues/1171) | Residencial Santa Sofía | Residencial Santa Rita · `b2-2932` | Por ubicar | — |
| [#1172](https://github.com/Rolilink/open-pty/issues/1172) | Urbanización Altos de Santa Rita | Residencial Santa Rita · `b2-2933` | Por ubicar | — |
| [#1173](https://github.com/Rolilink/open-pty/issues/1173) | Villas de Santa Rita | Residencial Santa Rita · `b2-2934` | Por ubicar | — |
| [#1174](https://github.com/Rolilink/open-pty/issues/1174) | Urbanización Alto de Colinas Campestres | Urbanización Alto de Colinas Campestres · `b2-2938` | Por ubicar | — |
| [#1175](https://github.com/Rolilink/open-pty/issues/1175) | Urbanización Santa Clara | Urbanización Santa Clara · `b2-2942` | [gn12280086](https://www.geonames.org/12280086/) | — |
| [#1176](https://github.com/Rolilink/open-pty/issues/1176) | Urbanización Condado Real | Urbanización Condado Real · `b2-2946` | [n12540780292](https://www.openstreetmap.org/node/12540780292) | — |
| [#1177](https://github.com/Rolilink/open-pty/issues/1177) | Pontevedra | Puertas de Galicia · `b2-2950` | Por ubicar | — |
| [#1178](https://github.com/Rolilink/open-pty/issues/1178) | Puertas de Capela | Puertas de Galicia · `b2-2951` | Por ubicar | — |
| [#1179](https://github.com/Rolilink/open-pty/issues/1179) | Puertas de Compostela | Puertas de Galicia · `b2-2952` | Por ubicar | — |
| [#1180](https://github.com/Rolilink/open-pty/issues/1180) | Puertas de Villalba | Puertas de Galicia · `b2-2953` | Por ubicar | — |
| [#1477](https://github.com/Rolilink/open-pty/issues/1477) | Altos de Pacora (parte) | Altos de Pacora · `p3-east-639` | [n7781660320](https://www.openstreetmap.org/node/7781660320) | — |
| [#1478](https://github.com/Rolilink/open-pty/issues/1478) | Altos de Tataré | Altos de Tataré · `p3-east-640` | [n5071740065](https://www.openstreetmap.org/node/5071740065) | — |
| [#1479](https://github.com/Rolilink/open-pty/issues/1479) | Altos de Utivé (parte) | Altos de Utivé · `p3-east-641` | [n7781654529](https://www.openstreetmap.org/node/7781654529) | — |
| [#1480](https://github.com/Rolilink/open-pty/issues/1480) | Altos del Tecal | Altos del Tecal · `p3-east-642` | Por ubicar | — |
| [#1481](https://github.com/Rolilink/open-pty/issues/1481) | Barriada Los Ángeles | Barriada Los Ángeles · `p3-east-645` | [gn12280236](https://www.geonames.org/12280236/) · compartida | — |
| [#1482](https://github.com/Rolilink/open-pty/issues/1482) | Betagrama | Betagrama · `p3-east-647` | [gn12280230](https://www.geonames.org/12280230/) | — |
| [#1483](https://github.com/Rolilink/open-pty/issues/1483) | Brisas de Tataré | Brisas de Tataré · `p3-east-648` | Por ubicar | — |
| [#1484](https://github.com/Rolilink/open-pty/issues/1484) | Cerro Azul (parte) | Cerro Azul · `p3-east-650` | Por ubicar | — |
| [#1485](https://github.com/Rolilink/open-pty/issues/1485) | Ciudad de Las Américas | Ciudad de Las Américas · `p3-east-651` | Por ubicar | — |
| [#1486](https://github.com/Rolilink/open-pty/issues/1486) | Colinas de Tataré | Colinas de Tataré · `p3-east-653` | Por ubicar | — |
| [#1487](https://github.com/Rolilink/open-pty/issues/1487) | Condado Real Rural | Condado Real Rural · `p3-east-654` | Por ubicar | — |
| [#1488](https://github.com/Rolilink/open-pty/issues/1488) | El Bajo | El Bajo · `p3-east-655` | Por ubicar | — |
| [#1489](https://github.com/Rolilink/open-pty/issues/1489) | Entrada de Los Lotes | Entrada de Los Lotes · `p3-east-656` | Por ubicar | — |
| [#1490](https://github.com/Rolilink/open-pty/issues/1490) | La Boca de Tocumen | La Boca de Tocumen · `p3-east-657` | [gn12280248](https://www.geonames.org/12280248/) | — |
| [#1491](https://github.com/Rolilink/open-pty/issues/1491) | La Cabanga (parte) | La Cabanga · `p3-east-658` | [gn12280231](https://www.geonames.org/12280231/) | — |
| [#1492](https://github.com/Rolilink/open-pty/issues/1492) | La Cabaña | La Cabaña · `p3-east-659` | [gn12275544](https://www.geonames.org/12275544/) | — |
| [#1493](https://github.com/Rolilink/open-pty/issues/1493) | La Estancia | La Estancia · `p3-east-660` | [n7779754176](https://www.openstreetmap.org/node/7779754176) | — |
| [#1494](https://github.com/Rolilink/open-pty/issues/1494) | La Mesa Arriba o La China (parte) | La Mesa Arriba o La China · `p3-east-663` | Por ubicar | — |
| [#1495](https://github.com/Rolilink/open-pty/issues/1495) | La Piñuelita | La Piñuelita · `p3-east-664` | [gn3706919](https://www.geonames.org/3706919/) | — |
| [#1496](https://github.com/Rolilink/open-pty/issues/1496) | La Quebradita de Cerro Azul | La Quebradita de Cerro Azul · `p3-east-665` | Por ubicar | — |
| [#1497](https://github.com/Rolilink/open-pty/issues/1497) | Las Cañazas | Las Cañazas · `p3-east-666` | [gn12280001](https://www.geonames.org/12280001/) | — |
| [#1498](https://github.com/Rolilink/open-pty/issues/1498) | Llano de Cerro Azul | Llano de Cerro Azul · `p3-east-667` | [n7779728263](https://www.openstreetmap.org/node/7779728263) | — |
| [#1499](https://github.com/Rolilink/open-pty/issues/1499) | Los Bravos de Utivé | Los Bravos de Utivé · `p3-east-668` | [gn3705489](https://www.geonames.org/3705489/) | — |
| [#1500](https://github.com/Rolilink/open-pty/issues/1500) | Malengue | Malengue · `p3-east-670` | [n7779727640](https://www.openstreetmap.org/node/7779727640) | — |
| [#1501](https://github.com/Rolilink/open-pty/issues/1501) | Nuevo Sitio | Nuevo Sitio · `p3-east-671` | [gn3703819](https://www.geonames.org/3703819/) | — |
| [#1502](https://github.com/Rolilink/open-pty/issues/1502) | Pueblo Nuevo | Pueblo Nuevo · `p3-east-673` | [n7779727641](https://www.openstreetmap.org/node/7779727641) | — |
| [#1503](https://github.com/Rolilink/open-pty/issues/1503) | Sacramento | Sacramento · `p3-east-679` | [w1353155046](https://www.openstreetmap.org/way/1353155046) | — |
| [#1504](https://github.com/Rolilink/open-pty/issues/1504) | San Rafael | San Rafael · `p3-east-680` | [gn3701287](https://www.geonames.org/3701287/) | — |
| [#1505](https://github.com/Rolilink/open-pty/issues/1505) | Santa Clara | Santa Clara · `p3-east-681` | [gn3701238](https://www.geonames.org/3701238/) | [w620921998](https://www.openstreetmap.org/way/620921998) · 86 m |
| [#1506](https://github.com/Rolilink/open-pty/issues/1506) | Tres Brazos (parte) | Tres Brazos · `p3-east-682` | [gn12275543](https://www.geonames.org/12275543/) | — |
| [#1507](https://github.com/Rolilink/open-pty/issues/1507) | Utivé | Utivé · `p3-east-686` | [n7779754093](https://www.openstreetmap.org/node/7779754093) | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 4,647 | `height` 8 · `levels` 4,026 · `facade` 0 · `roof` 41 · `roof_detail` 0 |
| Volúmenes parciales | `part` | 7 | `height` 1 · `levels` 6 · `facade` 0 · `roof` 3 |
| Vías | `road` | 2,190 | `width` 0 · `paving` 428 · `lanes` 87 · `pedestrian` 8 · `pedestrian_width` 0 · `bicycle` 0 · `lighting` 1 · `directions` 277 · `width_paving_lanes` 0 · `none` 1,759 · `partial_view` 9 · `held_view` 3 |
| Ramales | `ramp` | 14 | `width` 0 · `paving` 7 · `lanes` 0 · `directions` 11 · `vertical` 0 |
| Recorridos a pie | `walk` | 153 | `width` 2 · `paving` 4 · `accessible` 0 · `lighting` 0 |
| Escaleras | `stairs` | 6 | `width` 0 · `accessible` 0 · `paving` 0 · `protection` 0 · `vertical` 6 |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 35 | `vertical` 35 · `width` 0 · `lighting` 0 · `protection` 0 · `partial_view` 1 |
| Túneles | `tunnel` | 15 | `vertical` 15 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 18 | `crossing` 16 · `signal` 0 · `accessible` 0 · `lighting` 0 |
| Señales luminosas | `signal` | 0 | Sin registros |
| Transporte público | `transit` | 27 | `transport` 19 · `accessible` 0 · `lighting` 0 · `partial_view` 1 |
| Parques y deporte | `park-sport` | 72 | `park` 72 · `accessible` 0 · `lighting` 0 |
| Vegetación | `vegetation` | 105 | `green` 59 · `trees` 0 |
| Red hídrica | `water` | 140 | `drain` 103 · `width` 1 · `vertical` 15 |
| Industria | `industry` | 122 | `roof` 14 · `height` 0 · `levels` 55 · `construction` 4 · `held_view` 1 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 189 unidades con posibles cubiertas, 100 que requieren un recorrido de borde, 6 para revisar el uso de suelo y 90 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
