[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#133](https://github.com/Rolilink/open-pty/issues/133) → [#142](https://github.com/Rolilink/open-pty/issues/142)

# Curundú

Panamá · [r11382004](https://www.openstreetmap.org/relation/11382004) v5 · 9 barrios urbanos y 0 lugares adicionales · 3 de 9 con pista de ubicación

[1,789 puntos](objects.csv) · [17 manzanas](blocks.csv) · [465 trazas](streets.csv) · [20 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#142`. En el archivo descomprimido entra en `areas/133/142/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Curundú](../maps/districts/142.webp)

Según el INEC hay 4,897 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 961 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Trace local crossings over the channels and through the raised approaches. Check retaining edges and pedestrian access before adding infill.

### Secuencia

Start with channel and crossing topology, then check underpass approaches and pedestrian paths before adding building detail. Keep pinned terrain coverage and distinguish estimated ground from decks, banks and culverts. Use the panel to compare dated street-level photos, refine Fenacota only where its profile matches, and retain mapped stadium and industrial outlines while structure and access remain unresolved.

### Revisión independiente

Frame 33 establishes an underpass, but the two parallel bridges make deck attribution uncertain. The crossing nodes and signal n869678378 need separate checks. The mapped culverts establish layer order only, leaving inlet positions and grades open.

### A pie de calle

Keep pedestrian edges separate from parallel carriageways. The Simón Bolívar median, Calle 61 slip-mouth island and Avenida Nacional frontage strip have different functions. Use each cue only at its matched station. Walk both edges and verify crossings, stop shade and any connection across a channel or raised approach before extending detail.

### Primeras tareas verificables

- [ ] Audit surface crossings by the arterial. At each crossing confirm the two mapped pedestrian endpoints or flag the missing side. Keep zero pedestrian links to the foot=no deck and verify signal control separately. [n11991033233](https://www.openstreetmap.org/node/11991033233) · [n11991033255](https://www.openstreetmap.org/node/11991033255) · [n869678378](https://www.openstreetmap.org/node/869678378) · [w29426469](https://www.openstreetmap.org/way/29426469)
- [ ] Audit the Avenida 4A Norte residential grade at the stream crossing in cell (-19, -2). Keep the road surface continuous and test the mapped stream to culvert transition for an artificial dam. Hold inlet position, invert and retaining details until verified. [w370324776](https://www.openstreetmap.org/way/370324776) · [w1309120906](https://www.openstreetmap.org/way/1309120906) · [w1309120907](https://www.openstreetmap.org/way/1309120907)
- [ ] Audit the stair-to-footbridge connection. Confirm actual shared endpoints and deck separation in profile. Check the tagged 21 steps against the stair mesh if modeled and flag any missing step-free connection without inferring one. [w227626413](https://www.openstreetmap.org/way/227626413) · [w227626415](https://www.openstreetmap.org/way/227626415)
- [ ] Audit the toll ramp over the ditch culvert and the nearby mapped steps in cell (-16, -8). Check underground drainage continuity and distinct pedestrian endpoints. Keep stairs disconnected from the toll ramp unless a mapped connection is verified. [w148286754](https://www.openstreetmap.org/way/148286754) · [w1569313980](https://www.openstreetmap.org/way/1569313980) · [w1569313979](https://www.openstreetmap.org/way/1569313979) · [w1293513197](https://www.openstreetmap.org/way/1293513197)

### Continuidad entre equipos

- **Interchange spanning teams** · 6 · `CR1124433640` · [#142](https://github.com/Rolilink/open-pty/issues/142), [#150](https://github.com/Rolilink/open-pty/issues/150). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Change of work area along the same way** · 28 · `Sw1054120599-2` · [#142](https://github.com/Rolilink/open-pty/issues/142), [#150](https://github.com/Rolilink/open-pty/issues/150). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 52 · `Tn247116215` · [#139](https://github.com/Rolilink/open-pty/issues/139), [#142](https://github.com/Rolilink/open-pty/issues/142). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 56 · `J11403712116` · [#140](https://github.com/Rolilink/open-pty/issues/140), [#142](https://github.com/Rolilink/open-pty/issues/142). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 26 · `LX00953` · [#140](https://github.com/Rolilink/open-pty/issues/140), [#142](https://github.com/Rolilink/open-pty/issues/142). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J11403712116
~~~

## Parques y vegetación

Hay 20 entradas municipales de 2022 para este corregimiento. La comparación se hizo por nombre. Revisa la fecha, accesos y límites en fuentes actuales. Las jornadas de plantación orientan la selección de especies. Confirma el estado actual de cada ejemplar por separado.

[Inventario de parques y jornadas de plantación](GREEN.md) · [Dirección de Gestión Ambiental](https://www.datosabiertos.gob.pa/dataset/alcaldia-de-panama-mupa-direccion-de-gestion-ambiental) · CC0

~~~sh
python3 field.py park 142 --all
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#688](https://github.com/Rolilink/open-pty/issues/688) | Brooklincito | Curundú · `b2-2234` | Por ubicar | — |
| [#689](https://github.com/Rolilink/open-pty/issues/689) | Cabo Verde | Curundú · `b2-2235` | [w1361020792](https://www.openstreetmap.org/way/1361020792) | [w82106779](https://www.openstreetmap.org/way/82106779) · 141 m |
| [#690](https://github.com/Rolilink/open-pty/issues/690) | Curundú | Curundú · `b2-2236` | [n7785817918](https://www.openstreetmap.org/node/7785817918) | — |
| [#691](https://github.com/Rolilink/open-pty/issues/691) | Hollywood o Proyecto Curundú | Curundú · `b2-2237` | Por ubicar | — |
| [#692](https://github.com/Rolilink/open-pty/issues/692) | La Locería (parte) | Curundú · `b2-2238` | Por ubicar | — |
| [#693](https://github.com/Rolilink/open-pty/issues/693) | Llano Bonito | Curundú · `b2-2239` | Por ubicar | — |
| [#694](https://github.com/Rolilink/open-pty/issues/694) | Nuevo Amanecer (parte) | Curundú · `b2-2240` | Por ubicar | — |
| [#695](https://github.com/Rolilink/open-pty/issues/695) | Santa Cruz | Curundú · `b2-2241` | Por ubicar | — |
| [#696](https://github.com/Rolilink/open-pty/issues/696) | Viejo Veranillo | Curundú · `b2-2242` | [w1348010275](https://www.openstreetmap.org/way/1348010275) | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 961 | `height` 5 · `levels` 900 · `facade` 5 · `roof` 22 · `roof_detail` 0 · `prior_refs` 9 · `partial_view` 1 |
| Volúmenes parciales | `part` | 18 | `height` 0 · `levels` 16 · `facade` 0 · `roof` 2 |
| Vías | `road` | 212 | `width` 0 · `paving` 58 · `lanes` 27 · `pedestrian` 3 · `pedestrian_width` 0 · `bicycle` 1 · `lighting` 0 · `directions` 75 · `width_paving_lanes` 0 · `none` 152 · `partial_view` 4 · `held_view` 1 |
| Ramales | `ramp` | 10 | `width` 0 · `paving` 6 · `lanes` 2 · `directions` 10 · `vertical` 0 |
| Recorridos a pie | `walk` | 129 | `width` 20 · `paving` 21 · `accessible` 0 · `lighting` 14 |
| Escaleras | `stairs` | 3 | `width` 0 · `accessible` 0 · `paving` 1 · `protection` 0 · `vertical` 0 |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 2 | `vertical` 2 · `width` 0 · `lighting` 0 · `protection` 0 · `partial_view` 1 |
| Túneles | `tunnel` | 2 | `vertical` 2 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 43 | `crossing` 43 · `signal` 0 · `accessible` 0 · `lighting` 3 |
| Señales luminosas | `signal` | 2 | `signal` 2 · `accessible` 0 · `lighting` 0 |
| Transporte público | `transit` | 3 | `transport` 3 · `accessible` 0 · `lighting` 0 |
| Parques y deporte | `park-sport` | 43 | `park` 43 · `accessible` 0 · `lighting` 0 · `held_view` 1 |
| Vegetación | `vegetation` | 67 | `green` 61 · `trees` 0 |
| Red hídrica | `water` | 7 | `drain` 7 · `width` 1 · `vertical` 2 |
| Industria | `industry` | 62 | `roof` 1 · `height` 2 · `levels` 51 · `construction` 0 · `prior_refs` 2 · `held_view` 1 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 6 unidades con posibles cubiertas, 3 que requieren un recorrido de borde, 1 para revisar el uso de suelo y 7 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
