[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#137](https://github.com/Rolilink/open-pty/issues/137) → [#170](https://github.com/Rolilink/open-pty/issues/170)

# Rufina Alfaro

San Miguelito · [r11483091](https://www.openstreetmap.org/relation/11483091) v5 · 32 barrios urbanos y 0 lugares adicionales · 5 de 32 con pista de ubicación

[5,362 puntos](objects.csv) · [297 manzanas](blocks.csv) · [1,665 trazas](streets.csv) · [24 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#170`. En el archivo descomprimido entra en `areas/137/170/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Rufina Alfaro](../maps/districts/170.webp)

Según el INEC hay 12,740 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 2,785 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Review Brisas del Golf, Cerro Viento and San Antonio. Check mall access, Metro crossings and how the residential streets rise behind Domingo Díaz.

### Secuencia

For epic #137, establish pedestrian routes and grade breaks along Domingo Díaz first, then fit Metromall's parking-side frontage and San Antonio's elevated station against their separate approaches. Check the park's shaded street edge before assigning entrances. Keep Corredor Norte's paired decks and drainage separate from estimated ground. Use the panel for private comparison and hold dimensions, inaccessible links and ambiguous photo matches.

### Revisión independiente

Frames 55–57 show parking-side elevations and leave the southern Metro approach unresolved. Cerro Viento n6416933278 is a stop position. At Corredor Norte, the culvert checks in cell (42, -98) concern different ways from the spans in 64–66.

### A pie de calle

Keep edge treatments specific to these reaches. Use walled residential drive openings near the Espave corner, a hard forecourt beside the divided Ameglio approach and planted separation on the Zárate corridor. Trace each sidepath, crossing, bus platform and ramp independently. Get same-side close views for curb height, runoff and path continuity before extending any treatment beyond the sample.

### Primeras tareas verificables

- [ ] Audit the Calle 26 and Calle Alfaro crossing candidate. Confirm the host way by node membership and trace separate sidewalks and curb transitions on both sides. Accept a continuous route only when each endpoint and every crossing are evidenced. [n11705049398](https://www.openstreetmap.org/node/11705049398) · [w1370702606](https://www.openstreetmap.org/way/1370702606) · [w1370702611](https://www.openstreetmap.org/way/1370702611)
- [ ] Audit Cerro de Viento's residential grade and access. Preserve private general access, explicit motor and bicycle permissions, and foot use of separate sidepaths. Check the road profile and both sidewalk profiles independently against sampled terrain, flagging roof or canopy returns and any unresolved sidewalk ends. [w1259136035](https://www.openstreetmap.org/way/1259136035)
- [ ] Check the layer-minus-one stream culvert against both Corredor Norte carriageways at the flagged plan intersections. Require upstream and downstream continuity with zero road-to-water graph joins. Hold invert and cover depths until verified. [w1266306546](https://www.openstreetmap.org/way/1266306546) · [w193406161](https://www.openstreetmap.org/way/193406161) · [w385055125](https://www.openstreetmap.org/way/385055125)
- [ ] Audit Cerro Viento to Metromall pedestrian connectivity. Start from a confirmed station exit because the rail node is a stop position. Require each sidewalk, crossing, parking-edge transition and mall threshold to connect explicitly, with every grade change or gap flagged. [n6416933278](https://www.openstreetmap.org/node/6416933278) · [w315474695](https://www.openstreetmap.org/way/315474695)

### Continuidad entre equipos

- **Interchange spanning teams** · 9 · `CR1119412507` · [#164](https://github.com/Rolilink/open-pty/issues/164), [#170](https://github.com/Rolilink/open-pty/issues/170). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Adjacent structures** · 4 · `Fw1325427813-w1325427815` · [#153](https://github.com/Rolilink/open-pty/issues/153), [#170](https://github.com/Rolilink/open-pty/issues/170). Confirm linked parts, base volumes and actual party walls. A narrow gap does not imply a walkway. Preserve the original geometry until the relationship is verified.
- **Change of work area along the same way** · 49 · `Sw1011246509-3` · [#167](https://github.com/Rolilink/open-pty/issues/167), [#170](https://github.com/Rolilink/open-pty/issues/170). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 70 · `Tr14477961` · [#167](https://github.com/Rolilink/open-pty/issues/167), [#170](https://github.com/Rolilink/open-pty/issues/170). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 49 · `J11704635760` · [#164](https://github.com/Rolilink/open-pty/issues/164), [#170](https://github.com/Rolilink/open-pty/issues/170). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 41 · `LX00385` · [#164](https://github.com/Rolilink/open-pty/issues/164), [#170](https://github.com/Rolilink/open-pty/issues/170). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J11704635760
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#396](https://github.com/Rolilink/open-pty/issues/396) | Altos de Las Praderas de San Antonio | Ciudad Jardín San Antonio · `b2-3799` | [gn12280286](https://www.geonames.org/12280286/) | [w179896835](https://www.openstreetmap.org/way/179896835) · 4 m |
| [#397](https://github.com/Rolilink/open-pty/issues/397) | Camino Real de San Antonio | Ciudad Jardín San Antonio · `b2-3800` | Por ubicar | — |
| [#398](https://github.com/Rolilink/open-pty/issues/398) | Ciudad Jardin San Antonio | Ciudad Jardín San Antonio · `b2-3801` | Por ubicar | — |
| [#399](https://github.com/Rolilink/open-pty/issues/399) | Urbanización Boulevard San Antonio | Ciudad Jardín San Antonio · `b2-3802` | Por ubicar | — |
| [#400](https://github.com/Rolilink/open-pty/issues/400) | Urbanización El Valle de San Antonio | Ciudad Jardín San Antonio · `b2-3803` | Por ubicar | — |
| [#401](https://github.com/Rolilink/open-pty/issues/401) | Urbanización Las Praderas de San Antonio | Ciudad Jardín San Antonio · `b2-3804` | Por ubicar | — |
| [#402](https://github.com/Rolilink/open-pty/issues/402) | Urbanización Quintas de San Antonio | Ciudad Jardín San Antonio · `b2-3805` | Por ubicar | — |
| [#403](https://github.com/Rolilink/open-pty/issues/403) | Urbanización Villas de Camino Real | Ciudad Jardín San Antonio · `b2-3806` | Por ubicar | — |
| [#404](https://github.com/Rolilink/open-pty/issues/404) | El Valle de Cerro Viento | Urbanización Cerro Viento · `b2-3810` | Por ubicar | — |
| [#405](https://github.com/Rolilink/open-pty/issues/405) | Las Brisas de Cerro Viento | Urbanización Cerro Viento · `b2-3811` | Por ubicar | — |
| [#406](https://github.com/Rolilink/open-pty/issues/406) | Las Colinas de Cerro Viento | Urbanización Cerro Viento · `b2-3812` | Por ubicar | — |
| [#407](https://github.com/Rolilink/open-pty/issues/407) | Quintas de Villa Flor | Urbanización Cerro Viento · `b2-3813` | Por ubicar | — |
| [#408](https://github.com/Rolilink/open-pty/issues/408) | Urbanización Altos de Cerro Viento | Urbanización Cerro Viento · `b2-3814` | Por ubicar | — |
| [#409](https://github.com/Rolilink/open-pty/issues/409) | Urbanización Villa Flor | Urbanización Cerro Viento · `b2-3815` | Por ubicar | — |
| [#410](https://github.com/Rolilink/open-pty/issues/410) | Urbanización Villa Internacional | Urbanización Cerro Viento · `b2-3816` | Por ubicar | — |
| [#411](https://github.com/Rolilink/open-pty/issues/411) | Club de Golf | Club de Golf · `b2-3820` | Por ubicar | — |
| [#412](https://github.com/Rolilink/open-pty/issues/412) | Isla del Hombre | Club de Golf · `b2-3821` | Por ubicar | — |
| [#413](https://github.com/Rolilink/open-pty/issues/413) | La Arboleda del Golf (parte) | Club de Golf · `b2-3822` | Por ubicar | — |
| [#414](https://github.com/Rolilink/open-pty/issues/414) | La Montañeza | Club de Golf · `b2-3823` | [w1249685945](https://www.openstreetmap.org/way/1249685945) | — |
| [#415](https://github.com/Rolilink/open-pty/issues/415) | Las Trancas (parte) | Club de Golf · `b2-3824` | Por ubicar | — |
| [#416](https://github.com/Rolilink/open-pty/issues/416) | Urbanización P.H. Royal Village | Club de Golf · `b2-3825` | [w1284659639](https://www.openstreetmap.org/way/1284659639) · variante | — |
| [#417](https://github.com/Rolilink/open-pty/issues/417) | Villa Esperanza | Club de Golf · `b2-3826` | Por ubicar | — |
| [#418](https://github.com/Rolilink/open-pty/issues/418) | Villa Maronata | Club de Golf · `b2-3827` | Por ubicar | — |
| [#419](https://github.com/Rolilink/open-pty/issues/419) | Brisas del Pacífico | Urbanización Brisas del Golf · `b2-3831` | Por ubicar | — |
| [#420](https://github.com/Rolilink/open-pty/issues/420) | Brisas Heights | Urbanización Brisas del Golf · `b2-3832` | Por ubicar | — |
| [#421](https://github.com/Rolilink/open-pty/issues/421) | Brisas Points | Urbanización Brisas del Golf · `b2-3833` | Por ubicar | — |
| [#422](https://github.com/Rolilink/open-pty/issues/422) | Cerro Viento Rural | Urbanización Brisas del Golf · `b2-3834` | [gn12280285](https://www.geonames.org/12280285/) | — |
| [#423](https://github.com/Rolilink/open-pty/issues/423) | Finca Altamira | Urbanización Brisas del Golf · `b2-3835` | Por ubicar | — |
| [#424](https://github.com/Rolilink/open-pty/issues/424) | La Riviera Colonial | Urbanización Brisas del Golf · `b2-3838` | Por ubicar | — |
| [#425](https://github.com/Rolilink/open-pty/issues/425) | Palmeras del Golf | Urbanización Brisas del Golf · `b2-3839` | [w425081532](https://www.openstreetmap.org/way/425081532) | [w619266886](https://www.openstreetmap.org/way/619266886) · 104 m |
| [#426](https://github.com/Rolilink/open-pty/issues/426) | Urbanización Brisas del Golf | Urbanización Brisas del Golf · `b2-3840` | [n5387288607](https://www.openstreetmap.org/node/5387288607) | [w620430286](https://www.openstreetmap.org/way/620430286) · 9 m |
| [#427](https://github.com/Rolilink/open-pty/issues/427) | Urbanización Las Terrazas | Urbanización Brisas del Golf · `b2-3841` | Por ubicar | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 2,785 | `height` 11 · `levels` 697 · `facade` 0 · `roof` 1 · `roof_detail` 0 · `partial_view` 2 |
| Volúmenes parciales | `part` | 0 | Sin registros |
| Vías | `road` | 1,353 | `width` 155 · `paving` 233 · `lanes` 175 · `pedestrian` 236 · `pedestrian_width` 0 · `bicycle` 128 · `lighting` 33 · `directions` 397 · `width_paving_lanes` 5 · `none` 877 · `partial_view` 5 · `held_view` 2 |
| Ramales | `ramp` | 63 | `width` 0 · `paving` 26 · `lanes` 5 · `directions` 56 · `vertical` 2 |
| Recorridos a pie | `walk` | 202 | `width` 65 · `paving` 76 · `accessible` 97 · `lighting` 1 |
| Escaleras | `stairs` | 9 | `width` 1 · `accessible` 1 · `paving` 0 · `protection` 1 · `vertical` 3 |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 19 | `vertical` 19 · `width` 0 · `lighting` 0 · `protection` 0 · `held_view` 1 |
| Túneles | `tunnel` | 14 | `vertical` 14 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 168 | `crossing` 165 · `signal` 0 · `accessible` 57 · `lighting` 0 |
| Señales luminosas | `signal` | 12 | `signal` 12 · `accessible` 0 · `lighting` 0 |
| Transporte público | `transit` | 41 | `transport` 32 · `accessible` 2 · `lighting` 1 · `partial_view` 1 |
| Parques y deporte | `park-sport` | 75 | `park` 75 · `accessible` 0 · `lighting` 4 · `partial_view` 1 |
| Vegetación | `vegetation` | 125 | `green` 99 · `trees` 9 |
| Red hídrica | `water` | 43 | `drain` 36 · `width` 1 · `vertical` 13 |
| Industria | `industry` | 2 | `roof` 0 · `height` 0 · `levels` 0 · `construction` 0 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 163 unidades con posibles cubiertas, 89 que requieren un recorrido de borde, 6 para revisar el uso de suelo y 39 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
