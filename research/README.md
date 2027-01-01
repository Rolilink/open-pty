# Find your block in Panamá

Start at the [city index](https://github.com/Rolilink/open-pty/issues/132) or choose a corregimiento below. In its **Sub-issues** list, open the barrio or locality. Under Juan Díaz, choose the locality first. If a name appears twice, use the district and the survey key in the issue to tell them apart.

**En español** · Elige la zona, el corregimiento y el barrio. En la tarea del barrio, indica la cuadra, los extremos de la calle o el objeto que vas a revisar. Para Juan Díaz, entra primero en la localidad. [Cómo empezar](../docs/guia-rapida.md).

## Use the research

[Download the offline atlas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) · [District plans](field/) · [Full data and briefs](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip) · [File hashes](snapshot.json)

In the atlas, search for the issue number, place, street, OSM ID or proposed block. The [directory](field/locations.csv) lists all 1,394 rows. It distinguishes 582 possible locations from 812 rows that still need a location. A name match never establishes a legal boundary.

**En español** · Busca la tarea por número o por nombre. Sigue las fichas del corregimiento hasta una manzana concreta. Si no hay una ubicación fiable, empieza por contrastar el nombre con las fuentes. Revisa las [condiciones de uso](field/SOURCES.md) antes de construir.

[Seven worked examples in Spanish](examples.md) · [City coverage map](field/maps/zones/132.png) · [Atlas source](atlas/) · [Reuse by source](field/SOURCES.md)

The map colors describe evidence for building heights. Switch to the 3D status view in the atlas to see what has been modeled. The ZIP contains a local map for each of the 582 location leads and a research brief for **all** 1,394 tasks. For an unresolved name, use the wider district context until someone verifies its location.

## Modeling priorities

[Modeling strategy](../STRATEGY.md) · [Estrategia en español](../docs/estrategia.md) · [First walk for each area](../zones/)

Start with the **Panama Canal**, the two canal bridges and their approaches, Ciudad del Saber and the Amador Causeway. Model every building and its street entrance there and in Panamá Centro, Casco Antiguo, San Francisco, Coco del Mar, Costa del Este, Santa María, Paitilla and Calidonia. Include shops and workplaces, pedestrian links along La Peatonal, pavement materials, park paths, trees, grass, public entrances and changes in grade. These priorities describe the intended detail. Check the atlas for current coverage.

In the rest of the city, preserve individual landmarks, high-rises and malls. Use multiple local references to design varied families of ordinary buildings and streets. Mark provisional work as quick and leave a linked issue for each unfinished area. The [mapping skill](../.agents/skills/map-open-pty/SKILL.md#choose-the-amount-of-detail) explains the visual and performance checks.

**Metro entrances are a priority citywide.** Link the entrance to the adjacent sidewalk and transfer point. The [Metro epic #1575](https://github.com/Rolilink/open-pty/issues/1575) covers the future network, including platforms, tunnels, elevated tracks and accessible trips.

**En español** · Empieza por el Canal y la Calzada de Amador. Revisa cada edificio desde la calle. En los demás barrios identifica primero lo que hace diferente al lugar. Usa varias fotos para reconocer patrones, conserva los hitos y documenta lo que quede pendiente. Para el Metro, sigue cada acceso desde la acera.

## Claim a small piece

1. For example, open [San Miguelito](https://github.com/Rolilink/open-pty/issues/137) → [Amelia Denis de Icaza](https://github.com/Rolilink/open-pty/issues/162) → [Pan de Azúcar](https://github.com/Rolilink/open-pty/issues/181). Read the issue and any comments.
2. Identify one building, the two corners of a street segment, a crossing, a transit entrance or a source check. Comment with its location and exact feature IDs. Include neighboring tasks if the object continues across a boundary.
3. Follow the [mapping guide](../.agents/skills/map-open-pty/SKILL.md). Write `Refs #181` for this example, substituting your own barrio number. Attach evidence and note anything still uncertain. Leave the neighborhood open for the next block.

## Work directory

The six epics organize 37 corregimientos. The **1,201 barrio entries** include 862 in Panamá, 240 in San Miguelito and 99 in the western extension. The **193 additional localities** remain a separate category. The numbers count planning records. They do not measure 3D completion.

| Zone epic | Corregimientos | Barrios | Other localities | Views |
| --- | ---: | ---: | ---: | --- |
| [Panamá Centro #133](https://github.com/Rolilink/open-pty/issues/133) | 8 | 161 | 0 | [Gallery](../zones/panama-centro/) |
| [Casco Antiguo #134](https://github.com/Rolilink/open-pty/issues/134) | 3 | 7 | 0 | [Gallery](../zones/casco-antiguo/) |
| [Canal and west bank #135](https://github.com/Rolilink/open-pty/issues/135) | 3 | 149 | 32 | [Gallery](../zones/canal-y-oeste/) |
| [Panamá Este #136](https://github.com/Rolilink/open-pty/issues/136) | 9 | 420 | 89 | [Gallery](../zones/panama-este/) |
| [San Miguelito #137](https://github.com/Rolilink/open-pty/issues/137) | 9 | 240 | 0 | [Gallery](../zones/san-miguelito/) |
| [Panamá Norte #138](https://github.com/Rolilink/open-pty/issues/138) | 5 | 224 | 72 | [Gallery](../zones/panama-norte/) |

The 24 [view packages](../NEIGHBORHOODS.md) group nearby cameras. They can overlap. Follow the corregimiento boundary and the source ID when a place spans two packages.

## Panamá Centro

| Corregimiento | District | Barrios | Other localities | OSM boundary | Research |
| --- | --- | ---: | ---: | --- | --- |
| [La Exposición o Calidonia #139](https://github.com/Rolilink/open-pty/issues/139) | Panamá | 4 | 0 | [r11381614 v10](https://www.openstreetmap.org/relation/11381614/history/10) | [Plan and points](field/139/) |
| [Bella Vista #140](https://github.com/Rolilink/open-pty/issues/140) | Panamá | 11 | 0 | [r11381324 v11](https://www.openstreetmap.org/relation/11381324/history/11) | [Plan and points](field/140/) |
| [San Francisco #141](https://github.com/Rolilink/open-pty/issues/141) | Panamá | 25 | 0 | [r11381034 v16](https://www.openstreetmap.org/relation/11381034/history/16) | [Plan and points](field/141/) |
| [Curundú #142](https://github.com/Rolilink/open-pty/issues/142) | Panamá | 9 | 0 | [r11382004 v5](https://www.openstreetmap.org/relation/11382004/history/5) | [Plan and points](field/142/) |
| [Betania #143](https://github.com/Rolilink/open-pty/issues/143) | Panamá | 34 | 0 | [r11385188 v19](https://www.openstreetmap.org/relation/11385188/history/19) | [Plan and points](field/143/) |
| [Pueblo Nuevo #144](https://github.com/Rolilink/open-pty/issues/144) | Panamá | 20 | 0 | [r11385357 v15](https://www.openstreetmap.org/relation/11385357/history/15) | [Plan and points](field/144/) |
| [Río Abajo #145](https://github.com/Rolilink/open-pty/issues/145) | Panamá | 34 | 0 | [r11385307 v13](https://www.openstreetmap.org/relation/11385307/history/13) | [Plan and points](field/145/) |
| [Parque Lefevre #146](https://github.com/Rolilink/open-pty/issues/146) | Panamá | 24 | 0 | [r11380922 v18](https://www.openstreetmap.org/relation/11380922/history/18) | [Plan and points](field/146/) |

## Casco Antiguo

| Corregimiento | District | Barrios | Other localities | OSM boundary | Research |
| --- | --- | ---: | ---: | --- | --- |
| [San Felipe #147](https://github.com/Rolilink/open-pty/issues/147) | Panamá | 1 | 0 | [r11381880 v5](https://www.openstreetmap.org/relation/11381880/history/5) | [Plan and points](field/147/) |
| [El Chorrillo #148](https://github.com/Rolilink/open-pty/issues/148) | Panamá | 2 | 0 | [r11381891 v7](https://www.openstreetmap.org/relation/11381891/history/7) | [Plan and points](field/148/) |
| [Santa Ana #149](https://github.com/Rolilink/open-pty/issues/149) | Panamá | 4 | 0 | [r11381981 v14](https://www.openstreetmap.org/relation/11381981/history/14) | [Plan and points](field/149/) |

## Canal and west bank

| Corregimiento | District | Barrios | Other localities | OSM boundary | Research |
| --- | --- | ---: | ---: | --- | --- |
| [Ancón #150](https://github.com/Rolilink/open-pty/issues/150) | Panamá | 50 | 17 | [r11382233 v20](https://www.openstreetmap.org/relation/11382233/history/20) | [Plan and points](field/150/) |
| [Arraiján Centro #151](https://github.com/Rolilink/open-pty/issues/151) | Arraiján | 63 | 9 | [r11491018 v19](https://www.openstreetmap.org/relation/11491018/history/19) | [Plan and points](field/151/) |
| [Veracruz #152](https://github.com/Rolilink/open-pty/issues/152) | Arraiján | 36 | 6 | [r11364567 v13](https://www.openstreetmap.org/relation/11364567/history/13) | [Plan and points](field/152/) |

## Panamá Este

| Corregimiento | District | Barrios | Other localities | OSM boundary | Research |
| --- | --- | ---: | ---: | --- | --- |
| [Juan Díaz #153](https://github.com/Rolilink/open-pty/issues/153) | Panamá | 108 | 0 | [r11378663 v10](https://www.openstreetmap.org/relation/11378663/history/10) | [Plan and points](field/153/) |
| [Pedregal #154](https://github.com/Rolilink/open-pty/issues/154) | Panamá | 70 | 3 | [r11378457 v2](https://www.openstreetmap.org/relation/11378457/history/2) | [Plan and points](field/154/) |
| [Don Bosco #155](https://github.com/Rolilink/open-pty/issues/155) | Panamá | 48 | 0 | [r11378601 v6](https://www.openstreetmap.org/relation/11378601/history/6) | [Plan and points](field/155/) |
| [Las Mañanitas #156](https://github.com/Rolilink/open-pty/issues/156) | Panamá | 31 | 3 | [r11378321 v5](https://www.openstreetmap.org/relation/11378321/history/5) | [Plan and points](field/156/) |
| [Tocumen #157](https://github.com/Rolilink/open-pty/issues/157) | Panamá | 45 | 5 | [r11377914 v3](https://www.openstreetmap.org/relation/11377914/history/3) | [Plan and points](field/157/) |
| [24 de Diciembre #158](https://github.com/Rolilink/open-pty/issues/158) | Panamá | 24 | 12 | [r11377429 v8](https://www.openstreetmap.org/relation/11377429/history/8) | [Plan and points](field/158/) |
| [Pacora #159](https://github.com/Rolilink/open-pty/issues/159) | Panamá | 46 | 31 | [r11375677 v7](https://www.openstreetmap.org/relation/11375677/history/7) | [Plan and points](field/159/) |
| [San Martín #160](https://github.com/Rolilink/open-pty/issues/160) | Panamá | 0 | 22 | [r11375604 v3](https://www.openstreetmap.org/relation/11375604/history/3) | [Plan and points](field/160/) |
| [Las Garzas #161](https://github.com/Rolilink/open-pty/issues/161) | Panamá | 48 | 13 | [r11378525 v5](https://www.openstreetmap.org/relation/11378525/history/5) | [Plan and points](field/161/) |

## San Miguelito

| Corregimiento | District | Barrios | Other localities | OSM boundary | Research |
| --- | --- | ---: | ---: | --- | --- |
| [Amelia Denis de Icaza #162](https://github.com/Rolilink/open-pty/issues/162) | San Miguelito | 30 | 0 | [r11482516 v10](https://www.openstreetmap.org/relation/11482516/history/10) | [Plan and points](field/162/) |
| [Belisario Porras #163](https://github.com/Rolilink/open-pty/issues/163) | San Miguelito | 24 | 0 | [r11482888 v10](https://www.openstreetmap.org/relation/11482888/history/10) | [Plan and points](field/163/) |
| [José Domingo Espinar #164](https://github.com/Rolilink/open-pty/issues/164) | San Miguelito | 67 | 0 | [r11482967 v6](https://www.openstreetmap.org/relation/11482967/history/6) | [Plan and points](field/164/) |
| [Mateo Iturralde #165](https://github.com/Rolilink/open-pty/issues/165) | San Miguelito | 6 | 0 | [r8389284 v4](https://www.openstreetmap.org/relation/8389284/history/4) | [Plan and points](field/165/) |
| [Victoriano Lorenzo #166](https://github.com/Rolilink/open-pty/issues/166) | San Miguelito | 14 | 0 | [r8389112 v22](https://www.openstreetmap.org/relation/8389112/history/22) | [Plan and points](field/166/) |
| [Arnulfo Arias #167](https://github.com/Rolilink/open-pty/issues/167) | San Miguelito | 25 | 0 | [r11483078 v7](https://www.openstreetmap.org/relation/11483078/history/7) | [Plan and points](field/167/) |
| [Belisario Frías #168](https://github.com/Rolilink/open-pty/issues/168) | San Miguelito | 11 | 0 | [r10583752 v13](https://www.openstreetmap.org/relation/10583752/history/13) | [Plan and points](field/168/) |
| [Omar Torrijos #169](https://github.com/Rolilink/open-pty/issues/169) | San Miguelito | 31 | 0 | [r10583798 v18](https://www.openstreetmap.org/relation/10583798/history/18) | [Plan and points](field/169/) |
| [Rufina Alfaro #170](https://github.com/Rolilink/open-pty/issues/170) | San Miguelito | 32 | 0 | [r11483091 v5](https://www.openstreetmap.org/relation/11483091/history/5) | [Plan and points](field/170/) |

## Panamá Norte

| Corregimiento | District | Barrios | Other localities | OSM boundary | Research |
| --- | --- | ---: | ---: | --- | --- |
| [Las Cumbres #171](https://github.com/Rolilink/open-pty/issues/171) | Panamá | 56 | 3 | [r11480386 v10](https://www.openstreetmap.org/relation/11480386/history/10) | [Plan and points](field/171/) |
| [Ernesto Córdoba Campos #172](https://github.com/Rolilink/open-pty/issues/172) | Panamá | 78 | 1 | [r11403433 v9](https://www.openstreetmap.org/relation/11403433/history/9) | [Plan and points](field/172/) |
| [Alcalde Díaz #173](https://github.com/Rolilink/open-pty/issues/173) | Panamá | 38 | 4 | [r11479515 v8](https://www.openstreetmap.org/relation/11479515/history/8) | [Plan and points](field/173/) |
| [Chilibre #174](https://github.com/Rolilink/open-pty/issues/174) | Panamá | 35 | 11 | [r11480533 v15](https://www.openstreetmap.org/relation/11480533/history/15) | [Plan and points](field/174/) |
| [Caimitillo #175](https://github.com/Rolilink/open-pty/issues/175) | Panamá | 17 | 53 | [r11479836 v16](https://www.openstreetmap.org/relation/11479836/history/16) | [Plan and points](field/175/) |

## How to read the sources

The [INEC 2023 census directory](https://www.inec.gob.pa/publicaciones/Default3.aspx?ID_CATEGORIA=19&ID_PUBLICACION=1231) supplies the name and row references. Survey keys beginning with `b2-` point to Cuadro 2. Keys beginning with `p3-east-` and `p3-west-` point to the district tables in Cuadro 3. Entries marked (P) may cover only part of a settlement. The western extension includes Arraiján Centro and Veracruz. Elsewhere, a road, bridge or park can continue beyond the inventory.

A point or building with a matching name is a lead. Verify the location independently before assigning a street to a barrio. For an unresolved name, contribute a location check first. Do not draw neighborhood boundaries from nearest names or census totals.

[Machine-readable directory](areas.json) · [Project sources](../SOURCES.md) · [Contributor guide](../CONTRIBUTING.md)

OpenStreetMap boundaries and features use the project’s pinned 26 December 2026 extract. The `leads` count also includes [GeoNames](https://www.geonames.org/) matches under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The table lists the exact relation versions used. Historical PR and contributor links keep their original issue numbers.

## Check or rebuild this edition

The [snapshot manifest](snapshot.json) records both download hashes, the model revision used for comparison and the time of the issue check. Later edits to the live issues can change their titles or parents.

Run the following from the repository root. The test needs only Python 3.9 or newer. To reproduce the index, extract the research ZIP under `.cache/` and choose a new destination. The [builder](../scripts/field_index.py) checks the edition and the hash of every input before it copies the tables and maps. It adds street names, the first task and reviewed feature IDs to each block row.

```sh
python3 -m unittest discover -s scripts -p 'test_field_index.py'
python3 scripts/field_index.py .cache/Open-PTY .cache/field-copy
git diff --no-index -- research/field .cache/field-copy
```

A matching copy produces an empty diff. The [atlas build instructions](atlas/README.md) explain how to modify the interface while keeping the same dataset. For source changes, record the identifiers, evidence and date in the relevant issue. Keep incomplete observations marked as unresolved.
