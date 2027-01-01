[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#133](https://github.com/Rolilink/open-pty/issues/133) → [#140](https://github.com/Rolilink/open-pty/issues/140)

# Bella Vista

Panamá · [r11381324](https://www.openstreetmap.org/relation/11381324) v11 · 11 barrios urbanos y 0 lugares adicionales · 8 de 11 con pista de ubicación

[7,551 puntos](objects.csv) · [130 manzanas](blocks.csv) · [2,400 trazas](streets.csv) · [36 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#140`. En el archivo descomprimido entra en `areas/133/140/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Bella Vista](../maps/districts/140.webp)

Según el INEC hay 13,732 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 2,340 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Work from La Cresta and Marbella toward El Cangrejo, Obarrio and Calle 50. Compare shared podiums and the order of towers from opposite sides of the avenue.

### Secuencia

Start with Martín Sosa because the deck and lower pavement are visible and the bridge tags establish separation. Check pedestrian links and the Calle Uruguay boarding edge before adding street furniture. Use pinned terrain for ground checks. Review BICSA and scope Soho as individual landmarks, with upper profiles and podium ownership gated by matched views.

### Revisión independiente

Frames 15–17 support vertical separation at Martín Sosa, but the lower pavement still needs a way match. Frame 20 also risks assigning a nearby footbridge and neighboring tower features to BICSA.

### A pie de calle

At these stations, planted edges separate some walking space from traffic, with different forms at each site: driveway breaks on Calle Elida Diez, institutional frontage on Central España and a sheltered stop corridor on Simón Bolívar. Apply each cue only to its matched edge. Verify curb continuity, tapers, crossings and stop approaches in close views.

### Límites y casos especiales

Vía Argentina adds a separate subway check. The street-level photos show possible entrance structures on the avenue, but their identity and sidewalk connections remain uncertain.

### Volumen en espera

La parte [w1349030410](https://www.openstreetmap.org/way/1349030410) v2 tiene cinco pisos etiquetados y un contorno no válido. Conserva el trazo como referencia. Verifica el edificio principal y la forma antes de asignarle volumen.

### Primeras tareas verificables

- [ ] Audit the paired v4 audible, button-operated crossings independently. Assign each to its mapped crossing leg and check for a continuous curb-to-curb walk route. Hold ramp geometry and equipment placement pending curb views. [n12626648531](https://www.openstreetmap.org/node/12626648531) · [n12626648532](https://www.openstreetmap.org/node/12626648532)
- [ ] Audit Avenida 3 1/2 B Norte v11 at its plan intersection with the Quebrada Iguana culvert v1. Verify continuous residential pavement and separate underground drainage with no surface trench or graph junction. Hold invert and clearance. [w37958929](https://www.openstreetmap.org/way/37958929) · [w1347801175](https://www.openstreetmap.org/way/1347801175)
- [ ] Audit Calle 50 v3 in the one-way travel direction. Verify one left-side concrete sidewalk and trace the separately mapped right-side route without generating a duplicate roadside strip. Flag unverified joins. [w1574244362](https://www.openstreetmap.org/way/1574244362)
- [ ] Audit Hacia La Luz v3 between its mapped endpoints against pinned estimated grades. Preserve the tagged 250 steps as metadata. Verify both ends meet their paths without routing across intervening slopes. Hold riser dimensions and landing arrangement. [w226292393](https://www.openstreetmap.org/way/226292393)

### Continuidad entre equipos

- **Interchange spanning teams** · 12 · `CR1293967921` · [#140](https://github.com/Rolilink/open-pty/issues/140), [#143](https://github.com/Rolilink/open-pty/issues/143). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Adjacent structures** · 2 · `Fw1315963721-w385314616` · [#140](https://github.com/Rolilink/open-pty/issues/140), [#141](https://github.com/Rolilink/open-pty/issues/141). Confirm linked parts, base volumes and actual party walls. A narrow gap does not imply a walkway. Preserve the original geometry until the relationship is verified.
- **Change of work area along the same way** · 78 · `Sw1167131289-2` · [#139](https://github.com/Rolilink/open-pty/issues/139), [#140](https://github.com/Rolilink/open-pty/issues/140). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 104 · `Tn317443212` · [#139](https://github.com/Rolilink/open-pty/issues/139), [#140](https://github.com/Rolilink/open-pty/issues/140). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 99 · `J10158809629` · [#140](https://github.com/Rolilink/open-pty/issues/140), [#144](https://github.com/Rolilink/open-pty/issues/144). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 203 · `LX00197` · [#140](https://github.com/Rolilink/open-pty/issues/140), [#143](https://github.com/Rolilink/open-pty/issues/143), [#144](https://github.com/Rolilink/open-pty/issues/144). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J10158809629
~~~

## Parques y vegetación

Hay 8 entradas municipales de 2022 para este corregimiento. La comparación se hizo por nombre. Revisa la fecha, accesos y límites en fuentes actuales. Las jornadas de plantación orientan la selección de especies. Confirma el estado actual de cada ejemplar por separado.

[Inventario de parques y jornadas de plantación](GREEN.md) · [Dirección de Gestión Ambiental](https://www.datosabiertos.gob.pa/dataset/alcaldia-de-panama-mupa-direccion-de-gestion-ambiental) · CC0

~~~sh
python3 field.py park 140 --all
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#655](https://github.com/Rolilink/open-pty/issues/655) | Bella Vista | Bella Vista · `b2-2304` | [n6275748389](https://www.openstreetmap.org/node/6275748389) | [w37959103](https://www.openstreetmap.org/way/37959103) · 7 m |
| [#656](https://github.com/Rolilink/open-pty/issues/656) | Campo Alegre | Bella Vista · `b2-2305` | [gn3713299](https://www.geonames.org/3713299/) | [w41118412](https://www.openstreetmap.org/way/41118412) · 15 m |
| [#657](https://github.com/Rolilink/open-pty/issues/657) | El Cangrejo | Bella Vista · `b2-2308` | [w444837940](https://www.openstreetmap.org/way/444837940) | [w179823480](https://www.openstreetmap.org/way/179823480) · 28 m |
| [#658](https://github.com/Rolilink/open-pty/issues/658) | El Carmen | Bella Vista · `b2-2309` | [n13233855398](https://www.openstreetmap.org/node/13233855398) | [w557066893](https://www.openstreetmap.org/way/557066893) · 122 m |
| [#659](https://github.com/Rolilink/open-pty/issues/659) | Herbruger | Bella Vista · `b2-2310` | [n13233826078](https://www.openstreetmap.org/node/13233826078) | [w385901063](https://www.openstreetmap.org/way/385901063) · 173 m |
| [#660](https://github.com/Rolilink/open-pty/issues/660) | La Cresta | Bella Vista · `b2-2311` | [n4422853610](https://www.openstreetmap.org/node/4422853610) | [w619827524](https://www.openstreetmap.org/way/619827524) · 132 m |
| [#661](https://github.com/Rolilink/open-pty/issues/661) | Marbella | Bella Vista · `b2-2312` | [n6275748390](https://www.openstreetmap.org/node/6275748390) | [w380236768](https://www.openstreetmap.org/way/380236768) · 89 m |
| [#662](https://github.com/Rolilink/open-pty/issues/662) | Nuevo Campo Alegre | Bella Vista · `b2-2313` | Por ubicar | — |
| [#663](https://github.com/Rolilink/open-pty/issues/663) | Nuevo Reparto El Carmen | Bella Vista · `b2-2314` | Por ubicar | — |
| [#664](https://github.com/Rolilink/open-pty/issues/664) | Obarrio | Bella Vista · `b2-2315` | [w505188334](https://www.openstreetmap.org/way/505188334) | [w37959059](https://www.openstreetmap.org/way/37959059) · 75 m |
| [#665](https://github.com/Rolilink/open-pty/issues/665) | Urbanización Linares | Bella Vista · `b2-2316` | Por ubicar | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 2,340 | `height` 33 · `levels` 1,605 · `facade` 3 · `roof` 65 · `roof_detail` 5 · `prior_refs` 90 · `partial_view` 2 |
| Volúmenes parciales | `part` | 503 | `height` 2 · `levels` 481 · `facade` 5 · `roof` 29 |
| Vías | `road` | 1,118 | `width` 0 · `paving` 393 · `lanes` 181 · `pedestrian` 65 · `pedestrian_width` 0 · `bicycle` 3 · `lighting` 61 · `directions` 472 · `width_paving_lanes` 0 · `none` 718 · `partial_view` 11 · `held_view` 1 |
| Ramales | `ramp` | 49 | `width` 0 · `paving` 35 · `lanes` 22 · `directions` 48 · `vertical` 1 |
| Recorridos a pie | `walk` | 238 | `width` 1 · `paving` 38 · `accessible` 1 · `lighting` 35 · `prior_refs` 1 |
| Escaleras | `stairs` | 23 | `width` 0 · `accessible` 0 · `paving` 0 · `protection` 2 · `vertical` 2 |
| Bicicletas | `cycle` | 2 | `width` 0 · `paving` 1 · `directions` 0 · `lighting` 2 |
| Puentes | `bridge` | 34 | `vertical` 34 · `width` 0 · `lighting` 2 · `protection` 0 · `prior_refs` 1 · `partial_view` 1 |
| Túneles | `tunnel` | 20 | `vertical` 20 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 128 | `crossing` 122 · `signal` 5 · `accessible` 2 · `lighting` 0 |
| Señales luminosas | `signal` | 53 | `signal` 53 · `accessible` 0 · `lighting` 0 |
| Transporte público | `transit` | 58 | `transport` 38 · `accessible` 2 · `lighting` 4 · `held_view` 2 · `prior_refs` 7 |
| Parques y deporte | `park-sport` | 173 | `park` 172 · `accessible` 1 · `lighting` 9 · `prior_refs` 4 |
| Vegetación | `vegetation` | 133 | `green` 91 · `trees` 27 |
| Red hídrica | `water` | 30 | `drain` 28 · `width` 0 · `vertical` 13 |
| Industria | `industry` | 16 | `roof` 3 · `height` 2 · `levels` 6 · `construction` 1 · `prior_refs` 1 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 63 unidades con posibles cubiertas, 15 que requieren un recorrido de borde, 5 para revisar el uso de suelo y 47 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
