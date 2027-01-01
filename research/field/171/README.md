[Índice](../README.md) · [Directorio de zonas](../../README.md) · [#138](https://github.com/Rolilink/open-pty/issues/138) → [#171](https://github.com/Rolilink/open-pty/issues/171)

# Las Cumbres

Panamá · [r11480386](https://www.openstreetmap.org/relation/11480386) v10 · 56 barrios urbanos y 3 lugares adicionales · 33 de 59 con pista de ubicación

[1,610 puntos](objects.csv) · [71 manzanas](blocks.csv) · [763 trazas](streets.csv) · [28 fotos enlazadas](VISUAL.md)

[Abrir los datos en el atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [Descargar las fichas y el relieve](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip)

En el atlas busca `#171`. En el archivo descomprimido entra en `areas/138/171/` para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.

![Mapa de Las Cumbres](../maps/districts/171.webp)

Según el INEC hay 11,279 viviendas particulares ocupadas en el censo de 2023. La fuente OSM incluye 730 edificios en esta zona de trabajo. Un edificio puede alojar varias viviendas y las coberturas difieren.

## Por dónde empezar

Check Villa Zaita, El Lago, Las Lajas and Villa Grecia. Look below terminal decks, compare the covered crossing with its stairs and follow the shoreline gradient.

### Secuencia

Review the existing Villa Zaita station first using the 2026 canopy view and the 2024 underside views. Queue approach roads, bus transfer and pedestrian links as separate checks. Keep the #171 Las Cumbres station record distinct from the competing Villa Zaíta locality lead in Ernesto Córdoba Campos, pending boundary confirmation. Follow with drainage and shoreline grades.

### Revisión independiente

Frames 0–4 distinguish the station canopy, rail viaduct and transverse truss. The west-side bridge remains unidentified. The #171 inventory flags competing names for #179, while #172 lists a place point for #180. Neither establishes a locality boundary.

### A pie de calle

At these three stations, account for the separation between pavement and the next usable or visible edge. The unnamed hillside views show green margin and grade breaks of uncertain ownership by way, Transístmica shows hard roadside separation plus a distinct median, and Calle Central sits amid closely spaced mapped lines where a visible island cannot identify the sidewalk. Scope any barrier treatment to the verified Transístmica frontage. Match the other edges at pedestrian height before assigning them to a way. The district overview's surface and display heights cannot settle local grade or deck clearance.

### Primeras tareas verificables

- [ ] Audit the station road approach. Confirm the one-way Transístmica segment and locate the mapped crossing on its actual carriageway before connecting either sidewalk. [w1264590492](https://www.openstreetmap.org/way/1264590492) · [n11677555215](https://www.openstreetmap.org/node/11677555215)
- [ ] Audit bus transfer at the terminal frontage. Keep the two tagged subway stop positions out of the bus network. Require a verified bus boarding point and a continuous pedestrian link to a station entrance before marking the transfer complete. [n11933442340](https://www.openstreetmap.org/node/11933442340) · [n13186285249](https://www.openstreetmap.org/node/13186285249) · [w1264590492](https://www.openstreetmap.org/way/1264590492)
- [ ] Check the residential street at the Río Chilibre culvert. At the plan intersection require continuous pavement above the channel and continuous drainage below it, with no same-level connection. Hold invert and cover depths without measured evidence. [w193101517](https://www.openstreetmap.org/way/193101517) · [w842451361](https://www.openstreetmap.org/way/842451361)
- [ ] Audit the Lago de Las Cumbres shoreline gradient against the pinned terrain. Compare cross-sections across the mapped shore and tile seams. Flag surface-model spikes and keep estimated bank grade separate from water elevation. [w74113645](https://www.openstreetmap.org/way/74113645)

### Continuidad entre equipos

- **Interchange spanning teams** · 20 · `CR1029375736` · [#171](https://github.com/Rolilink/open-pty/issues/171), [#173](https://github.com/Rolilink/open-pty/issues/173). Match both ends of the ramp. Check one-way travel, taper length, toll lanes and road class continuity, then review bridge deck transitions.
- **Change of work area along the same way** · 70 · `Sw1029375736-5` · [#171](https://github.com/Rolilink/open-pty/issues/171), [#173](https://github.com/Rolilink/open-pty/issues/173). Assign successive intervals once. Keep the exact seam position and tangent. Align profile, lane count and curbs before editing intersections.
- **Object touches another work area** · 79 · `Tw1029375736` · [#171](https://github.com/Rolilink/open-pty/issues/171), [#173](https://github.com/Rolilink/open-pty/issues/173). Coordinate the full object with the assigned owner. Check the exact boundary intersection, confirm whether it crosses or only touches, and avoid copying it to a second scene.
- **Road, path or channel connection** · 93 · `J11251632344` · [#171](https://github.com/Rolilink/open-pty/issues/171), [#173](https://github.com/Rolilink/open-pty/issues/173). Compare both adjacent ways, allowed modes, horizontal alignment, surfacing and elevation at the shared node. Do not lift a whole approach to match a bridge.
- **Different owners at a crossing** · 64 · `LX00088` · [#171](https://github.com/Rolilink/open-pty/issues/171), [#173](https://github.com/Rolilink/open-pty/issues/173). Compare both profiles, layers and connections. Keep a continuous upper deck and a separate under-route where supported. Check clearance, embankments and drainage independently.


~~~sh
python3 field.py shared J11251632344
~~~

## Parques y vegetación

Hay 12 entradas municipales de 2022 para este corregimiento. La comparación se hizo por nombre. Revisa la fecha, accesos y límites en fuentes actuales. Las jornadas de plantación orientan la selección de especies. Confirma el estado actual de cada ejemplar por separado.

[Inventario de parques y jornadas de plantación](GREEN.md) · [Dirección de Gestión Ambiental](https://www.datosabiertos.gob.pa/dataset/alcaldia-de-panama-mupa-direccion-de-gestion-ambiental) · CC0

~~~sh
python3 field.py park 171 --all
~~~

## Barrios y lugares poblados

El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.

| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |
| --- | --- | --- | --- | --- |
| [#428](https://github.com/Rolilink/open-pty/issues/428) | Alta Vista | Las Cumbres · `b2-2802` | Por ubicar | — |
| [#429](https://github.com/Rolilink/open-pty/issues/429) | Altos de La Esperanza | Las Cumbres · `b2-2803` | [gn12245831](https://www.geonames.org/12245831/) | [w1559938898](https://www.openstreetmap.org/way/1559938898) · 105 m |
| [#430](https://github.com/Rolilink/open-pty/issues/430) | Altos de San Pablo | Las Cumbres · `b2-2804` | Por ubicar | — |
| [#431](https://github.com/Rolilink/open-pty/issues/431) | Altos de Villa Grecia | Las Cumbres · `b2-2805` | Por ubicar | — |
| [#432](https://github.com/Rolilink/open-pty/issues/432) | Altos del Alfarero | Las Cumbres · `b2-2806` | Por ubicar | — |
| [#433](https://github.com/Rolilink/open-pty/issues/433) | Altos del Milagro | Las Cumbres · `b2-2807` | [gn12245832](https://www.geonames.org/12245832/) | — |
| [#434](https://github.com/Rolilink/open-pty/issues/434) | Barriada 1 de Mayo | Las Cumbres · `b2-2808` | [gn12245841](https://www.geonames.org/12245841/) | — |
| [#435](https://github.com/Rolilink/open-pty/issues/435) | Barriada 12 de Julio | Las Cumbres · `b2-2809` | [gn12245552](https://www.geonames.org/12245552/) | — |
| [#436](https://github.com/Rolilink/open-pty/issues/436) | Barriada Las Cumbrecitas | Las Cumbres · `b2-2810` | [n5427625840](https://www.openstreetmap.org/node/5427625840) | [w700189452](https://www.openstreetmap.org/way/700189452) · 135 m |
| [#437](https://github.com/Rolilink/open-pty/issues/437) | Barriada Las Lajas | Las Cumbres · `b2-2811` | Por ubicar | — |
| [#438](https://github.com/Rolilink/open-pty/issues/438) | Brisas de Las Cumbres | Las Cumbres · `b2-2812` | Por ubicar | — |
| [#439](https://github.com/Rolilink/open-pty/issues/439) | Cerro Peñón | Las Cumbres · `b2-2813` | [gn3710208](https://www.geonames.org/3710208/) | — |
| [#440](https://github.com/Rolilink/open-pty/issues/440) | Chivo Chivo (parte) | Las Cumbres · `b2-2814` | [n7792596999](https://www.openstreetmap.org/node/7792596999) | — |
| [#441](https://github.com/Rolilink/open-pty/issues/441) | Colonial Las Cumbres | Las Cumbres · `b2-2815` | Por ubicar | — |
| [#442](https://github.com/Rolilink/open-pty/issues/442) | Cruce de Victoria | Las Cumbres · `b2-2816` | Por ubicar | — |
| [#443](https://github.com/Rolilink/open-pty/issues/443) | El Peñón | Las Cumbres · `b2-2817` | Por ubicar | — |
| [#444](https://github.com/Rolilink/open-pty/issues/444) | El Tecal | Las Cumbres · `b2-2818` | [gn12245835](https://www.geonames.org/12245835/) | — |
| [#445](https://github.com/Rolilink/open-pty/issues/445) | El Vallecito | Las Cumbres · `b2-2819` | [n7792596998](https://www.openstreetmap.org/node/7792596998) | — |
| [#446](https://github.com/Rolilink/open-pty/issues/446) | La Esperanza | Las Cumbres · `b2-2820` | [gn12245830](https://www.geonames.org/12245830/) | — |
| [#447](https://github.com/Rolilink/open-pty/issues/447) | La Paz | Las Cumbres · `b2-2821` | Por ubicar | — |
| [#448](https://github.com/Rolilink/open-pty/issues/448) | Las Cumbres | Las Cumbres · `b2-2822` | [n7792597001](https://www.openstreetmap.org/node/7792597001) | — |
| [#449](https://github.com/Rolilink/open-pty/issues/449) | Las Cumbres Heights | Las Cumbres · `b2-2825` | Por ubicar | — |
| [#450](https://github.com/Rolilink/open-pty/issues/450) | Las Glorietas | Las Cumbres · `b2-2826` | [w1554354368](https://www.openstreetmap.org/way/1554354368) | — |
| [#451](https://github.com/Rolilink/open-pty/issues/451) | Las Lajas | Las Cumbres · `b2-2827` | [n7789279803](https://www.openstreetmap.org/node/7789279803) | — |
| [#452](https://github.com/Rolilink/open-pty/issues/452) | Lucha Franco | Las Cumbres · `b2-2828` | [gn3704898](https://www.geonames.org/3704898/) | — |
| [#453](https://github.com/Rolilink/open-pty/issues/453) | Lucha Franco Centro | Las Cumbres · `b2-2829` | [gn12246012](https://www.geonames.org/12246012/) | — |
| [#454](https://github.com/Rolilink/open-pty/issues/454) | Lucha Franco Norte | Las Cumbres · `b2-2830` | Por ubicar | — |
| [#455](https://github.com/Rolilink/open-pty/issues/455) | Lucha Franco Sur | Las Cumbres · `b2-2831` | [gn12246004](https://www.geonames.org/12246004/) | — |
| [#456](https://github.com/Rolilink/open-pty/issues/456) | Milla 9 (parte) | Las Cumbres · `b2-2832` | Por ubicar | — |
| [#457](https://github.com/Rolilink/open-pty/issues/457) | Monte Fresco | Las Cumbres · `b2-2833` | Por ubicar | — |
| [#458](https://github.com/Rolilink/open-pty/issues/458) | Naos Altos de Las Cumbres | Las Cumbres · `b2-2834` | Por ubicar | — |
| [#459](https://github.com/Rolilink/open-pty/issues/459) | Nueva Unión Veraguense | Las Cumbres · `b2-2835` | Por ubicar | — |
| [#460](https://github.com/Rolilink/open-pty/issues/460) | Nuevo Sitio El Carmen | Las Cumbres · `b2-2836` | [gn10180035](https://www.geonames.org/10180035/) | — |
| [#461](https://github.com/Rolilink/open-pty/issues/461) | Patria Nueva | Las Cumbres · `b2-2837` | [gn12245963](https://www.geonames.org/12245963/) | — |
| [#462](https://github.com/Rolilink/open-pty/issues/462) | Praderas del Norte (parte) | Las Cumbres · `b2-2838` | Por ubicar | — |
| [#463](https://github.com/Rolilink/open-pty/issues/463) | San José | Las Cumbres · `b2-2839` | [gn12245839](https://www.geonames.org/12245839/) | — |
| [#464](https://github.com/Rolilink/open-pty/issues/464) | San Pablo | Las Cumbres · `b2-2840` | [n7792651033](https://www.openstreetmap.org/node/7792651033) | [w622742182](https://www.openstreetmap.org/way/622742182) · 139 m |
| [#465](https://github.com/Rolilink/open-pty/issues/465) | Santa Bárbara | Las Cumbres · `b2-2841` | Por ubicar | — |
| [#466](https://github.com/Rolilink/open-pty/issues/466) | Santa Librada Rural | Las Cumbres · `b2-2842` | [n7792596997](https://www.openstreetmap.org/node/7792596997) | [w834064944](https://www.openstreetmap.org/way/834064944) · 168 m |
| [#467](https://github.com/Rolilink/open-pty/issues/467) | Santa Mónica | Las Cumbres · `b2-2843` | [gn12245551](https://www.geonames.org/12245551/) | — |
| [#468](https://github.com/Rolilink/open-pty/issues/468) | Summer Village | Las Cumbres · `b2-2844` | Por ubicar | — |
| [#469](https://github.com/Rolilink/open-pty/issues/469) | Tierra de Canaán | Las Cumbres · `b2-2845` | Por ubicar | — |
| [#470](https://github.com/Rolilink/open-pty/issues/470) | Urbanización Brisas de San Pablo | Las Cumbres · `b2-2846` | Por ubicar | — |
| [#471](https://github.com/Rolilink/open-pty/issues/471) | Urbanización San Andrés | Las Cumbres · `b2-2847` | Por ubicar | — |
| [#472](https://github.com/Rolilink/open-pty/issues/472) | Urbanización Colonia San José | Las Cumbres · `b2-2848` | Por ubicar | — |
| [#473](https://github.com/Rolilink/open-pty/issues/473) | Urbanización Villa Bella | Las Cumbres · `b2-2849` | [w647035830](https://www.openstreetmap.org/way/647035830) | — |
| [#474](https://github.com/Rolilink/open-pty/issues/474) | Urbanización Villas del Lago | Las Cumbres · `b2-2850` | [gn12245843](https://www.geonames.org/12245843/) | — |
| [#475](https://github.com/Rolilink/open-pty/issues/475) | Valle Verde | Las Cumbres · `b2-2851` | [gn12245833](https://www.geonames.org/12245833/) | — |
| [#476](https://github.com/Rolilink/open-pty/issues/476) | Villa Atenas | Las Cumbres · `b2-2852` | [gn12245838](https://www.geonames.org/12245838/) | — |
| [#477](https://github.com/Rolilink/open-pty/issues/477) | Villa Cárdenas (parte) | Las Cumbres · `b2-2853` | [n7792596996](https://www.openstreetmap.org/node/7792596996) | — |
| [#478](https://github.com/Rolilink/open-pty/issues/478) | Villa de Las Flores | Las Cumbres · `b2-2854` | [gn12245829](https://www.geonames.org/12245829/) | [w193101525](https://www.openstreetmap.org/way/193101525) · 106 m |
| [#479](https://github.com/Rolilink/open-pty/issues/479) | Villa Grecia | Las Cumbres · `b2-2855` | [n7792597002](https://www.openstreetmap.org/node/7792597002) | [w622742098](https://www.openstreetmap.org/way/622742098) · 111 m |
| [#480](https://github.com/Rolilink/open-pty/issues/480) | Villa Malcone | Las Cumbres · `b2-2856` | [gn12245840](https://www.geonames.org/12245840/) | — |
| [#481](https://github.com/Rolilink/open-pty/issues/481) | Villa Nueva | Las Cumbres · `b2-2857` | [n7792651032](https://www.openstreetmap.org/node/7792651032) | [w863591196](https://www.openstreetmap.org/way/863591196) · 78 m |
| [#482](https://github.com/Rolilink/open-pty/issues/482) | Villa Suira | Las Cumbres · `b2-2858` | [gn12245834](https://www.geonames.org/12245834/) | — |
| [#179](https://github.com/Rolilink/open-pty/issues/179) | Villa Zaíta (parte) | Las Cumbres · `b2-2859` | Por ubicar | — |
| [#1382](https://github.com/Rolilink/open-pty/issues/1382) | Altos de Las Nubes | Altos de Las Nubes · `p3-east-632` | Por ubicar | — |
| [#1383](https://github.com/Rolilink/open-pty/issues/1383) | Manteca (parte) | Manteca · `p3-east-634` | Por ubicar | — |
| [#1384](https://github.com/Rolilink/open-pty/issues/1384) | Mocambo Arriba (parte) | Mocambo Arriba · `p3-east-635` | [n7792597000](https://www.openstreetmap.org/node/7792597000) | — |

## Qué aparece en las etiquetas

Una entidad puede tener varias funciones. Las columnas describen etiquetas, sin confirmar visibilidad ni vigencia. El primer número cuenta entidades y cada dato posterior indica cuántas tienen ese atributo. La falta de una etiqueta deja la pregunta abierta.

| Cola | Grupo | Total | Campos presentes |
|---|---|---:|---|
| Edificios | `building` | 730 | `height` 19 · `levels` 10 · `facade` 0 · `roof` 0 · `roof_detail` 0 · `partial_view` 1 · `held_view` 1 |
| Volúmenes parciales | `part` | 0 | Sin registros |
| Vías | `road` | 678 | `width` 0 · `paving` 34 · `lanes` 3 · `pedestrian` 4 · `pedestrian_width` 0 · `bicycle` 1 · `lighting` 3 · `directions` 79 · `width_paving_lanes` 0 · `none` 644 · `partial_view` 6 · `held_view` 4 |
| Ramales | `ramp` | 17 | `width` 0 · `paving` 1 · `lanes` 1 · `directions` 16 · `vertical` 2 |
| Recorridos a pie | `walk` | 54 | `width` 0 · `paving` 3 · `accessible` 0 · `lighting` 2 |
| Escaleras | `stairs` | 13 | `width` 0 · `accessible` 0 · `paving` 1 · `protection` 1 · `vertical` 2 |
| Bicicletas | `cycle` | 0 | Sin registros |
| Puentes | `bridge` | 28 | `vertical` 28 · `width` 0 · `lighting` 0 · `protection` 0 |
| Túneles | `tunnel` | 10 | `vertical` 10 · `width` 0 · `lighting` 0 |
| Cruces | `crossing` | 7 | `crossing` 5 · `signal` 0 · `accessible` 0 · `lighting` 0 |
| Señales luminosas | `signal` | 0 | Sin registros |
| Transporte público | `transit` | 5 | `transport` 4 · `accessible` 0 · `lighting` 0 · `partial_view` 1 |
| Parques y deporte | `park-sport` | 12 | `park` 12 · `accessible` 0 · `lighting` 0 |
| Vegetación | `vegetation` | 0 | Sin registros |
| Red hídrica | `water` | 24 | `drain` 23 · `width` 0 · `vertical` 9 |
| Industria | `industry` | 2 | `roof` 0 · `height` 0 · `levels` 0 · `construction` 0 · `held_view` 1 |

## Elegir la primera manzana

Filtra [blocks.csv](blocks.csv) por `first_task`. Hay 69 unidades con posibles cubiertas, 2 que requieren un recorrido de borde, 0 para revisar el uso de suelo y 0 para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).

Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.

## Detalle de calle

[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)

Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip).

Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.


---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
