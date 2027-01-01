[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#136](https://github.com/Rolilink/open-pty/issues/136) → [#153](https://github.com/Rolilink/open-pty/issues/153)

# Juan Díaz

Panamá · [r11378663](https://www.openstreetmap.org/relation/11378663) v10 · 108 barrios urbanos y 0 lugares adicionales · 34 de 108 con pista de ubicación

[11,454 puntos](objects.csv) · [335 manzanas](blocks.csv) · [5,157 trazas](streets.csv) · [60 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#153`. En el archivo descomprimido entra en `areas/136/153/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Juan Díaz](../maps/districts/153.webp)

Según el INEC hay 18,186 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 3,605 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Compare the Costa del Este and Santa María skyline and shared podiums. Check the stadium district, drainage channels and Corredor Sur ramps.

### Secuencia

Start at El Crisol, where opposing views establish the elevated station and open roadway below. Check the mapped pedestrian approaches and road–drain overlaps before assigning grades. Then review Atrio and Plaza Conquistador as individual landmarks, matching frontage corners before adding relief. Keep Ciudad Deportiva on a visual hold. Use the pinned surface model for terrain context and verify engineered grades separately.

### Revisión independiente

Frames 3–5 establish open roadway beneath El Crisol. The mall views leave façade ownership less certain. Both road overlaps with drain w682100780 remain plan intersections with unresolved grades.

### A pie de calle

Juan Díaz samples show three different road edges. Use the observed frontage or median only at the confirmed reach. The Costanera planted divider is distinct from the Arango commercial approaches and the uncertain Calle 4a residential edges. Check curb cuts, crossing approaches and drainage at street level. The district drainage and ramp inventory supplies topology leads, and the display grade is an estimate.

### Límites y casos especiales

EAST01 had no matched view. EDGE01 adds street context at the western edge. Both maps crop the sports centre, leaving the full perimeter unresolved.

### Primeras tareas verificables

- [ ] Audit the tagged uncontrolled zebra crossing in cell 58,-67. Accept a pedestrian link only when the crossing node and both mapped approaches connect. Hold curb ramps and refuge details pending evidence. [n11401597839](https://www.openstreetmap.org/node/11401597839)
- [ ] Audit Calle 118 Oeste as two-way paved residential access. Verify both travel directions on its mapped segment and confirm the bicycle restriction survives routing export. Leave sidewalk continuity unresolved where unmapped. [w620706338](https://www.openstreetmap.org/way/620706338)
- [ ] Check both road overlaps with the drain at cells 61,-61 and 62,-61. Inspect two terrain sections and preserve drain continuity without a forced road-to-water junction. Hold structure type and grades pending evidence of both approaches and the channel below. [w1124514519](https://www.openstreetmap.org/way/1124514519) · [w1124514522](https://www.openstreetmap.org/way/1124514522) · [w682100780](https://www.openstreetmap.org/way/682100780)

### Continuidad entre equipos

- **Interchange spanning teams** · 13 · `CR1119472227` · [#153](https://github.com/Rolilink/open-pty/issues/153), [#170](https://github.com/Rolilink/open-pty/issues/170). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Adjacent structures** · 8 · `Fw1324872922-w1324872923` · [#153](https://github.com/Rolilink/open-pty/issues/153), [#164](https://github.com/Rolilink/open-pty/issues/164). Confirm linked parts, base volumes and actual party walls. A narrow gap does not imply a walkway. Preserve the original geometry until the relationship is verified.
- **Change of work area along the same way** · 90 · `Sw1255782047-2` · [#153](https://github.com/Rolilink/open-pty/issues/153), [#155](https://github.com/Rolilink/open-pty/issues/155). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 102 · `Tn10270682013` · [#153](https://github.com/Rolilink/open-pty/issues/153), [#155](https://github.com/Rolilink/open-pty/issues/155). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 86 · `J11417935451` · [#153](https://github.com/Rolilink/open-pty/issues/153), [#155](https://github.com/Rolilink/open-pty/issues/155). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 156 · `LX00383` · [#145](https://github.com/Rolilink/open-pty/issues/145), [#153](https://github.com/Rolilink/open-pty/issues/153). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J11417935451
~~~

## Parques y vegetación

Hay 23 entradas municipales de 2022 para este corregimiento. La comparación se hizo por nombre. Revisa la fecha, accesos y límites en fuentes actuales. Las jornadas de plantación orientan la selección de especies. Confirma el estado actual de cada ejemplar por separado.

[Inventario de parques y jornadas de plantación](GREEN.md) · [Dirección de Gestión Ambiental](https://www.datosabiertos.gob.pa/dataset/alcaldia-de-panama-mupa-direccion-de-gestion-ambiental) · CC0

~~~sh
python3 field.py park 153 --all
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#809](https://github.com/Rolilink/open-pty/issues/809) | Altos del Complejo | Juan Díaz · `b2-2460` | Por ubicar | — |
| [#810](https://github.com/Rolilink/open-pty/issues/810) | Altos del Hipódromo | Juan Díaz · `b2-2461` | [n13189873766](https://www.openstreetmap.org/node/13189873766) | — |
| [#811](https://github.com/Rolilink/open-pty/issues/811) | Barriada de Los Guardias | Juan Díaz · `b2-2462` | Por ubicar | — |
| [#812](https://github.com/Rolilink/open-pty/issues/812) | Barriada Nueva Esperanza | Juan Díaz · `b2-2463` | Por ubicar | — |
| [#813](https://github.com/Rolilink/open-pty/issues/813) | Bosques de Altamira | Juan Díaz · `b2-2464` | Por ubicar | — |
| [#814](https://github.com/Rolilink/open-pty/issues/814) | Bosques del Hipódromo | Juan Díaz · `b2-2465` | Por ubicar | — |
| [#815](https://github.com/Rolilink/open-pty/issues/815) | Brisas del Nuevo Hipódromo | Juan Díaz · `b2-2466` | Por ubicar | — |
| [#816](https://github.com/Rolilink/open-pty/issues/816) | Brisas del Sur | Juan Díaz · `b2-2467` | Por ubicar | — |
| [#817](https://github.com/Rolilink/open-pty/issues/817) | Campo Limberg | Juan Díaz · `b2-2468` | [gn12280266](https://www.geonames.org/12280266/) | [w620934169](https://www.openstreetmap.org/way/620934169) · 99 m |
| [#818](https://github.com/Rolilink/open-pty/issues/818) | Ciudad Radial | Juan Díaz · `b2-2469` | [w1280081791](https://www.openstreetmap.org/way/1280081791) | [w561660707](https://www.openstreetmap.org/way/561660707) · 26 m |
| [#819](https://github.com/Rolilink/open-pty/issues/819) | Concepción Municipal (parte) | Juan Díaz · `b2-2470` | Por ubicar | — |
| [#820](https://github.com/Rolilink/open-pty/issues/820) | El Nance | Juan Díaz · `b2-2471` | Por ubicar | — |
| [#821](https://github.com/Rolilink/open-pty/issues/821) | El Pailón | Juan Díaz · `b2-2472` | [gn12280294](https://www.geonames.org/12280294/) | [w561660725](https://www.openstreetmap.org/way/561660725) · 10 m |
| [#822](https://github.com/Rolilink/open-pty/issues/822) | El Sitio | Juan Díaz · `b2-2473` | [gn3709936](https://www.geonames.org/3709936/) | — |
| [#823](https://github.com/Rolilink/open-pty/issues/823) | Francisco Arias Paredes | Juan Díaz · `b2-2474` | Por ubicar | — |
| [#824](https://github.com/Rolilink/open-pty/issues/824) | Guayabito No.1 | Juan Díaz · `b2-2475` | Por ubicar | — |
| [#825](https://github.com/Rolilink/open-pty/issues/825) | Guayabito No.2 | Juan Díaz · `b2-2476` | Por ubicar | — |
| [#826](https://github.com/Rolilink/open-pty/issues/826) | Jardín Olímpico | Juan Díaz · `b2-2477` | [gn12280295](https://www.geonames.org/12280295/) | [w180571548](https://www.openstreetmap.org/way/180571548) · 3 m |
| [#827](https://github.com/Rolilink/open-pty/issues/827) | Jardínes de San Fernando | Juan Díaz · `b2-2478` | Por ubicar | — |
| [#828](https://github.com/Rolilink/open-pty/issues/828) | Juan Díaz | Juan Díaz · `b2-2479` | [n7782307733](https://www.openstreetmap.org/node/7782307733) | [w1238115697](https://www.openstreetmap.org/way/1238115697) · 49 m |
| [#829](https://github.com/Rolilink/open-pty/issues/829) | La Cantera | Juan Díaz · `b2-2480` | Por ubicar | — |
| [#830](https://github.com/Rolilink/open-pty/issues/830) | Las Estaciones | Juan Díaz · `b2-2481` | Por ubicar | — |
| [#831](https://github.com/Rolilink/open-pty/issues/831) | Las Palmeras | Juan Díaz · `b2-2482` | [w1434513961](https://www.openstreetmap.org/way/1434513961) | [w561543519](https://www.openstreetmap.org/way/561543519) · 81 m |
| [#832](https://github.com/Rolilink/open-pty/issues/832) | Llano Bonito | Juan Díaz · `b2-2483` | Por ubicar | — |
| [#833](https://github.com/Rolilink/open-pty/issues/833) | Los Almendros | Juan Díaz · `b2-2484` | Por ubicar | — |
| [#834](https://github.com/Rolilink/open-pty/issues/834) | Nueva Concepción (parte) | Juan Díaz · `b2-2485` | [gn3707898](https://www.geonames.org/3707898/) | [w179989955](https://www.openstreetmap.org/way/179989955) · 64 m |
| [#835](https://github.com/Rolilink/open-pty/issues/835) | Nuevo Porvenir | Juan Díaz · `b2-2486` | Por ubicar | — |
| [#836](https://github.com/Rolilink/open-pty/issues/836) | Parque Industrial | Juan Díaz · `b2-2487` | Por ubicar | — |
| [#837](https://github.com/Rolilink/open-pty/issues/837) | P.H. Mystic Gates | Juan Díaz · `b2-2488` | Por ubicar | — |
| [#838](https://github.com/Rolilink/open-pty/issues/838) | Puerto Juan Díaz (parte) | Juan Díaz · `b2-2489` | Por ubicar | — |
| [#839](https://github.com/Rolilink/open-pty/issues/839) | Residencial Alfa | Juan Díaz · `b2-2490` | Por ubicar | — |
| [#840](https://github.com/Rolilink/open-pty/issues/840) | Residencial Bernal | Juan Díaz · `b2-2491` | Por ubicar | — |
| [#841](https://github.com/Rolilink/open-pty/issues/841) | Residencial Carolina | Juan Díaz · `b2-2492` | Por ubicar | — |
| [#842](https://github.com/Rolilink/open-pty/issues/842) | Residencial Colinas del Carmen | Juan Díaz · `b2-2493` | Por ubicar | — |
| [#843](https://github.com/Rolilink/open-pty/issues/843) | Residencial Costa Novo | Juan Díaz · `b2-2496` | Por ubicar | — |
| [#844](https://github.com/Rolilink/open-pty/issues/844) | Residencial Juan Díaz | Juan Díaz · `b2-2497` | Por ubicar | — |
| [#845](https://github.com/Rolilink/open-pty/issues/845) | Residencial Llano Bonito | Juan Díaz · `b2-2498` | [w686680427](https://www.openstreetmap.org/way/686680427) | [w29408331](https://www.openstreetmap.org/way/29408331) · 192 m |
| [#846](https://github.com/Rolilink/open-pty/issues/846) | Residencial Mariabé | Juan Díaz · `b2-2499` | Por ubicar | — |
| [#847](https://github.com/Rolilink/open-pty/issues/847) | Residencial Olímpico No.1 | Juan Díaz · `b2-2500` | Por ubicar | — |
| [#848](https://github.com/Rolilink/open-pty/issues/848) | Residencial Olímpico No.2 | Juan Díaz · `b2-2501` | Por ubicar | — |
| [#849](https://github.com/Rolilink/open-pty/issues/849) | Residencial Olímpico No.3 | Juan Díaz · `b2-2502` | Por ubicar | — |
| [#850](https://github.com/Rolilink/open-pty/issues/850) | Residencial Parque del Este | Juan Díaz · `b2-2503` | [w833700145](https://www.openstreetmap.org/way/833700145) | [w180571495](https://www.openstreetmap.org/way/180571495) · 185 m |
| [#851](https://github.com/Rolilink/open-pty/issues/851) | Residencial Santa Inés | Juan Díaz · `b2-2504` | Por ubicar | — |
| [#852](https://github.com/Rolilink/open-pty/issues/852) | San Cristóbal | Juan Díaz · `b2-2505` | [n7782338699](https://www.openstreetmap.org/node/7782338699) | — |
| [#853](https://github.com/Rolilink/open-pty/issues/853) | San Fernando | Juan Díaz · `b2-2506` | [gn3701487](https://www.geonames.org/3701487/) | — |
| [#854](https://github.com/Rolilink/open-pty/issues/854) | San Pedro No.1 | Juan Díaz · `b2-2507` | [n13189873765](https://www.openstreetmap.org/node/13189873765) · variante | — |
| [#855](https://github.com/Rolilink/open-pty/issues/855) | San Pedro No.2 | Juan Díaz · `b2-2508` | [n13189873792](https://www.openstreetmap.org/node/13189873792) · variante | — |
| [#856](https://github.com/Rolilink/open-pty/issues/856) | Santa Clara | Juan Díaz · `b2-2509` | [n7782338700](https://www.openstreetmap.org/node/7782338700) | [w619191255](https://www.openstreetmap.org/way/619191255) · 28 m |
| [#857](https://github.com/Rolilink/open-pty/issues/857) | Santa Pera | Juan Díaz · `b2-2510` | Por ubicar | — |
| [#858](https://github.com/Rolilink/open-pty/issues/858) | Urbanización Altos de San Pedro | Juan Díaz · `b2-2511` | [gn12280290](https://www.geonames.org/12280290/) | — |
| [#859](https://github.com/Rolilink/open-pty/issues/859) | Urbanización Anayansi | Juan Díaz · `b2-2512` | [w1280081792](https://www.openstreetmap.org/way/1280081792) | [w179997638](https://www.openstreetmap.org/way/179997638) · 18 m |
| [#860](https://github.com/Rolilink/open-pty/issues/860) | Urbanización Balan | Juan Díaz · `b2-2513` | Por ubicar | — |
| [#861](https://github.com/Rolilink/open-pty/issues/861) | Urbanización Camino Real | Juan Díaz · `b2-2514` | Por ubicar | — |
| [#862](https://github.com/Rolilink/open-pty/issues/862) | Urbanización Colinas del Carmen | Juan Díaz · `b2-2515` | Por ubicar | — |
| [#863](https://github.com/Rolilink/open-pty/issues/863) | Urbanización El Chimborazo | Juan Díaz · `b2-2516` | Por ubicar | — |
| [#864](https://github.com/Rolilink/open-pty/issues/864) | Urbanización El Guayacán | Juan Díaz · `b2-2517` | Por ubicar | — |
| [#865](https://github.com/Rolilink/open-pty/issues/865) | Urbanización El Laurel | Juan Díaz · `b2-2518` | Por ubicar | — |
| [#866](https://github.com/Rolilink/open-pty/issues/866) | Urbanización El Milagro | Juan Díaz · `b2-2519` | Por ubicar | — |
| [#867](https://github.com/Rolilink/open-pty/issues/867) | Urbanización El Palmar | Juan Díaz · `b2-2520` | Por ubicar | — |
| [#868](https://github.com/Rolilink/open-pty/issues/868) | Urbanización El Trébol | Juan Díaz · `b2-2521` | [gn12280293](https://www.geonames.org/12280293/) | [w561660653](https://www.openstreetmap.org/way/561660653) · 56 m |
| [#869](https://github.com/Rolilink/open-pty/issues/869) | Urbanización Fanasa | Juan Díaz · `b2-2522` | Por ubicar | — |
| [#870](https://github.com/Rolilink/open-pty/issues/870) | Urbanización José Remón Cantera | Juan Díaz · `b2-2523` | Por ubicar | — |
| [#871](https://github.com/Rolilink/open-pty/issues/871) | Urbanización La Arboleda | Juan Díaz · `b2-2524` | Por ubicar | — |
| [#872](https://github.com/Rolilink/open-pty/issues/872) | Urbanización La Ponderosa | Juan Díaz · `b2-2525` | Por ubicar | — |
| [#873](https://github.com/Rolilink/open-pty/issues/873) | Urbanización Nueva California | Juan Díaz · `b2-2526` | [n13154299195](https://www.openstreetmap.org/node/13154299195) | [w81816510](https://www.openstreetmap.org/way/81816510) · 141 m |
| [#874](https://github.com/Rolilink/open-pty/issues/874) | Urbanización Nuevo Hipódromo | Juan Díaz · `b2-2527` | [n13189873767](https://www.openstreetmap.org/node/13189873767) | — |
| [#875](https://github.com/Rolilink/open-pty/issues/875) | Urbanización Pases | Juan Díaz · `b2-2528` | Por ubicar | — |
| [#876](https://github.com/Rolilink/open-pty/issues/876) | Urbanización Rosa Mística | Juan Díaz · `b2-2529` | Por ubicar | — |
| [#877](https://github.com/Rolilink/open-pty/issues/877) | Urbanización Santa Rela | Juan Díaz · `b2-2530` | Por ubicar | — |
| [#878](https://github.com/Rolilink/open-pty/issues/878) | Urbanización Toscana | Juan Díaz · `b2-2531` | Por ubicar | — |
| [#879](https://github.com/Rolilink/open-pty/issues/879) | Urbanización Villa Bonita | Juan Díaz · `b2-2532` | Por ubicar | — |
| [#880](https://github.com/Rolilink/open-pty/issues/880) | Urbanización Villa Serena | Juan Díaz · `b2-2533` | Por ubicar | — |
| [#881](https://github.com/Rolilink/open-pty/issues/881) | Villa Alegre | Juan Díaz · `b2-2534` | Por ubicar | — |
| [#882](https://github.com/Rolilink/open-pty/issues/882) | Villa Charlot | Juan Díaz · `b2-2535` | Por ubicar | — |
| [#883](https://github.com/Rolilink/open-pty/issues/883) | Villa del Sol | Juan Díaz · `b2-2536` | Por ubicar | — |
| [#884](https://github.com/Rolilink/open-pty/issues/884) | Villa Inés | Juan Díaz · `b2-2537` | Por ubicar | — |
| [#885](https://github.com/Rolilink/open-pty/issues/885) | Villa Loly | Juan Díaz · `b2-2538` | Por ubicar | — |
| [#886](https://github.com/Rolilink/open-pty/issues/886) | Villa Loyda | Juan Díaz · `b2-2539` | Por ubicar | — |
| [#887](https://github.com/Rolilink/open-pty/issues/887) | Villa Norma | Juan Díaz · `b2-2540` | Por ubicar | — |
| [#888](https://github.com/Rolilink/open-pty/issues/888) | Villa Olga | Juan Díaz · `b2-2543` | Por ubicar | — |
| [#889](https://github.com/Rolilink/open-pty/issues/889) | Villa Venus No.1 | Juan Díaz · `b2-2544` | Por ubicar | — |
| [#890](https://github.com/Rolilink/open-pty/issues/890) | Villa Venus No.2 | Juan Díaz · `b2-2545` | Por ubicar | — |
| [#891](https://github.com/Rolilink/open-pty/issues/891) | Barriada Costa Las Perlas | Costa del Este · `b2-2549` | Por ubicar | — |
| [#892](https://github.com/Rolilink/open-pty/issues/892) | Costa Azul | Costa del Este · `b2-2550` | [w386244840](https://www.openstreetmap.org/way/386244840) | [w619207109](https://www.openstreetmap.org/way/619207109) · 107 m |
| [#893](https://github.com/Rolilink/open-pty/issues/893) | Costa Bay | Costa del Este · `b2-2551` | [w386244839](https://www.openstreetmap.org/way/386244839) | — |
| [#894](https://github.com/Rolilink/open-pty/issues/894) | Costa Bella | Costa del Este · `b2-2552` | [w386244836](https://www.openstreetmap.org/way/386244836) | — |
| [#185](https://github.com/Rolilink/open-pty/issues/185) | Costa del Este (parte) | Costa del Este · `b2-2553` | [n635484936](https://www.openstreetmap.org/node/635484936) | — |
| [#895](https://github.com/Rolilink/open-pty/issues/895) | Costa Dorada | Costa del Este · `b2-2554` | [w386244837](https://www.openstreetmap.org/way/386244837) | [w29408199](https://www.openstreetmap.org/way/29408199) · 116 m |
| [#896](https://github.com/Rolilink/open-pty/issues/896) | Costa Serena | Costa del Este · `b2-2555` | [w386244835](https://www.openstreetmap.org/way/386244835) | — |
| [#897](https://github.com/Rolilink/open-pty/issues/897) | Residencial Antigua | Costa del Este · `b2-2556` | [w386095842](https://www.openstreetmap.org/way/386095842) | [w42185800](https://www.openstreetmap.org/way/42185800) · 102 m |
| [#898](https://github.com/Rolilink/open-pty/issues/898) | Residencial Balmoral | Costa del Este · `b2-2557` | [w1275091695](https://www.openstreetmap.org/way/1275091695) | [w619207125](https://www.openstreetmap.org/way/619207125) · 132 m |
| [#899](https://github.com/Rolilink/open-pty/issues/899) | Residencial Begonias | Costa del Este · `b2-2558` | [w386246148](https://www.openstreetmap.org/way/386246148) | — |
| [#900](https://github.com/Rolilink/open-pty/issues/900) | Residencial Camelia | Costa del Este · `b2-2559` | Por ubicar | — |
| [#901](https://github.com/Rolilink/open-pty/issues/901) | Residencial Las Palmeras del Este | Costa del Este · `b2-2560` | Por ubicar | — |
| [#902](https://github.com/Rolilink/open-pty/issues/902) | Residencial Magnolias | Costa del Este · `b2-2561` | [w386246146](https://www.openstreetmap.org/way/386246146) | — |
| [#903](https://github.com/Rolilink/open-pty/issues/903) | Residencial Puerta del Mar | Costa del Este · `b2-2562` | [w1275091698](https://www.openstreetmap.org/way/1275091698) | [w81107463](https://www.openstreetmap.org/way/81107463) · 78 m |
| [#904](https://github.com/Rolilink/open-pty/issues/904) | Residencial Verandas | Costa del Este · `b2-2563` | Por ubicar | — |
| [#905](https://github.com/Rolilink/open-pty/issues/905) | Royal Pacific | Costa del Este · `b2-2564` | [w386246143](https://www.openstreetmap.org/way/386246143) | [w619207124](https://www.openstreetmap.org/way/619207124) · 103 m |
| [#906](https://github.com/Rolilink/open-pty/issues/906) | Toscana del Este | Costa del Este · `b2-2565` | [w1278678523](https://www.openstreetmap.org/way/1278678523) | [w619207128](https://www.openstreetmap.org/way/619207128) · 172 m |
| [#907](https://github.com/Rolilink/open-pty/issues/907) | Villas del Mar | Costa del Este · `b2-2566` | Por ubicar | — |
| [#908](https://github.com/Rolilink/open-pty/issues/908) | Fairway Estates | Urbanización Santa María · `b2-2570` | Por ubicar | — |
| [#909](https://github.com/Rolilink/open-pty/issues/909) | Island Estates | Urbanización Santa María · `b2-2571` | [w1286840095](https://www.openstreetmap.org/way/1286840095) | — |
| [#910](https://github.com/Rolilink/open-pty/issues/910) | Lake View | Urbanización Santa María · `b2-2572` | Por ubicar | — |
| [#911](https://github.com/Rolilink/open-pty/issues/911) | Santa María | Urbanización Santa María · `b2-2573` | Por ubicar | — |
| [#912](https://github.com/Rolilink/open-pty/issues/912) | Santa María Court | Urbanización Santa María · `b2-2574` | Por ubicar | — |
| [#913](https://github.com/Rolilink/open-pty/issues/913) | The Crescent | Urbanización Santa María · `b2-2575` | [w1021143967](https://www.openstreetmap.org/way/1021143967) | [w180575181](https://www.openstreetmap.org/way/180575181) · 205 m |
| [#914](https://github.com/Rolilink/open-pty/issues/914) | The Grove | Urbanización Santa María · `b2-2576` | [w1279482828](https://www.openstreetmap.org/way/1279482828) · variante | — |
| [#915](https://github.com/Rolilink/open-pty/issues/915) | The Reserve | Urbanización Santa María · `b2-2577` | Por ubicar | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 3,605 | `height` 68 · `levels` 2,836 · `facade` 0 · `roof` 396 · `roof_detail` 1 · `prior_refs` 26 · `partial_view` 3 |
| Volúmenes parciales | `part` | 109 | `height` 2 · `levels` 99 · `facade` 0 · `roof` 25 |
| Vías | `road` | 2,658 | `width` 0 · `paving` 483 · `lanes` 117 · `pedestrian` 6 · `pedestrian_width` 0 · `bicycle` 1 · `lighting` 0 · `directions` 830 · `width_paving_lanes` 0 · `none` 2,122 · `held_view` 3 · `partial_view` 21 |
| Ramales | `ramp` | 97 | `width` 0 · `paving` 53 · `lanes` 14 · `directions` 82 · `vertical` 4 |
| Recorridos a pie | `walk` | 355 | `width` 0 · `paving` 33 · `accessible` 0 · `lighting` 0 |
| Escaleras | `stairs` | 32 | `width` 0 · `accessible` 0 · `paving` 1 · `protection` 0 · `vertical` 6 |
| Bicicletas | `cycle` | 1 | `width` 0 · `paving` 0 · `directions` 0 · `lighting` 0 |
| Puentes | `bridge` | 57 | `vertical` 57 · `width` 0 · `lighting` 0 · `protection` 0 |
| Túneles | `tunnel` | 36 | `vertical` 36 · `width` 2 · `lighting` 0 |
| Cruces | `crossing` | 181 | `crossing` 148 · `signal` 8 · `accessible` 0 · `lighting` 0 |
| Señales luminosas | `signal` | 14 | `signal` 14 · `accessible` 0 · `lighting` 0 |
| Transporte público | `transit` | 82 | `transport` 68 · `accessible` 1 · `lighting` 7 · `partial_view` 1 |
| Parques y deporte | `park-sport` | 463 | `park` 463 · `accessible` 1 · `lighting` 2 · `held_view` 1 |
| Vegetación | `vegetation` | 274 | `green` 116 · `trees` 1 |
| Red hídrica | `water` | 147 | `drain` 105 · `width` 7 · `vertical` 36 |
| Industria | `industry` | 180 | `roof` 1 · `height` 16 · `levels` 35 · `construction` 3 · `prior_refs` 1 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 157 unidades con posibles cubiertas, 104 que requieren un recorrido de borde, 34 para revisar el uso de suelo y 40 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
