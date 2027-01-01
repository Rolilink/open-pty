[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#133](https://github.com/Rolilink/open-pty/issues/133) → [#143](https://github.com/Rolilink/open-pty/issues/143)

# Betania

Panamá · [r11385188](https://www.openstreetmap.org/relation/11385188) v19 · 34 barrios urbanos y 0 lugares adicionales · 24 de 34 con pista de ubicación

[15,188 puntos](objects.csv) · [178 manzanas](blocks.csv) · [3,235 trazas](streets.csv) · [59 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#143`. En el archivo descomprimido entra en `areas/133/143/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Betania](../maps/districts/143.webp)

Según el INEC hay 15,478 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 9,440 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Start around El Dorado, Dos Mares and the Transístmica approaches. Trace mall entrances, ramps and service courts. Check shared streets toward Condado del Rey.

### Secuencia

Start with the Calle 74 O road and stream topology, then refine Edison Plaza's visible frontage against its existing quick model. Keep El Dorado a separate landmark under its asset hold and use ordinary retail as context. Retain Los Guayacanes as mapped woodland, with access and drainage unresolved. Keep estimated terrain separate from deck and channel elevations, and confirm dated observations before detailed modeling.

### Revisión independiente

The Calle 74 O plan supports a bridge over a stream, while 48–50 mainly show the eastern junction. Frame 45 also leaves the overhead structure unidentified. Check the Edison footbridge landings independently of the road deck and exclude foot=no w1294592952 from walking routes.

### A pie de calle

Treat edge barriers by setting. Camino Real has a fence opposite shaded properties. Transístmica has an overhead deck and wall. Avenida 75 E has an older downhill view with a doubtful modern match. Keep treatments at matched stations. Check current gate lines, grade breaks, drainage and crossing continuity on foot.

### Límites y casos especiales

The south edge gains two opposing views of a railed incline. The listed distance to w179859651 belongs to the CENTRO01 point. The service way lies north of this frontage.

### Primeras tareas verificables

- [ ] Audit Edison-area pedestrian access. Verify whether the tagged steps connect to the layer-1 footbridge and trace both landings to mapped footways. The walking graph must exclude the foot=no primary carriageway, with any missing landing connection held. [w1257914395](https://www.openstreetmap.org/way/1257914395) · [w1257914396](https://www.openstreetmap.org/way/1257914396) · [w1294592952](https://www.openstreetmap.org/way/1294592952)
- [ ] Check the marked uncontrolled crossing on the 12 de Octubre approach. Trace both curb endpoints into the surface walking network. Treat the subway stop-position node as rail and require a mapped entrance before claiming a station connection. [n10879641637](https://www.openstreetmap.org/node/10879641637) · [n2618155177](https://www.openstreetmap.org/node/2618155177)
- [ ] Review Avenida 18 B Norte as a two-way asphalt residential street. Preserve tagged foot and bicycle access and two lanes. Verify both curb edges before adding sidewalks, and omit a dedicated cycleway under cycleway=no. [w123543019](https://www.openstreetmap.org/way/123543019)
- [ ] Audit the Río Curundú culvert below Avenida Miguel A. Brostella. Check buried stream continuity at the plan intersection and verify both portals before detailing. Keep the roadway continuous and hold invert and cover depths pending separate evidence. [w1072474793](https://www.openstreetmap.org/way/1072474793) · [w788601014](https://www.openstreetmap.org/way/788601014)

### Continuidad entre equipos

- **Interchange spanning teams** · 17 · `CR1053790220` · [#143](https://github.com/Rolilink/open-pty/issues/143), [#144](https://github.com/Rolilink/open-pty/issues/144). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Adjacent structures** · 2 · `Fw581774546-w581774547` · [#143](https://github.com/Rolilink/open-pty/issues/143), [#144](https://github.com/Rolilink/open-pty/issues/144). Confirm linked parts, base volumes and actual party walls. A narrow gap does not imply a walkway. Preserve the original geometry until the relationship is verified.
- **Change of work area along the same way** · 81 · `Sw1053790220-3` · [#143](https://github.com/Rolilink/open-pty/issues/143), [#144](https://github.com/Rolilink/open-pty/issues/144). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 144 · `Tn2618155177` · [#143](https://github.com/Rolilink/open-pty/issues/143), [#144](https://github.com/Rolilink/open-pty/issues/144). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 105 · `J10873535972` · [#143](https://github.com/Rolilink/open-pty/issues/143), [#144](https://github.com/Rolilink/open-pty/issues/144). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 65 · `LX00193` · [#143](https://github.com/Rolilink/open-pty/issues/143), [#144](https://github.com/Rolilink/open-pty/issues/144). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J10873535972
~~~

## Parques y vegetación

Hay 37 entradas municipales de 2022 para este corregimiento. La comparación se hizo por nombre. Revisa la fecha, accesos y límites en fuentes actuales. Las jornadas de plantación orientan la selección de especies. Confirma el estado actual de cada ejemplar por separado.

[Inventario de parques y jornadas de plantación](GREEN.md) · [Dirección de Gestión Ambiental](https://www.datosabiertos.gob.pa/dataset/alcaldia-de-panama-mupa-direccion-de-gestion-ambiental) · CC0

~~~sh
python3 field.py park 143 --all
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#697](https://github.com/Rolilink/open-pty/issues/697) | Altos de Betania | Betania · `b2-2248` | [n13366121661](https://www.openstreetmap.org/node/13366121661) | [w553633912](https://www.openstreetmap.org/way/553633912) · 133 m |
| [#698](https://github.com/Rolilink/open-pty/issues/698) | Altos de Correza | Betania · `b2-2249` | [n13366121660](https://www.openstreetmap.org/node/13366121660) | [w179860780](https://www.openstreetmap.org/way/179860780) · 46 m |
| [#699](https://github.com/Rolilink/open-pty/issues/699) | Betania | Betania · `b2-2250` | [n13164319738](https://www.openstreetmap.org/node/13164319738) | [w701409316](https://www.openstreetmap.org/way/701409316) · 67 m |
| [#700](https://github.com/Rolilink/open-pty/issues/700) | Club X | Betania · `b2-2251` | Por ubicar | — |
| [#701](https://github.com/Rolilink/open-pty/issues/701) | Corona Gardens | Betania · `b2-2252` | [w1285675081](https://www.openstreetmap.org/way/1285675081) | [w556836450](https://www.openstreetmap.org/way/556836450) · 116 m |
| [#702](https://github.com/Rolilink/open-pty/issues/702) | El Dorado | Betania · `b2-2253` | [n13366121664](https://www.openstreetmap.org/node/13366121664) | [w556841059](https://www.openstreetmap.org/way/556841059) · 63 m |
| [#703](https://github.com/Rolilink/open-pty/issues/703) | El Ingenio | Betania · `b2-2254` | [n13366121659](https://www.openstreetmap.org/node/13366121659) | [w553633924](https://www.openstreetmap.org/way/553633924) · 14 m |
| [#704](https://github.com/Rolilink/open-pty/issues/704) | La Gloria | Betania · `b2-2255` | [n13366121662](https://www.openstreetmap.org/node/13366121662) | [w556833290](https://www.openstreetmap.org/way/556833290) · 36 m |
| [#705](https://github.com/Rolilink/open-pty/issues/705) | Los Ángeles | Betania · `b2-2256` | [n12209335913](https://www.openstreetmap.org/node/12209335913) | [w179864689](https://www.openstreetmap.org/way/179864689) · 54 m |
| [#706](https://github.com/Rolilink/open-pty/issues/706) | Pribanco | Betania · `b2-2257` | Por ubicar | — |
| [#707](https://github.com/Rolilink/open-pty/issues/707) | Urbanización Industrial | Betania · `b2-2258` | Por ubicar | — |
| [#708](https://github.com/Rolilink/open-pty/issues/708) | Dos Mares | Dos Mares · `b2-2261` | [w1433472443](https://www.openstreetmap.org/way/1433472443) | — |
| [#709](https://github.com/Rolilink/open-pty/issues/709) | La Alameda | Dos Mares · `b2-2262` | [w1433472444](https://www.openstreetmap.org/way/1433472444) | — |
| [#710](https://github.com/Rolilink/open-pty/issues/710) | La Locería (parte) | Dos Mares · `b2-2263` | [w1348010274](https://www.openstreetmap.org/way/1348010274) | [w42935686](https://www.openstreetmap.org/way/42935686) · 83 m |
| [#711](https://github.com/Rolilink/open-pty/issues/711) | Urbanización Las Mercedes | Dos Mares · `b2-2264` | Por ubicar | — |
| [#712](https://github.com/Rolilink/open-pty/issues/712) | Villa Soberanía | Dos Mares · `b2-2265` | [w1434236256](https://www.openstreetmap.org/way/1434236256) | [w619847427](https://www.openstreetmap.org/way/619847427) · 105 m |
| [#713](https://github.com/Rolilink/open-pty/issues/713) | Edison Park | Edison Park · `b2-2269` | [n11103010373](https://www.openstreetmap.org/node/11103010373) | [w559496945](https://www.openstreetmap.org/way/559496945) · 97 m |
| [#714](https://github.com/Rolilink/open-pty/issues/714) | Altos de Miraflores | Miraflores · `b2-2273` | Por ubicar | — |
| [#715](https://github.com/Rolilink/open-pty/issues/715) | Colinas de Miraflores | Miraflores · `b2-2274` | [n13366121663](https://www.openstreetmap.org/node/13366121663) | [w179860765](https://www.openstreetmap.org/way/179860765) · 75 m |
| [#716](https://github.com/Rolilink/open-pty/issues/716) | El Milagro | Miraflores · `b2-2275` | Por ubicar | — |
| [#717](https://github.com/Rolilink/open-pty/issues/717) | Los Libertadores | Miraflores · `b2-2276` | [w1320116650](https://www.openstreetmap.org/way/1320116650) | [w556847744](https://www.openstreetmap.org/way/556847744) · 41 m |
| [#718](https://github.com/Rolilink/open-pty/issues/718) | Miraflores | Miraflores · `b2-2277` | [n13366121657](https://www.openstreetmap.org/node/13366121657) | [w556847715](https://www.openstreetmap.org/way/556847715) · 137 m |
| [#719](https://github.com/Rolilink/open-pty/issues/719) | San Antonio | Miraflores · `b2-2278` | Por ubicar | — |
| [#720](https://github.com/Rolilink/open-pty/issues/720) | Urbanización Colonial | Miraflores · `b2-2279` | Por ubicar | — |
| [#721](https://github.com/Rolilink/open-pty/issues/721) | Nuevo Paraíso | Santa María · `b2-2283` | [n13366121650](https://www.openstreetmap.org/node/13366121650) | [w556847747](https://www.openstreetmap.org/way/556847747) · 74 m |
| [#722](https://github.com/Rolilink/open-pty/issues/722) | Santa María | Santa María · `b2-2284` | [n13173510292](https://www.openstreetmap.org/node/13173510292) | [w618630457](https://www.openstreetmap.org/way/618630457) · 3 m |
| [#723](https://github.com/Rolilink/open-pty/issues/723) | Villa Cáceres | Santa María · `b2-2285` | [n13189910275](https://www.openstreetmap.org/node/13189910275) | [w179859670](https://www.openstreetmap.org/way/179859670) · 106 m |
| [#724](https://github.com/Rolilink/open-pty/issues/724) | Condado del Rey (parte) | Urbanización Condado del Rey · `b2-2289` | [w179862651](https://www.openstreetmap.org/way/179862651) | — |
| [#725](https://github.com/Rolilink/open-pty/issues/725) | Linda Vista (parte) | Urbanización Condado del Rey · `b2-2290` | [w152586998](https://www.openstreetmap.org/way/152586998) | [w620975417](https://www.openstreetmap.org/way/620975417) · 47 m |
| [#726](https://github.com/Rolilink/open-pty/issues/726) | Residencial Sara Sotillo | Urbanización Condado del Rey · `b2-2291` | [n13235483043](https://www.openstreetmap.org/node/13235483043) | — |
| [#727](https://github.com/Rolilink/open-pty/issues/727) | San José (parte) | Urbanización Condado del Rey · `b2-2292` | Por ubicar | — |
| [#728](https://github.com/Rolilink/open-pty/issues/728) | Altos del Chase | Villa de Las Fuentes · `b2-2296` | [n13182384861](https://www.openstreetmap.org/node/13182384861) | [w561369925](https://www.openstreetmap.org/way/561369925) · 120 m |
| [#729](https://github.com/Rolilink/open-pty/issues/729) | Villa de Las Fuentes | Villa de Las Fuentes · `b2-2297` | [gn12245973](https://www.geonames.org/12245973/) | [w179860792](https://www.openstreetmap.org/way/179860792) · 1 m |
| [#730](https://github.com/Rolilink/open-pty/issues/730) | Villa de Las Fuentes No.2 | Villa de Las Fuentes · `b2-2298` | Por ubicar | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 9,440 | `height` 55 · `levels` 9,177 · `facade` 0 · `roof` 30 · `roof_detail` 1 · `prior_refs` 53 · `partial_view` 1 · `held_view` 1 |
| Volúmenes parciales | `part` | 365 | `height` 2 · `levels` 346 · `facade` 5 · `roof` 27 |
| Vías | `road` | 1,516 | `width` 0 · `paving` 461 · `lanes` 129 · `pedestrian` 11 · `pedestrian_width` 0 · `bicycle` 20 · `lighting` 9 · `directions` 445 · `width_paving_lanes` 0 · `none` 1,043 · `held_view` 5 · `partial_view` 19 |
| Ramales | `ramp` | 64 | `width` 0 · `paving` 41 · `lanes` 31 · `directions` 64 · `vertical` 2 |
| Recorridos a pie | `walk` | 269 | `width` 0 · `paving` 21 · `accessible` 0 · `lighting` 0 |
| Escaleras | `stairs` | 12 | `width` 0 · `accessible` 0 · `paving` 0 · `protection` 0 · `vertical` 1 |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 36 | `vertical` 36 · `width` 0 · `lighting` 0 · `protection` 0 · `held_view` 1 |
| Túneles | `tunnel` | 15 | `vertical` 15 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 221 | `crossing` 218 · `signal` 3 · `accessible` 4 · `lighting` 0 |
| Señales luminosas | `signal` | 26 | `signal` 26 · `accessible` 0 · `lighting` 0 |
| Transporte público | `transit` | 45 | `transport` 34 · `accessible` 0 · `lighting` 2 |
| Parques y deporte | `park-sport` | 226 | `park` 226 · `accessible` 0 · `lighting` 9 · `partial_view` 1 |
| Vegetación | `vegetation` | 315 | `green` 154 · `trees` 0 · `partial_view` 1 |
| Red hídrica | `water` | 29 | `drain` 28 · `width` 0 · `vertical` 10 |
| Industria | `industry` | 206 | `roof` 0 · `height` 8 · `levels` 98 · `construction` 4 · `prior_refs` 1 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 39 unidades con posibles cubiertas, 29 que requieren un recorrido de borde, 12 para revisar el uso de suelo y 98 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
