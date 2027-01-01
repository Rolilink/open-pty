[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#137](https://github.com/Rolilink/open-pty/issues/137) → [#162](https://github.com/Rolilink/open-pty/issues/162)

# Amelia Denis de Icaza

San Miguelito · [r11482516](https://www.openstreetmap.org/relation/11482516) v10 · 30 barrios urbanos y 0 lugares adicionales · 11 de 30 con pista de ubicación

[4,294 puntos](objects.csv) · [55 manzanas](blocks.csv) · [1,215 trazas](streets.csv) · [26 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#162`. En el archivo descomprimido entra en `areas/137/162/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Amelia Denis de Icaza](../maps/districts/162.webp)

Según el INEC hay 8,882 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 2,548 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Review Pan de Azúcar, Los Andes No. 1, Condado del Rey and Limajo. Check the existing street pass before touching high-rises, hillside stairs or bridge landings.

### Secuencia

Start with the existing Pan de Azúcar street pass. Trace the covered rail corridor, outer lanes and mapped approaches before checking crossings and drainage conflicts. Use the panel for the elevated silhouette and street relationships, and keep the station asset hold in force. Retain the mall footprint and recreation boundary from OSM. Use pinned terrain for context and leave deck elevations and unverified access unresolved.

### Revisión independiente

Frames 0–2 establish an elevated rail corridor. The ray in frame 3 crosses station infrastructure before reaching the mall. Neither that alignment nor the shared stream and road node on w1165967171 and w179876668 establishes a traversable connection.

### A pie de calle

Distinguish the curb from the walking surface at these three stations. Santa Bárbara has a planted corner, Calle Principal has unlike frontages on opposite sides, and Transístmica has a median and transit infrastructure whose roadside assignment needs checking. Use shade, planting and utility poles only where seen. Check both ends of sidewalk gaps, crossing approaches and drainage outlets before connecting anything. The district inventory of bridges, crossings and culverts supplies leads for those checks.

### Límites y casos especiales

The new angles reveal a possible east frontage west of the tracks. Its footprint match and any link to Pan de Azúcar remain on hold.

### Primeras tareas verificables

- [ ] Audit the two uncontrolled crossings in cell 7,-61. Trace each to mapped approaches on both sides and log any missing connection. Preserve the kerb and tactile paving tags without assigning kerb heights, ramp geometry or wheelchair continuity. [n5709081772](https://www.openstreetmap.org/node/5709081772) · [n5718614359](https://www.openstreetmap.org/node/5718614359)
- [ ] Check the two same-named Vereda del Lago segments at their mapped endpoints. Verify the residential way retains its explicit foot, bicycle and motor vehicle permissions despite its general access tag. Verify the tagged one-metre steps exclude bicycles and motor vehicles, and keep any unproven join unresolved. [w179875683](https://www.openstreetmap.org/way/179875683) · [w1287236981](https://www.openstreetmap.org/way/1287236981)
- [ ] Audit the three station-area stream and road conflicts. Record the shared node and the unresolved plan intersection separately from the tagged layer -1 culvert. Verify that the street graph gains no connection to the stream and that each road-water relationship is documented or held. Keep culvert invert and road grade unresolved. [w1165967171](https://www.openstreetmap.org/way/1165967171) · [w179876668](https://www.openstreetmap.org/way/179876668) · [w179876675](https://www.openstreetmap.org/way/179876675) · [w1165967170](https://www.openstreetmap.org/way/1165967170) · [w620980959](https://www.openstreetmap.org/way/620980959)
- [ ] Check both residential bridge approaches against the pinned terrain and river alignment. Require continuity at both deck ties and a separate channel beneath in section. Flag unsupported landing grades and deck clearance for an oblique view from below. [w1170403778](https://www.openstreetmap.org/way/1170403778) · [w692009218](https://www.openstreetmap.org/way/692009218)

### Continuidad entre equipos

- **Interchange spanning teams** · 3 · `CR1124437812` · [#150](https://github.com/Rolilink/open-pty/issues/150), [#162](https://github.com/Rolilink/open-pty/issues/162). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Adjacent structures** · 2 · `Fw1292976486-w1293331700` · [#162](https://github.com/Rolilink/open-pty/issues/162), [#169](https://github.com/Rolilink/open-pty/issues/169). Confirm linked parts, base volumes and actual party walls. A narrow gap does not imply a walkway. Preserve the original geometry until the relationship is verified.
- **Change of work area along the same way** · 94 · `Sw1124435157-14` · [#162](https://github.com/Rolilink/open-pty/issues/162), [#169](https://github.com/Rolilink/open-pty/issues/169). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 159 · `Tn3840098589` · [#162](https://github.com/Rolilink/open-pty/issues/162), [#166](https://github.com/Rolilink/open-pty/issues/166). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 122 · `J10282375287` · [#162](https://github.com/Rolilink/open-pty/issues/162), [#169](https://github.com/Rolilink/open-pty/issues/169). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 49 · `LX00409` · [#162](https://github.com/Rolilink/open-pty/issues/162), [#169](https://github.com/Rolilink/open-pty/issues/169). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J10282375287
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#190](https://github.com/Rolilink/open-pty/issues/190) | Altos del Cristo (parte) | Pan de Azúcar · `b2-3448` | Por ubicar | — |
| [#191](https://github.com/Rolilink/open-pty/issues/191) | Barriada Fátima | Pan de Azúcar · `b2-3449` | Por ubicar | — |
| [#192](https://github.com/Rolilink/open-pty/issues/192) | Gelabert o El Martillo (parte) | Pan de Azúcar · `b2-3450` | Por ubicar | — |
| [#193](https://github.com/Rolilink/open-pty/issues/193) | La Parusía (parte) | Pan de Azúcar · `b2-3451` | Por ubicar | — |
| [#194](https://github.com/Rolilink/open-pty/issues/194) | Nuevo Veranillo (parte) | Pan de Azúcar · `b2-3452` | Por ubicar | — |
| [#181](https://github.com/Rolilink/open-pty/issues/181) | Pan de Azúcar | Pan de Azúcar · `b2-3453` | [n7795092448](https://www.openstreetmap.org/node/7795092448) | [w620980711](https://www.openstreetmap.org/way/620980711) · 95 m |
| [#195](https://github.com/Rolilink/open-pty/issues/195) | San José (parte) | Pan de Azúcar · `b2-3454` | Por ubicar | — |
| [#196](https://github.com/Rolilink/open-pty/issues/196) | Altos de Panamá | Altos de Panamá · `b2-3458` | Por ubicar | — |
| [#197](https://github.com/Rolilink/open-pty/issues/197) | Castilla de Oro | Altos de Panamá · `b2-3459` | Por ubicar | — |
| [#198](https://github.com/Rolilink/open-pty/issues/198) | Colinas de Santa Bárbara | Altos de Panamá · `b2-3460` | [w1272571410](https://www.openstreetmap.org/way/1272571410) | [w620967011](https://www.openstreetmap.org/way/620967011) · 156 m |
| [#199](https://github.com/Rolilink/open-pty/issues/199) | Urbanización Fuente del Fresno | Altos de Panamá · `b2-3461` | Por ubicar | — |
| [#200](https://github.com/Rolilink/open-pty/issues/200) | Altos de Santa Maria | Altos de Santamaría · `b2-3464` | Por ubicar | — |
| [#201](https://github.com/Rolilink/open-pty/issues/201) | Brisas de Santa María | Altos de Santamaría · `b2-3465` | Por ubicar | — |
| [#202](https://github.com/Rolilink/open-pty/issues/202) | Mirador Altos de Santa María | Altos de Santamaría · `b2-3466` | Por ubicar | — |
| [#203](https://github.com/Rolilink/open-pty/issues/203) | Residencial Bariloche | Altos de Santamaría · `b2-3467` | [w600850731](https://www.openstreetmap.org/way/600850731) | — |
| [#204](https://github.com/Rolilink/open-pty/issues/204) | Urbanización Las Colinas | Altos de Santamaría · `b2-3468` | Por ubicar | — |
| [#205](https://github.com/Rolilink/open-pty/issues/205) | Urbanización San Gabriel | Altos de Santamaría · `b2-3469` | Por ubicar | — |
| [#206](https://github.com/Rolilink/open-pty/issues/206) | Los Andes No.1 | Los Andes No.1 · `b2-3473` | [n11940540767](https://www.openstreetmap.org/node/11940540767) | — |
| [#207](https://github.com/Rolilink/open-pty/issues/207) | Nueve de Enero | Los Andes No.1 · `b2-3474` | Por ubicar | — |
| [#208](https://github.com/Rolilink/open-pty/issues/208) | Condado del Rey (parte) | Urbanización Condado del Rey · `b2-3478` | [w1433696695](https://www.openstreetmap.org/way/1433696695) | — |
| [#209](https://github.com/Rolilink/open-pty/issues/209) | Linda Vista (parte) | Urbanización Condado del Rey · `b2-3479` | [n13235483042](https://www.openstreetmap.org/node/13235483042) | [w620975211](https://www.openstreetmap.org/way/620975211) · 39 m |
| [#210](https://github.com/Rolilink/open-pty/issues/210) | Altos del Country (parte) | Urbanización Limajo · `b2-3483` | [w1348309803](https://www.openstreetmap.org/way/1348309803) | [w179875722](https://www.openstreetmap.org/way/179875722) · 195 m |
| [#211](https://github.com/Rolilink/open-pty/issues/211) | Bosques de Las Cibeles (parte) | Urbanización Limajo · `b2-3484` | Por ubicar | — |
| [#212](https://github.com/Rolilink/open-pty/issues/212) | Brisas de Vizcaya (parte) | Urbanización Limajo · `b2-3485` | Por ubicar | — |
| [#213](https://github.com/Rolilink/open-pty/issues/213) | Colinas de Cibeles | Urbanización Limajo · `b2-3486` | Por ubicar | — |
| [#214](https://github.com/Rolilink/open-pty/issues/214) | Urbanización Limajo (parte) | Urbanización Limajo · `b2-3487` | [w600850735](https://www.openstreetmap.org/way/600850735) | [w1228886933](https://www.openstreetmap.org/way/1228886933) · 135 m |
| [#215](https://github.com/Rolilink/open-pty/issues/215) | Villas de Vizcaya | Urbanización Limajo · `b2-3488` | [w600850732](https://www.openstreetmap.org/way/600850732) | [w620969871](https://www.openstreetmap.org/way/620969871) · 36 m |
| [#216](https://github.com/Rolilink/open-pty/issues/216) | Vista Magna | Urbanización Limajo · `b2-3489` | [w1432445355](https://www.openstreetmap.org/way/1432445355) | [w620969876](https://www.openstreetmap.org/way/620969876) · 45 m |
| [#217](https://github.com/Rolilink/open-pty/issues/217) | P.H. 4 Horizontes | Horizontes · `b2-3493` | [w1272825933](https://www.openstreetmap.org/way/1272825933) | — |
| [#218](https://github.com/Rolilink/open-pty/issues/218) | Residencial Horizontes I (parte) | Horizontes · `b2-3494` | Por ubicar | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 2,548 | `height` 0 · `levels` 1,984 · `facade` 0 · `roof` 253 · `roof_detail` 162 · `prior_refs` 5 · `partial_view` 1 · `held_view` 1 |
| Volúmenes parciales | `part` | 26 | `height` 0 · `levels` 19 · `facade` 0 · `roof` 17 |
| Vías | `road` | 480 | `width` 0 · `paving` 94 · `lanes` 43 · `pedestrian` 0 · `pedestrian_width` 0 · `bicycle` 4 · `lighting` 0 · `directions` 58 · `width_paving_lanes` 0 · `none` 381 · `held_view` 1 · `partial_view` 9 |
| Ramales | `ramp` | 0 | Sin registros |
| Recorridos a pie | `walk` | 310 | `width` 8 · `paving` 31 · `accessible` 1 · `lighting` 4 |
| Escaleras | `stairs` | 32 | `width` 5 · `accessible` 1 · `paving` 9 · `protection` 0 · `vertical` 2 |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 32 | `vertical` 32 · `width` 0 · `lighting` 0 · `protection` 0 |
| Túneles | `tunnel` | 24 | `vertical` 24 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 43 | `crossing` 40 · `signal` 2 · `accessible` 2 · `lighting` 0 |
| Señales luminosas | `signal` | 4 | `signal` 4 · `accessible` 0 · `lighting` 0 |
| Transporte público | `transit` | 21 | `transport` 14 · `accessible` 1 · `lighting` 0 · `partial_view` 1 |
| Parques y deporte | `park-sport` | 94 | `park` 94 · `accessible` 0 · `lighting` 2 |
| Vegetación | `vegetation` | 113 | `green` 86 · `trees` 1 |
| Red hídrica | `water` | 49 | `drain` 47 · `width` 0 · `vertical` 23 |
| Industria | `industry` | 19 | `roof` 0 · `height` 0 · `levels` 0 · `construction` 0 · `prior_refs` 1 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 32 unidades con posibles cubiertas, 2 que requieren un recorrido de borde, 6 para revisar el uso de suelo y 15 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
