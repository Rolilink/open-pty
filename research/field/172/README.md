[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#138](https://github.com/Rolilink/open-pty/issues/138) → [#172](https://github.com/Rolilink/open-pty/issues/172)

# Ernesto Córdoba Campos

Panamá · [r11403433](https://www.openstreetmap.org/relation/11403433) v9 · 78 barrios urbanos y 1 lugares adicionales · 32 de 79 con pista de ubicación

[2,326 puntos](objects.csv) · [250 manzanas](blocks.csv) · [1,900 trazas](streets.csv) · [53 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#172`. En el archivo descomprimido entra en `areas/138/172/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Ernesto Córdoba Campos](../maps/districts/172.webp)

Según el INEC hay 20,227 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 143 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Follow Gonzalillo, Villa María, the Cinta Norteña and Río Las Lajas. Check road crests and river approaches, including connections across the Villa Zaita boundary.

### Secuencia

Start with Calle A and resolve the road, stream and walking edges before assigning deck or bank elevations. Then review the Villa Zaita frontage as a dated approach study and trace each pedestrian link to its endpoint. Keep Bodegas Grupo Tova and Yappy Park at mapped outlines until views establish their frontage, access and ground contact.

### Revisión independiente

Calle A crosses Quebrada Santa Rita in plan. Frames 8–10 show road approaches but leave the channel opening and walking edges unresolved. The mall’s January 2024 driveway view also falls short of confirming current pedestrian access.

### A pie de calle

Keep edge treatments local to each station. Las Peras has small, varied frontage thresholds against a graded street. Juan Meloni has a greener setback and physically separated paved strips near the stream, while the Cabos junction widens into a paved mouth with a planted edge whose connector assignment is unresolved. Use the Las Peras cues only within the matched residential sample. Follow mapped crossing layers at Juan Meloni and Cabos. Check thresholds, path joins and junction edges on foot before adding continuous curbs, access details or stop shade.

### Límites y casos especiales

NORTH01 had no matched Yappy Park view. EDGE01 adds south roadside context but leaves the gate, planting and slope break unverified.

### Primeras tareas verificables

- [ ] Audit the two signal-tagged nodes in cell 10,-114 against their parent ways and path endpoints. Assign a crossing only where its route spans a carriageway between verified landings. Record any point at a path start separately and hold unresolved connections. [n11734809761](https://www.openstreetmap.org/node/11734809761) · [n11734809762](https://www.openstreetmap.org/node/11734809762)
- [ ] Trace both layer-1 footways at Quebrada María Hernández. Confirm each pair of endpoints and bank landings before counting distinct spans. Check approach continuity and an open channel beneath each confirmed span in a side section. [w1329761228](https://www.openstreetmap.org/way/1329761228) · [w1329761230](https://www.openstreetmap.org/way/1329761230) · [w660846465](https://www.openstreetmap.org/way/660846465)
- [ ] Audit pedestrian access from the local street to the mapped steps. Locate both landings and the actual slope break in side view before placing stairs. Verify both joins and keep any unobserved link or step count unresolved. [w1262547630](https://www.openstreetmap.org/way/1262547630)
- [ ] Check the Transístmica crossing of the layer-minus-one Río Las Lajas culvert. The road lacks a level tag in the extract. Require identifiable inlet and outlet and a section showing the channel below a continuous road grade before accepting either portal or clearance. [w1194857110](https://www.openstreetmap.org/way/1194857110) · [w863581509](https://www.openstreetmap.org/way/863581509)

### Continuidad entre equipos

- **Interchange spanning teams** · 16 · `CR1089309120` · [#171](https://github.com/Rolilink/open-pty/issues/171), [#172](https://github.com/Rolilink/open-pty/issues/172). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Change of work area along the same way** · 69 · `Sw1089309120-2` · [#171](https://github.com/Rolilink/open-pty/issues/171), [#172](https://github.com/Rolilink/open-pty/issues/172). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 87 · `Tw1028146817` · [#154](https://github.com/Rolilink/open-pty/issues/154), [#172](https://github.com/Rolilink/open-pty/issues/172), [#173](https://github.com/Rolilink/open-pty/issues/173), [#174](https://github.com/Rolilink/open-pty/issues/174), [#175](https://github.com/Rolilink/open-pty/issues/175). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 88 · `J11177302480` · [#172](https://github.com/Rolilink/open-pty/issues/172), [#173](https://github.com/Rolilink/open-pty/issues/173). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 31 · `LX00368` · [#171](https://github.com/Rolilink/open-pty/issues/171), [#172](https://github.com/Rolilink/open-pty/issues/172). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J11177302480
~~~

## Parques y vegetación

Hay 49 entradas municipales de 2022 para este corregimiento. La comparación se hizo por nombre. Revisa la fecha, accesos y límites en fuentes actuales. Las jornadas de plantación orientan la selección de especies. Confirma el estado actual de cada ejemplar por separado.

[Inventario de parques y jornadas de plantación](GREEN.md) · [Dirección de Gestión Ambiental](https://www.datosabiertos.gob.pa/dataset/alcaldia-de-panama-mupa-direccion-de-gestion-ambiental) · CC0

~~~sh
python3 field.py park 172 --all
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#483](https://github.com/Rolilink/open-pty/issues/483) | Altos del Lirio | Altos del Lirio · `b2-3172` | Por ubicar | — |
| [#484](https://github.com/Rolilink/open-pty/issues/484) | Barriada Suntracs | Altos del Lirio · `b2-3173` | [gn12245562](https://www.geonames.org/12245562/) | [w623467927](https://www.openstreetmap.org/way/623467927) · 4 m |
| [#485](https://github.com/Rolilink/open-pty/issues/485) | Channel | Altos del Lirio · `b2-3174` | Por ubicar | — |
| [#486](https://github.com/Rolilink/open-pty/issues/486) | Edgardo Vernaza | Altos del Lirio · `b2-3175` | [gn12280180](https://www.geonames.org/12280180/) | [w623177446](https://www.openstreetmap.org/way/623177446) · 13 m |
| [#487](https://github.com/Rolilink/open-pty/issues/487) | El Colmenar | Altos del Lirio · `b2-3176` | Por ubicar | — |
| [#488](https://github.com/Rolilink/open-pty/issues/488) | El Progreso | Altos del Lirio · `b2-3177` | Por ubicar | — |
| [#489](https://github.com/Rolilink/open-pty/issues/489) | La Primavera | Altos del Lirio · `b2-3178` | Por ubicar | — |
| [#490](https://github.com/Rolilink/open-pty/issues/490) | Nueva Esperanza | Altos del Lirio · `b2-3179` | Por ubicar | — |
| [#491](https://github.com/Rolilink/open-pty/issues/491) | Nueva Libia | Altos del Lirio · `b2-3180` | Por ubicar | — |
| [#492](https://github.com/Rolilink/open-pty/issues/492) | Nuevo Gonzalillo | Altos del Lirio · `b2-3181` | [gn12245566](https://www.geonames.org/12245566/) | [w808259815](https://www.openstreetmap.org/way/808259815) · 151 m |
| [#493](https://github.com/Rolilink/open-pty/issues/493) | Nuevo Progreso | Altos del Lirio · `b2-3182` | [gn10180076](https://www.geonames.org/10180076/) | — |
| [#494](https://github.com/Rolilink/open-pty/issues/494) | Tierra Prometida | Altos del Lirio · `b2-3183` | [gn12280177](https://www.geonames.org/12280177/) | [w1214397549](https://www.openstreetmap.org/way/1214397549) · 27 m |
| [#495](https://github.com/Rolilink/open-pty/issues/495) | Villa María | Altos del Lirio · `b2-3184` | [gn12280178](https://www.geonames.org/12280178/) | — |
| [#496](https://github.com/Rolilink/open-pty/issues/496) | Villa Milagros | Altos del Lirio · `b2-3185` | [gn12245560](https://www.geonames.org/12245560/) | [w554050391](https://www.openstreetmap.org/way/554050391) · 12 m |
| [#497](https://github.com/Rolilink/open-pty/issues/497) | Gonzalillo | Gonzalillo · `b2-3189` | [gn10180075](https://www.geonames.org/10180075/) | [w623531864](https://www.openstreetmap.org/way/623531864) · 20 m |
| [#498](https://github.com/Rolilink/open-pty/issues/498) | Altos de La Rotonda | Las Cumbres · `b2-3192` | [gn12245561](https://www.geonames.org/12245561/) | — |
| [#499](https://github.com/Rolilink/open-pty/issues/499) | Altos de Las Cumbres | Las Cumbres · `b2-3193` | Por ubicar | — |
| [#500](https://github.com/Rolilink/open-pty/issues/500) | Altos de Las Lomas | Las Cumbres · `b2-3194` | Por ubicar | — |
| [#501](https://github.com/Rolilink/open-pty/issues/501) | Altos de Villa Zaíta | Las Cumbres · `b2-3195` | Por ubicar | — |
| [#502](https://github.com/Rolilink/open-pty/issues/502) | Barriada Quintas Reales | Las Cumbres · `b2-3196` | [w1442077781](https://www.openstreetmap.org/way/1442077781) · compartida | — |
| [#503](https://github.com/Rolilink/open-pty/issues/503) | Barriada Santa Librada (parte) | Las Cumbres · `b2-3197` | [n7789279880](https://www.openstreetmap.org/node/7789279880) | [w621303693](https://www.openstreetmap.org/way/621303693) · 33 m |
| [#504](https://github.com/Rolilink/open-pty/issues/504) | Barriada Villa Magna | Las Cumbres · `b2-3198` | Por ubicar | — |
| [#505](https://github.com/Rolilink/open-pty/issues/505) | Casa Real | Las Cumbres · `b2-3199` | Por ubicar | — |
| [#506](https://github.com/Rolilink/open-pty/issues/506) | Ciudad San Lorenzo | Las Cumbres · `b2-3200` | [gn12245550](https://www.geonames.org/12245550/) | [w74113660](https://www.openstreetmap.org/way/74113660) · 205 m |
| [#507](https://github.com/Rolilink/open-pty/issues/507) | Colinas del Rocío | Las Cumbres · `b2-3201` | [gn12246014](https://www.geonames.org/12246014/) | [w620699452](https://www.openstreetmap.org/way/620699452) · 1 m |
| [#508](https://github.com/Rolilink/open-pty/issues/508) | El Rocío | Las Cumbres · `b2-3202` | [gn12246015](https://www.geonames.org/12246015/) | [w74116717](https://www.openstreetmap.org/way/74116717) · 3 m |
| [#509](https://github.com/Rolilink/open-pty/issues/509) | Fontainbleu | Las Cumbres · `b2-3203` | Por ubicar | — |
| [#510](https://github.com/Rolilink/open-pty/issues/510) | La Alegría | Las Cumbres · `b2-3204` | [w1249448405](https://www.openstreetmap.org/way/1249448405) | [w620699774](https://www.openstreetmap.org/way/620699774) · 115 m |
| [#511](https://github.com/Rolilink/open-pty/issues/511) | Las Cumbres Rural | Las Cumbres · `b2-3205` | Por ubicar | — |
| [#512](https://github.com/Rolilink/open-pty/issues/512) | Las Praderas del Rocío | Las Cumbres · `b2-3206` | [gn12245556](https://www.geonames.org/12245556/) | [w858710463](https://www.openstreetmap.org/way/858710463) · 0 m |
| [#513](https://github.com/Rolilink/open-pty/issues/513) | Los Cipreses | Las Cumbres · `b2-3207` | Por ubicar | — |
| [#514](https://github.com/Rolilink/open-pty/issues/514) | Los Verdes (parte) | Las Cumbres · `b2-3208` | Por ubicar | — |
| [#515](https://github.com/Rolilink/open-pty/issues/515) | Milla 9 (parte) | Las Cumbres · `b2-3209` | [gn12245849](https://www.geonames.org/12245849/) | [w1194857110](https://www.openstreetmap.org/way/1194857110) · 45 m |
| [#516](https://github.com/Rolilink/open-pty/issues/516) | P.H. Emerald Village | Las Cumbres · `b2-3210` | Por ubicar | — |
| [#517](https://github.com/Rolilink/open-pty/issues/517) | Plaza del Rocio | Las Cumbres · `b2-3211` | Por ubicar | — |
| [#518](https://github.com/Rolilink/open-pty/issues/518) | Quintas Reales | Las Cumbres · `b2-3212` | [w1442077781](https://www.openstreetmap.org/way/1442077781) · compartida | — |
| [#519](https://github.com/Rolilink/open-pty/issues/519) | Reparto Portofino | Las Cumbres · `b2-3213` | [w1442077780](https://www.openstreetmap.org/way/1442077780) | — |
| [#520](https://github.com/Rolilink/open-pty/issues/520) | Reparto Venetto | Las Cumbres · `b2-3214` | Por ubicar | — |
| [#521](https://github.com/Rolilink/open-pty/issues/521) | Residencial Alambra | Las Cumbres · `b2-3215` | [gn12245558](https://www.geonames.org/12245558/) | — |
| [#522](https://github.com/Rolilink/open-pty/issues/522) | Residencial Altos de La Rotonda | Las Cumbres · `b2-3216` | [gn12245561](https://www.geonames.org/12245561/) · compartida | — |
| [#523](https://github.com/Rolilink/open-pty/issues/523) | Residencial La Reserva | Las Cumbres · `b2-3217` | [w834434062](https://www.openstreetmap.org/way/834434062) | — |
| [#524](https://github.com/Rolilink/open-pty/issues/524) | Residencial Los Laureles | Las Cumbres · `b2-3218` | Por ubicar | — |
| [#525](https://github.com/Rolilink/open-pty/issues/525) | Residencial Palmas Bellas | Las Cumbres · `b2-3219` | Por ubicar | — |
| [#526](https://github.com/Rolilink/open-pty/issues/526) | Residencial Palmas de Mallorca | Las Cumbres · `b2-3220` | [gn12245559](https://www.geonames.org/12245559/) | — |
| [#527](https://github.com/Rolilink/open-pty/issues/527) | Residencial Plaza Valencia | Las Cumbres · `b2-3221` | Por ubicar | — |
| [#528](https://github.com/Rolilink/open-pty/issues/528) | Residencial Portofino | Las Cumbres · `b2-3222` | Por ubicar | — |
| [#529](https://github.com/Rolilink/open-pty/issues/529) | Residencial Villa Florence | Las Cumbres · `b2-3223` | Por ubicar | — |
| [#530](https://github.com/Rolilink/open-pty/issues/530) | Residencial Villa Miramar | Las Cumbres · `b2-3224` | Por ubicar | — |
| [#531](https://github.com/Rolilink/open-pty/issues/531) | Residencial Villa Serena | Las Cumbres · `b2-3225` | Por ubicar | — |
| [#533](https://github.com/Rolilink/open-pty/issues/533) | San Marino | Las Cumbres · `b2-3226` | Por ubicar | — |
| [#534](https://github.com/Rolilink/open-pty/issues/534) | Santa Rita | Las Cumbres · `b2-3227` | [gn3701147](https://www.geonames.org/3701147/) | — |
| [#535](https://github.com/Rolilink/open-pty/issues/535) | Urbanización Jardines de Sevilla | Las Cumbres · `b2-3228` | Por ubicar | — |
| [#536](https://github.com/Rolilink/open-pty/issues/536) | Urbanización Louis Martinz | Las Cumbres · `b2-3229` | [gn12245850](https://www.geonames.org/12245850/) | [w1262547635](https://www.openstreetmap.org/way/1262547635) · 135 m |
| [#537](https://github.com/Rolilink/open-pty/issues/537) | Urbanización Posada del Roble | Las Cumbres · `b2-3230` | Por ubicar | — |
| [#538](https://github.com/Rolilink/open-pty/issues/538) | Urbanización Princesa de Gales | Las Cumbres · `b2-3231` | [gn12245549](https://www.geonames.org/12245549/) | — |
| [#539](https://github.com/Rolilink/open-pty/issues/539) | Villa Alpina | Las Cumbres · `b2-3232` | [gn12245557](https://www.geonames.org/12245557/) | — |
| [#540](https://github.com/Rolilink/open-pty/issues/540) | Villa Alpina Final | Las Cumbres · `b2-3233` | [gn12245563](https://www.geonames.org/12245563/) | — |
| [#541](https://github.com/Rolilink/open-pty/issues/541) | Villa Campestre | Las Cumbres · `b2-3234` | Por ubicar | — |
| [#180](https://github.com/Rolilink/open-pty/issues/180) | Villa Zaíta (parte) | Las Cumbres · `b2-3235` | [n638597527](https://www.openstreetmap.org/node/638597527) | [w858710470](https://www.openstreetmap.org/way/858710470) · 139 m |
| [#542](https://github.com/Rolilink/open-pty/issues/542) | Villa Zaíta o Sitio Pedro Goitia | Las Cumbres · `b2-3236` | Por ubicar | — |
| [#543](https://github.com/Rolilink/open-pty/issues/543) | Villas del Prado | Las Cumbres · `b2-3239` | [gn12246013](https://www.geonames.org/12246013/) | — |
| [#544](https://github.com/Rolilink/open-pty/issues/544) | Villas del Rocío | Las Cumbres · `b2-3240` | Por ubicar | — |
| [#545](https://github.com/Rolilink/open-pty/issues/545) | Vistas del Rocío | Las Cumbres · `b2-3241` | Por ubicar | — |
| [#546](https://github.com/Rolilink/open-pty/issues/546) | Brisas del Lago | Ciudad del Lago · `b2-3245` | [w633779279](https://www.openstreetmap.org/way/633779279) · variante | — |
| [#547](https://github.com/Rolilink/open-pty/issues/547) | Lagos del Norte | Ciudad del Lago · `b2-3246` | [w633779801](https://www.openstreetmap.org/way/633779801) · variante | — |
| [#548](https://github.com/Rolilink/open-pty/issues/548) | Mirador del Lago | Ciudad del Lago · `b2-3247` | [n5004187098](https://www.openstreetmap.org/node/5004187098) | — |
| [#549](https://github.com/Rolilink/open-pty/issues/549) | Quintas del Lago | Ciudad del Lago · `b2-3248` | [w633781783](https://www.openstreetmap.org/way/633781783) · variante | — |
| [#550](https://github.com/Rolilink/open-pty/issues/550) | Valles del Lago | Ciudad del Lago · `b2-3249` | [w633780175](https://www.openstreetmap.org/way/633780175) · variante | — |
| [#551](https://github.com/Rolilink/open-pty/issues/551) | Vistas del Lago | Ciudad del Lago · `b2-3250` | Por ubicar | — |
| [#552](https://github.com/Rolilink/open-pty/issues/552) | Alpes Norte | Urbanización Brisas del Golf Norte · `b2-3254` | Por ubicar | — |
| [#553](https://github.com/Rolilink/open-pty/issues/553) | Augusta | Urbanización Brisas del Golf Norte · `b2-3255` | Por ubicar | — |
| [#554](https://github.com/Rolilink/open-pty/issues/554) | Everest | Urbanización Brisas del Golf Norte · `b2-3256` | [w1228685553](https://www.openstreetmap.org/way/1228685553) | [w619449166](https://www.openstreetmap.org/way/619449166) · 47 m |
| [#555](https://github.com/Rolilink/open-pty/issues/555) | Mont Blanc | Urbanización Brisas del Golf Norte · `b2-3257` | [w1307286194](https://www.openstreetmap.org/way/1307286194) | [w508520650](https://www.openstreetmap.org/way/508520650) · 74 m |
| [#556](https://github.com/Rolilink/open-pty/issues/556) | Olympus | Urbanización Brisas del Golf Norte · `b2-3258` | [w1249685948](https://www.openstreetmap.org/way/1249685948) | [w366208561](https://www.openstreetmap.org/way/366208561) · 77 m |
| [#557](https://github.com/Rolilink/open-pty/issues/557) | Sierra Nevada | Urbanización Brisas del Golf Norte · `b2-3259` | [w1249685947](https://www.openstreetmap.org/way/1249685947) | [w672981496](https://www.openstreetmap.org/way/672981496) · 126 m |
| [#558](https://github.com/Rolilink/open-pty/issues/558) | Victoria | Urbanización Brisas del Golf Norte · `b2-3260` | Por ubicar | — |
| [#559](https://github.com/Rolilink/open-pty/issues/559) | Aventura | Paseo del Norte · `b2-3264` | [w1307287116](https://www.openstreetmap.org/way/1307287116) · variante | — |
| [#560](https://github.com/Rolilink/open-pty/issues/560) | Vallarta | Paseo del Norte · `b2-3265` | Por ubicar | — |
| [#1385](https://github.com/Rolilink/open-pty/issues/1385) | Altos de Pedregal (parte) | Altos de Pedregal · `p3-east-775` | Por ubicar | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 143 | `height` 0 · `levels` 87 · `facade` 0 · `roof` 0 · `roof_detail` 0 |
| Volúmenes parciales | `part` | 0 | Sin registros |
| Vías | `road` | 1,768 | `width` 0 · `paving` 66 · `lanes` 5 · `pedestrian` 0 · `pedestrian_width` 0 · `bicycle` 2 · `lighting` 0 · `directions` 281 · `width_paving_lanes` 0 · `none` 1,701 · `partial_view` 19 · `held_view` 4 |
| Ramales | `ramp` | 39 | `width` 0 · `paving` 1 · `lanes` 0 · `directions` 33 · `vertical` 0 |
| Recorridos a pie | `walk` | 89 | `width` 0 · `paving` 0 · `accessible` 0 · `lighting` 0 |
| Escaleras | `stairs` | 12 | `width` 0 · `accessible` 0 · `paving` 0 · `protection` 0 · `vertical` 2 |
| Bicicletas | `cycle` | 1 | `width` 0 · `paving` 0 · `directions` 0 · `lighting` 0 |
| Puentes | `bridge` | 31 | `vertical` 31 · `width` 0 · `lighting` 0 · `protection` 0 · `partial_view` 1 |
| Túneles | `tunnel` | 2 | `vertical` 2 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 60 | `crossing` 43 · `signal` 14 · `accessible` 0 · `lighting` 0 |
| Señales luminosas | `signal` | 14 | `signal` 14 · `accessible` 0 · `lighting` 0 |
| Transporte público | `transit` | 3 | `transport` 3 · `accessible` 0 · `lighting` 0 |
| Parques y deporte | `park-sport` | 43 | `park` 43 · `accessible` 0 · `lighting` 0 · `held_view` 1 |
| Vegetación | `vegetation` | 3 | `green` 0 · `trees` 0 |
| Red hídrica | `water` | 14 | `drain` 12 · `width` 0 · `vertical` 2 |
| Industria | `industry` | 1 | `roof` 0 · `height` 0 · `levels` 0 · `construction` 0 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 203 unidades con posibles cubiertas, 41 que requieren un recorrido de borde, 6 para revisar el uso de suelo y 0 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
