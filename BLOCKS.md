# Neighborhood blocks

The [3D map](https://rolilink.github.io/open-pty/map/) loads these Blender meshes with the surrounding two-kilometre city tile. Pick a building to see the source of its height. Follow the contributor link to check its author, model, review stage and any matched photographs. Godot uses the same terrain, vertices and outlines.

## Plaza Mayor and four neighborhood studies

[Cathedral and doorways](models/skyline/cascocatedral.md) · [Square and bandstand](models/skyline/cascoplaza.md) · [Campus crossing](models/skyline/saberverde.md) · [Boulevard planting](models/skyline/mariaverde.md)

Start with a street corner. Walk past the entrance, look back along the pavement and compare both returns with the dated photos. The colored blocks use neighborhood examples for architectural detail. A reference taken nearby establishes a local pattern. Confirm the exact doorway, orientation, height, roof and adjoining walls before changing a building from `quick` to `detailed`.

Study | Provisional buildings | New tiles in this layer | Area photos | Next review
---|---:|---:|---|---
San Felipe | 431 | 4 | [12 frames](evidence/blocks/san-felipe.json) | [#1598](https://github.com/Rolilink/open-pty/issues/1598)
Santa Ana | 857 | 2 | [8 frames](evidence/blocks/santa-ana.json) | [#1599](https://github.com/Rolilink/open-pty/issues/1599)
Ciudad del Saber | 253 | 2 | [10 frames](evidence/blocks/saber.json) | [#1600](https://github.com/Rolilink/open-pty/issues/1600)
Santa María | 365 | 5 | [8 frames](evidence/blocks/santa-maria.json) | [#1601](https://github.com/Rolilink/open-pty/issues/1601)

The [inventory](scripts/coast_inventory.py) starts with the San Felipe and Santa Ana field tables. The last two rows cover bounded samples of Ancón and Juan Díaz. The sample windows use the project grid in metres. Counts exclude earlier owners, suppressed geometry, evidence holds and parts assigned to a parent. The cathedral and the octagonal bandstand have separate editable scenes. Counts measure selected OSM outlines. The tiles overlap other layers and the totals cannot measure city completion.

The 35 street cameras start near the photo coordinates. To avoid walls, the inspection eye can move up to 23.4 m to a nearby street while retaining the viewing direction. Three views without a clear position within 35 m were left out. Photo locations and contributor links stay in the registers. Current access and traffic conditions are unknown.

The [pavement register](src/coast-paving.json) separates OSM surface tags from estimated colors. The original local street geometry stays in place. Run `python3 -B scripts/coast_paving.py` after a source change and check the crossing paint against the asphalt from both approaches. Verify the plaza stones and the concrete sidewalk at the same time.

### Rebuild one area

Use the pinned extract and the [mapping environments](.agents/skills/map-open-pty/SKILL.md). Set `area` to `san-felipe`, `santa-ana`, `saber` or `santa-maria`. Keep the field tables and source registers alongside the scripts.

```sh
area=san-felipe
python3 -B scripts/coast_inventory.py "$area" --write
node scripts/centro_grade.mjs --blocks "$area"
.venv-blender/bin/python -B scripts/coast_blender.py "$area" --write --save
node --test scripts/blocks.test.js scripts/east.test.js
npm run credits -- status
```

The saved Blender tiles are local working files. Check the reopened faces and vertices, public tile hashes, inspector cameras, contributor map and the relevant [zone walk](zones/). If a building receives its own model, reserve its outline in the inventory, regenerate the block, and verify there is exactly one live owner.

## Canal approaches and El Chorrillo

These six groups add 1,734 provisional footprints. Each has a versioned outline, an individual credit record and links to photographs of the area. Street cameras start near the modeled fronts. Compare their rhythms and setbacks before assigning a photograph to one building. An OSM roof outline can also represent a shelter, ruin, canopy or support building. Treat unconfirmed access and heights as estimates.

| Study | Footprints | Reference set | Individual checks | What to inspect |
| --- | ---: | --- | --- | --- |
| [Perico and Flamenco](https://rolilink.github.io/open-pty/map/#Z1-calislas) | 35 | [7 frames](evidence/blocks/perico-flamenco.json) | [#1610](https://github.com/Rolilink/open-pty/issues/1610) | Corrugated halls, open shelters and marina awnings. |
| [El Chorrillo](https://rolilink.github.io/open-pty/map/#H4-calchorrillo) | 428 | [9 frames](evidence/blocks/el-chorrillo.json) | [#1609](https://github.com/Rolilink/open-pty/issues/1609) | Painted apartment galleries, projecting bays and breeze blocks. |
| [Balboa and the port](https://rolilink.github.io/open-pty/map/#Z1-calpuerto) | 863 | [8 frames](evidence/blocks/balboa-puerto.json) | [#1612](https://github.com/Rolilink/open-pty/issues/1612) | Civic arcades, porches, hangars and industrial sheds. |
| [Canal banks](https://rolilink.github.io/open-pty/map/#Z3-calriberas) | 282 | [8 frames](evidence/blocks/riberas.json) | [#1611](https://github.com/Rolilink/open-pty/issues/1611) | Separate low service buildings from neighboring homes. |
| [Amador mainland](https://rolilink.github.io/open-pty/map/#Z1-calamador) | 40 | [6 frames](evidence/blocks/amador-sur.json) | [#1610](https://github.com/Rolilink/open-pty/issues/1610) | Service bays, broad roofs and traces of former buildings. |
| [Southern approach to Gamboa](https://rolilink.github.io/open-pty/map/#Z4-calgamboa) | 86 | [6 frames](evidence/blocks/gamboa-sur.json) | [#1613](https://github.com/Rolilink/open-pty/issues/1613) | Low eaves, shade and setbacks. Building uses remain unknown. |

### Check the six Canal studies at street level

The Blender pass reads its generated entrance edges before baking. [The grade calculation](scripts/canal_entries.mjs) samples the two jambs and center of each low opening. It keeps a level roof, limits uphill burial and lowers the shared sill vertices toward the downhill pavement. The [regression](scripts/canal_ground.test.js) follows base edges across the ground triangles. Its opening test checks generated jambs against the displayed elevation function. The threshold rule is a modeling check. It cannot certify real-world accessibility or describe every awning and approach.

Run `node --test scripts/canal_ground.test.js scripts/blocks.test.js` after rebuilding. Keep the full set of study windows in the checks even if you regenerate one. Inspect the shaded waterfront returns on Perico, the civic arcades in Balboa and the uphill loading bays. The six ruins on the Amador mainland keep their mapped massing without an assumed tenant or active entrance.

The pavement register also adds 344 distinct ground ways with explicit OSM surface tags across the six areas. Rebuild with `python3 -B scripts/coast_paving.py` and check `node --test scripts/coast_paving.test.js`. The selection omits bridges, tunnels, motorways, covered ways and untagged materials.

The [selection windows](scripts/coast_inventory.py) clip the Ancón study to named samples. Balboa owns the 12 shared candidates at the Amador boundary. The [El Chorrillo survey](research/field/148/) supplies the full district table. Exclusions, prior owners and missing height evidence still apply. The Gamboa window covers the approach only.

Use the [single-area rebuild](#rebuild-one-area) with `perico-flamenco`, `amador-sur`, `balboa-puerto`, `el-chorrillo`, `riberas` or `gamboa-sur`. Confirm that a shared area change does not alter unrelated districts. The [marina](scripts/port_fronts.py), [Balboa](scripts/balboa_fronts.py) and [El Chorrillo](scripts/chorrillo_fronts.py) builders inherit the same height and footprint rules. Keep the area-level photo note in the ledger until a specific match can replace it.

## Calidonia and Bella Vista

[Calidonia from above](https://rolilink.github.io/open-pty/map/#C1-alturas) · [Edificio Medallón](https://rolilink.github.io/open-pty/map/#street-centro-medallon) · [Bella Vista](https://rolilink.github.io/open-pty/map/#C2-trama) · [El Cangrejo](https://rolilink.github.io/open-pty/map/#street-centro-mariadelcarmen)

| District | Already modeled, 3+ | New, 3+ | New context | Other prior models without levels | Unresolved | Below 3 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Calidonia | 174 | 290 | 19 | 3 | 40 | 466 |
| Bella Vista | 421 | 364 | 587 | 69 | 58 | 839 |

All 1,249 distinct outlines with at least three tagged levels have a model in the two districts. The 606 context models use estimated heights. They are outside that count. Neither this result nor the count of references measures how many real buildings in the city have been identified. The 98 unresolved outlines still use the base map. Most are low, small or specialized structures, or have insufficient height information.

The [batch ledger](models/blocks/centro.json) gives the OSM version of each selected building and its parts. The two Calidonia views of Edificio Medallón show the continuous gallery from opposite corners. On the approach from the southeast, the car camera points along the street even though its reported compass direction does not. The nearby intersection, roof form, end wall and successive camera positions establish the match. A second street shows a green building with a yellow end wall below a raised canopy. Five street fronts have [matched evidence](evidence/blocks/centro.json). Other faces are illustrative. Balcony depth, windows, colors and rail details are estimates.

The university outlines w596680787 and w226292339 share a perimeter. They disagree about three versus four levels. The dataset follows the existing tile owner w226292339 and its mapped parts. Do not add a second shell. The raised bridge w913228418 starts at level two, 6.4 m above the local model datum.

## Rebuild

Use the [mapping guide](.agents/skills/map-open-pty/SKILL.md) to screen references. Keep exact photograph IDs, digest, date, author, open terms, observations and matched IDs in the [evidence folder](evidence/blocks). The images stay outside Git. Record uncertainty, keep prior owners and rerun the source and credit checks when contributing a change.

From the repository root, use an environment with pyosmium and Shapely 2.1 for the first line, and Blender's bpy 5.3.1 with Shapely 2.1 for the third. Replace `centro` with the batch key from [the streaming index](src/block-tiles.json). The default source is the [pinned Panama extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf) in `.cache/panama-latest.osm.pbf`. The inventory verifies its SHA-256 digest.

```sh
python scripts/blocks_inventory.py centro
node scripts/centro_grade.mjs --blocks centro
python scripts/blocks_blender.py centro --save --write
node --test scripts/blocks.test.js
npm run credits -- status
```

Omit `--write` to stage the output under `.cache/blocks/`. With `--save`, each editable scene is reopened and compared to the exported mesh. An existing district or landmark owner takes priority. Check both layers when promoting a quick site. The test suite rejects duplicate ownership.

## Reading the numbers

* **Tagged** uses the maximum valid OSM level count across an outline and its contained parts. Each parent counts once, even when its sections have different rooflines. The height tag takes precedence on its own part. Otherwise one level is estimated at 3.2 m.
* **Height** means at least 9 m from a height tag with no usable level count. **Observed** means a separate visual estimate with matched open photographs. Neither is counted as a tagged floor count.
* **Context** keeps the existing OSM type estimate when both level count and measured height are missing. The initial western pass limited this treatment to selected classes of at least 60 m² and kept other uncounted outlines as **unresolved**. Subsequent full surveys include all sizes and keep unknown counts null. Missing levels may hide real high-rises.
* **Low** covers one or two mapped levels. **HeightLow** covers explicit height tags below 9 m without a level count.
* Boundaries use each valid polygon's interior representative point. The [older tower census](CENTRO.md), [corridor sample](STREETS.md) and this inventory have different scopes. Do not sum them.

Terrain follows [the published local grade](TERRAIN.md), including transport cuts. Sample the footprint perimeter at one metre or closer. The datum uses the midpoint of the range, raised on steep sites to keep the uphill edge at most 1.3 m above it. Ordinary foundations reach at least 40 cm below the low sample. Explicit raised passages retain the tagged opening. The modeled ground, exposed downhill walls and water levels remain estimates.

Geographic database and derived tiles © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. The original generator is CC0. Photo terms apply separately to the originals. No source imagery is distributed here.

## San Francisco

[Paitilla skyline](https://rolilink.github.io/open-pty/map/#C2-torres-sur) · [Alamar entrance](https://rolilink.github.io/open-pty/map/#street-centro-alamar-detail) · [Pacific Center](https://rolilink.github.io/open-pty/map/#C2-pacific-center) · [Multiplaza](https://rolilink.github.io/open-pty/map/#street-centro-multiplaza) · [Boca la Caja](https://rolilink.github.io/open-pty/map/#C2-boca)

**2,276 distinct outlines** in the district, including Paitilla, Punta Pacífica and Ocean Reef. The first pass retains 132 earlier assets and adds 2,144 Blender models to seven streaming tiles. Coverage measures the pinned building outlines only. Photographic accuracy, individual tower identification and public spaces need separate review.

| Height basis for new assets | Outlines |
| --- | ---: |
| At least three mapped levels | 123 |
| One or two mapped levels | 427 |
| Height under 9 m, levels unavailable | 4 |
| Visual estimate, levels unavailable | 24 |
| Type estimate, levels unavailable | 1,566 |

See the [ledger](models/blocks/francisco.json) for each outline, [evidence](evidence/blocks/francisco.json) for the matched camera positions and [source register](models/studies/francisco.sources.json) for the landmark library. Estimated profiles preserve unknown level counts. The two Dupont masses, upper portion of the red garage, and several partly screened tops need stronger side views. The low retail entrance at Bal Harbour and the Pacific Center dome are interpretations. The latter follows a separately selectable OSM roof part. The pedestrian link w1315963721 has an illustrative 4.5 m opening, unsuitable for navigation.

The [Blender library](models/studies/francisco.blend) and [self-contained GLB](models/studies/francisco.glb) contain the same 19 selected tower profiles and seven shopping complex outlines as the web tiles. These include six centers and a separate annex. Import one copy only. Inspect those meshes independently while the [street scene](https://rolilink.github.io/open-pty/map/#C2-francisco-oeste) supplies their surroundings. Their shapes are early studies. Preserve their individual profiles during later work.

For ordinary buildings, compare the Boca la Caja houses and Vía Porras shopfronts in the evidence file. The former mix narrow attached frontages, sheet roofs and colored walls. The latter include shop shade, darker canopies and warm pitched roofs. The generator varies those forms within the original footprint. Only the referenced blocks were sampled. Other streets need their own samples before assigning a local identity.

### Rebuild the district and library

Run from the repository root with the documented inventory and Blender environments. Use the same pinned PBF as the western study.

```sh
.cache/venv/bin/python -B scripts/blocks_inventory.py francisco --pbf .cache/panama-latest.osm.pbf
node scripts/centro_grade.mjs --blocks francisco
.venv-blender/bin/python -B scripts/blocks_blender.py francisco --write --save
.venv-blender/bin/python -B models/studies/francisco.py
node scripts/check_sources.mjs
node --test scripts/blocks.test.js
```

The generator reopens each tile, compares vertices and faces, then builds the library from those same objects. Keep the two named deliverables and source records. Leave intermediate tile scenes and private photographic copies outside Git.

## Coco del Mar

Start on [Avenida Cincuentenario](https://rolilink.github.io/open-pty/map/#C2-icon-tower)
in San Francisco. Avenida Centenario in Costa del Este and the route to
Puente Centenario are separate corridors.

The [street register](evidence/studies/cocomar.json) pairs 35 credited
Mapillary captures with 12 existing building IDs. All 12 now have individually
authored Blender geometry. The [editable study](models/studies/cocomar.blend),
[GLB](models/studies/cocomar.glb) and [source records](models/studies/cocomar.sources.json)
use the same vertices as the two district layers. Do not instance the study
on top of the city. Click a building to inspect its own record.

| Street segment | What to compare |
| --- | --- |
| [Baleares](https://rolilink.github.io/open-pty/map/#C2-baleares) to [Coco Bay](https://rolilink.github.io/open-pty/map/#street-centro-coco-bay) | Angled wall, scalloped balconies, tan spine and gate |
| [Icon Tower](https://rolilink.github.io/open-pty/map/#street-centro-icon-tower) to [DalMare](https://rolilink.github.io/open-pty/map/#street-centro-dalmare-detail) | Slotted garage and cobalt screen above a dark drive |
| [Victory Sport](https://rolilink.github.io/open-pty/map/#C2-victory-sport) and [Puntarenas](https://rolilink.github.io/open-pty/map/#street-centro-puntarenas-detail) | Brushed screen, rounded crown and open parking bands |
| [A19](https://rolilink.github.io/open-pty/map/#C2-a19) and [Riviera del Golf](https://rolilink.github.io/open-pty/map/#street-centro-riviera-detail) | Low pavilion beside the Wellness fins, double gallery, planted terraces |
| [Vision](https://rolilink.github.io/open-pty/map/#street-centro-vision-tower-detail) and [Coco Place](https://rolilink.github.io/open-pty/map/#C2-coco-place) | Amber vertical blade and the lower grid across the street |
| [Boutique Quartier](https://rolilink.github.io/open-pty/map/#street-centro-quartier-detail) and [Panorama](https://rolilink.github.io/open-pty/map/#C2-panorama) | Splayed parking slabs, corner louvers and a taller white shaft |

Eight models use the mapped height or storey count. Visible repetitions suggest
approximately 82 m for Baleares, 94 m for DalMare and 96 m for Vision.
A19 retains the 100 m plan and 26 mapped levels in the record. A separate
5.7 m pavilion represents the observed site. The curved garage belongs to
Victory Wellness. The charcoal planted blades south of Vision belong to Vita.

The [photo route from Panamá Viejo to Atlapa](zones/panama-centro/C2/CINCUENTENARIO.md)
links the updated views, five additional studies and their construction stages.
They supplement the district without increasing its count of OSM building outlines.

To reproduce, prepare the Centro and Francisco plans and grades as for the
district releases, bake both with `--write --save`, then run
`python models/studies/cocomar.py` in the Blender Python environment.
The generator reopens both tiles, verifies per-face materials and vertices,
and exports a self-contained model. See [the review guide](.agents/skills/map-open-pty/references/facade-review.md).

## Costa del Este

[Waterfront](https://rolilink.github.io/open-pty/map/#E1-pearl-este) · [Town Center](https://rolilink.github.io/open-pty/map/#E1-town-center) · [Atrio](https://rolilink.github.io/open-pty/map/#street-centro-atrio) · [San Lucas](https://rolilink.github.io/open-pty/map/#street-centro-san-lucas-detail) · [Residential blocks](https://rolilink.github.io/open-pty/map/#E1-jardines-este)

The eastern study covers Costa del Este and its approaches. It takes the
representative point of each eligible footprint in Parque Lefevre or Juan Díaz
inside the project's local window of 3,720 to 7,560 m east and 3,200 to 5,960 m
north. The exact half-open limits are in [the inventory](scripts/blocks_inventory.py).
This is a working boundary. Neither corregimiento is complete outside it.

| In the window | Prior models | 1–2 levels | 3+ levels | Low tagged height | Type estimate | Photo estimate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Juan Díaz | 18 | 1,036 | 19 | 1 | 27 | 0 |
| Parque Lefevre | 52 | 295 | 41 | 1 | 387 | 1 |

There are 1,808 new owners and 70 earlier ones. These are footprint counts.
A complex can include several wings. The [35 Blender studies](models/studies/costa-este.blend)
and [portable GLB](models/studies/costa-este.glb) reuse geometry from the three
tiles. Load either library separately to inspect it. Each mesh carries its OSM
identifier. The [register](evidence/blocks/costa-este.json) connects 40 study
and context locations to 65 Mapillary photos from 2015–2024.

| Compare | What to check |
| --- | --- |
| [Pearl](https://rolilink.github.io/open-pty/map/#street-centro-pearl-este-detail) and [Zeus](https://rolilink.github.io/open-pty/map/#street-centro-torre-zeus-detail) | Bowed slab edges, narrow blue wing, shaded arrival and vents in the three-level base. Pearl retains 242.2 m. |
| [50 levels](https://rolilink.github.io/open-pty/map/#street-centro-paseo-frames-detail) and [40 levels](https://rolilink.github.io/open-pty/map/#street-centro-paseo-gallery-detail) | Staggered lintels give way to a regular stack of galleries. No unverified names are assigned. |
| [Greenbay](https://rolilink.github.io/open-pty/map/#E1-greenbay) | One building owner contains two visible shafts. The second position and both heights of about 73 m are estimates. |
| [Town Center](https://rolilink.github.io/open-pty/map/#street-centro-town-center) and [its cinema side](https://rolilink.github.io/open-pty/map/#street-centro-town-center-detail) | Fourteen mapped parts and a small residual share an owner. A raised wing leaves 3.2 m clear. Compare staggered masonry with silver vertical fins. |
| [Pacífica Salud](https://rolilink.github.io/open-pty/map/#street-centro-pacifica-este-detail) and [Plaza 507](https://rolilink.github.io/open-pty/map/#street-centro-plaza507-detail) | The hospital glazing turns a corner. The plaza has a bowed blue shopfront. |

The shopping centers, towers and civic sites have distinct geometry. Obscured
sides, canopy depths, opening counts, the San Lucas roof and belfry split and
planting are interpretations. The older photographs predate some current
buildings. The Panama Design Center study follows its four stepped OSM parts.
The gated homes and service yards use observed neighborhood combinations
of roofs, colors and setbacks. Check current imagery before refining one house.

Reproduce with the pinned extract and the repository environments.

```sh
.cache/venv/bin/python -B scripts/blocks_inventory.py costa-este --pbf .cache/panama-latest.osm.pbf
node scripts/centro_grade.mjs --blocks costa-este
.venv-blender/bin/python -B scripts/blocks_blender.py costa-este --write --save
.venv-blender/bin/python -B models/studies/costa-este.py
node --test scripts/costa_este.test.js scripts/blocks.test.js
```

## Calidonia

[Walk the streets](zones/panama-centro/C1/) · [Blender library](models/studies/calidonia.blend) · [Portable GLB](models/studies/calidonia.glb) · [Evidence](evidence/blocks/calidonia.json) · [Inventory](models/blocks/calidonia.json)

The pinned Calidonia boundary contains 992 distinct building footprints in the
project. This pass adds 477 alongside 515 individual or earlier assets. Of the additions, 437
have one or two mapped levels, ten have low height tags and 30 use context
heights. The four streaming tiles include 26 buildings with mapped steps.
Coverage counts footprints once, even when a building has multiple parts.
It describes the December extract. Missing or recent construction can still
require a site survey.

The Blender library groups 16 individual studies, including the mosque,
museum, station entrances, places of worship, shops and public buildings.
Select an object by its OSM ID. For example, the Jama study preserves the
two 15 m minarets, the two-storey plate and the separate mapped dome outline.
The dome's 9.14 m peak is an estimate. At the museum the projecting cornice
fits within the two-level envelope. The four Metro entrances leave a clear
path beneath the canopy. Underground structures are outside the study.

The remaining 461 use the footprint, part and height rules with two local
sets of finishes. The larger service streets around La Exposición have
light overhangs, louvers and screened workshops. Older shopping streets
mix narrower shutters, shaded entrances and warmer plaster. The split at
local south coordinate 240 m controls visual variation only. Six Avenida
México kiosks retain provisional type heights. Tree cover and parked
vehicles obscure the stalls in the reviewed captures.

To rebuild from the pinned inputs, use the project environments on the
machine with the Panama extract and Blender Python installed.

```sh
.cache/venv/bin/python -B scripts/blocks_inventory.py calidonia --pbf .cache/panama-latest.osm.pbf
node scripts/centro_grade.mjs --blocks calidonia
.venv-blender/bin/python -B scripts/blocks_blender.py calidonia --write --save
.venv-blender/bin/python -B models/studies/calidonia.py
node --test scripts/calidonia.test.js scripts/calidonia_lots.test.js
```

Use the [source notes](SOURCES.md#calidonia-street-studies) before changing
a facade. Keep the Centro release in place as the first layer.

## Bella Vista

[Walk the streets](zones/panama-centro/C2/) · [Blender library](models/studies/bella-vista.blend) · [Portable GLB](models/studies/bella-vista.glb) · [Evidence](evidence/blocks/bella-vista.json) · [Inventory](models/blocks/bella-vista.json)

The 870 additions join 1,469 individual or earlier buildings in the pinned Bella Vista
boundary. The four streamed tiles have 812 low buildings with level counts,
11 low buildings with height tags, 45 height defaults and two photo-based
height estimates. Forty-one lots have stepped sections. The resulting
2,339 footprints are a count of the eligible snapshot. Buildings missing
from that source, newer construction and hidden facade details need a
separate survey.

### Where to look

- **Vía España.** Walk the scalloped facade of Plaza Concordia. Its two
  mapped skylights have estimated 8.15 m peaks. Compare the white shopping
  galleries near Hotel El Panamá and the seven entrances at Iglesia del
  Carmen and Vía Argentina. Each entrance has a sloping surface fitted to
  the estimated sidewalk at both ends.
- **Calle 50 and Vía Brasil.** The two glass studies have individual
  setbacks and changes of plane. The first keeps the two mapped Cubikos
  levels under a separate estimated 100 m mass by the Mercantil frontage.
  The second retains an outline tagged as construction. Photos show
  a glazed corner and three parking bands. The main peak is about 66 m.
  Both parcel matches and the upper plans need confirmation.
- **El Cangrejo and Transístmica.** Look for the gold screen at Newberry,
  the curved cream overhang at Sunrise, the showroom portal and the deep
  court at Plaza Las Veraneras. Plaza Linamar keeps its two mapped heights
  pending a clear street view. Buro Plaza, Cocos Plaza and the apparently
  empty lot at `w382508483` need more recent evidence.
- **Campus and garden streets.** The economics faculty has long shaded
  galleries. The school at `r17620065` carries its ridge around the open
  court. At Calle 43 the two levels of the chapel are independent of the
  estimated 13.8 m steeple.

The Blender and GLB libraries contain 42 editable studies from these tiles,
with the original IDs. Load either the standalone meshes or the streamed
buildings for those IDs. The remaining buildings use quicker geometry.
The [fronts along Vía Argentina](models/skyline/argentinafrentes.md), [toward Vía España](models/skyline/argentinaeste.md),
[on Calle Uruguay](models/skyline/uruguayfrentes.md) and [on Calles 47 to 49](models/skyline/uruguayeste.md) replace
76 quick or default buildings with separate models.
For an improvement, cite the [zone issue](https://github.com/Rolilink/open-pty/issues/19),
include the building ID and compare both directions of the same frontage.

### Rebuild Bella Vista

Use the pinned extract and the project environments. Run from the repository root.

```sh
.cache/venv/bin/python -B scripts/blocks_inventory.py bella-vista --pbf .cache/panama-latest.osm.pbf
node scripts/centro_grade.mjs --blocks bella-vista
.venv-blender/bin/python -B scripts/blocks_blender.py bella-vista --write --save
.venv-blender/bin/python -B models/studies/bella-vista.py
node --test scripts/bella_vista_lots.test.js
```

Compare the [source notes](SOURCES.md#bella-vista-street-studies) before changing heights or asset ownership.

## Crossing Vía España at Plaza Concordia

The [covered bridge and stairs](models/skyline/concordia.md) connect the street to the upper entrance of the Bella Vista mall. Look for the turn toward the bus stop, the curved teal ribs and the narrower stair on the other side. See [the C2 walk](zones/panama-centro/C2/) and the [six reference photographs](models/skyline/concordia.sources.json). The model keeps the original two-storey mall and adds no building footprints.

## Parque Omar

The [park guide](models/skyline/omar.md) links four terrain-following scenes, an editable skate pavilion and the open references. The main loop covers 3.29 km. The views in [C2](zones/panama-centro/C2/README.md#parque-omar) include the Vía Porras approach, courts, playgrounds and paths. The southern pavilion belongs to the existing San Francisco mesh. The same tile has nine other foundation adjustments for the new grades.

## Atlapa interchange

The [junction guide](models/skyline/atlapa.md) covers 14 directed ways at the boundary of C2 and C4. The model joins the avenue, return loop and shoulders to the crossings and preserves both existing motorway carriageways. The convention centre and toll roof have separate building records.

## Centro de Convenciones Atlapa

[The editable study](models/studies/atlapahall.blend) and [portable GLB](models/studies/atlapahall.glb) group four existing San Francisco sites. The ochre gallery and white hall share a single building owner. The two parking roofs and toll roof stay separate. See [C2](zones/panama-centro/C2/README.md#centro-de-convenciones-atlapa) for the streets and [C4](zones/panama-centro/C4/README.md#enlace-de-atlapa) for the elevated approaches.

The gallery has two mapped levels and the tall hall four. The visible bays in two rectilinear views suggest about 12.8 m and 30 m respectively. The toll roof reaches an estimated 9.6 m above its model origin. Each parking roof keeps its 4 m height tag. The appearance, number of booths, lanes, islands and structural dimensions are illustrative. Do not use this model for navigation or clearances.

To rebuild after the San Francisco inventory and grade step, run `python scripts/blocks_blender.py francisco --write --save` followed by `python models/studies/atlapahall.py` in the Blender environment. Run `node --test scripts/atlapahall.test.js` to check the saved polygons, 15 passages, evidence and tagged levels.

## Paseo del Mar

The [crossing guide](models/skyline/paseomar.md) covers two road decks, both sidewalks, four road approaches and nine connecting paths by Río Matías Hernández. [E1](zones/panama-este/E1/README.md#paseo-del-mar) includes a view at each side of the bridge and the western garden strip. These are improvements to streets and paths. They leave the building totals unchanged.

## Paseo del Mar towers

[Two tower studies](models/studies/paseotorres.py) replace the earlier geometry in the same two district records. Matisse has a deep vehicle court, wave screen and separate balcony returns. Regalia has a recessed lobby, a five-level step at the crown and curved balconies between blue glazed bays. Compare the [street and aerial views in E1](zones/panama-este/E1/README.md#paseo-del-mar-towers) with the [14 photos](evidence/studies/paseotorres.json). Open the [Blender file](models/studies/paseotorres.blend) or the [portable GLB](models/studies/paseotorres.glb) to inspect the parts. Building totals stay unchanged.

## Curundú and western Ancón

685 new building records in the marked area. 7 previously mapped sites retain their existing geometry. 9 studies have editable Blender and GLB files. The market has blue edging above ochre shutters. School galleries, loading doors, open fuel islands and La Locería balcony rails use separate geometry. Heights without measurements, wall returns, colors and bay spacing are estimates.

[Open the C3 camera list](zones/panama-centro/C3/README.md) · [Blender](models/studies/curundu-ancon.blend) · [GLB](models/studies/curundu-ancon.glb) · [21 Mapillary views](evidence/blocks/curundu-ancon.json) · [Credits](credits/changes/curundu-ancon.json)

The shared [boundary](scripts/centro_north.py) follows an approximate red outline, closed at the northern gap and the cropped eastern margin. The selector assigns an entire footprint by its interior point, skips earlier models and does not trim buildings along the line.

## La Locería and La Alameda

2,575 new building records in the marked area. 66 previously mapped sites retain their existing geometry. 10 studies have editable Blender and GLB files. Siglo XXI follows the bends of the interchange. A curved balcony marks Panamá Plaza. The grassy slope below Plaza Dos Mares meets a raised walk. Heights without measurements, wall returns, colors and bay spacing are estimates.

[Open the C3 camera list](zones/panama-centro/C3/README.md) · [Blender](models/studies/betania-sur.blend) · [GLB](models/studies/betania-sur.glb) · [21 Mapillary views](evidence/blocks/betania-sur.json) · [Credits](credits/changes/betania-sur.json)

## El Dorado and Los Ángeles

2,099 new building records in the marked area. The 43 prior sites keep their building shapes. Four have updated foundation depths. 14 studies have editable Blender and GLB files. Rebuild three mall volumes from current sources. Refit 26 earlier buildings to terrain without the old mall pad. Heights without measurements, wall returns, colors and bay spacing are estimates.

[Open the C3 camera list](zones/panama-centro/C3/README.md) · [Blender](models/studies/el-dorado.blend) · [GLB](models/studies/el-dorado.glb) · [35 Mapillary views](evidence/blocks/el-dorado.json) · [Credits](credits/changes/el-dorado.json)

The earlier El Dorado study is on hold. The Node authoring list included its terrain pad while the released viewer excluded it. The terrain sampler now drops held sites. Four earlier Centro buildings and 22 southern Betania buildings have corrected elevations or footing depths. Their outlines, floor counts, faces and materials are unchanged. These are corrections and do not add to coverage.

## Central Betania

1,851 new building records in the marked area. 11 previously mapped sites retain their existing geometry. 12 studies have editable Blender and GLB files. Camino Real has a recessed balcony stack. The rounded parapets at Winifel and the dark bays at Vistaclub break up the residential blocks. Heights without measurements, wall returns, colors and bay spacing are estimates.

[Open the C3 camera list](zones/panama-centro/C3/README.md) · [Blender](models/studies/betania-centro.blend) · [GLB](models/studies/betania-centro.glb) · [24 Mapillary views](evidence/blocks/betania-centro.json) · [Credits](credits/changes/betania-centro.json)

## Northern Betania

2,191 new building records in the marked area. 27 previously mapped sites retain their existing geometry. 7 studies have editable Blender and GLB files. A double arch and a yellow canopy mark San Antonio de Padua. Santa María has a square bell tower above a shaded porch. Heights without measurements, wall returns, colors and bay spacing are estimates.

[Open the C3 camera list](zones/panama-centro/C3/README.md) · [Blender](models/studies/betania-norte.blend) · [GLB](models/studies/betania-norte.glb) · [15 Mapillary views](evidence/blocks/betania-norte.json) · [Credits](credits/changes/betania-norte.json)

The church references date to November 2015. Both church heights are estimates. The other selected captures date to January 2024.

## Condado del Rey and the university edge

76 new building records in the marked area. 2 previously mapped sites retain their existing geometry. 20 studies have editable Blender and GLB files. Two 34-storey towers share a five-level deck. A chamfered glass office wing and warm balcony stacks at Rokas distinguish adjacent streets. Heights without measurements, wall returns, colors and bay spacing are estimates.

[Open the C3 camera list](zones/panama-centro/C3/README.md) · [Blender](models/studies/condado-sur.blend) · [GLB](models/studies/condado-sur.glb) · [33 Mapillary views](evidence/blocks/condado-sur.json) · [Credits](credits/changes/condado-sur.json)

The 2024 views show construction at the east end. Tower 500's final finish and the curved guards at Green Park are estimates. The 15 blocks listed in `INFERRED` in `scripts/north_towers.py` have family studies only. Their individual facades remain open for review.

## Pueblo Nuevo and Hato Pintado

2,313 new building records in the marked area. 61 previously mapped sites retain their existing geometry. 14 studies have editable Blender and GLB files. Open shop galleries, perforated screens and the checkerboard face of Edificio Bolívar distinguish the commercial frontages. Heights without measurements, wall returns, colors and bay spacing are estimates.

[Open the C3 camera list](zones/panama-centro/C3/README.md) · [Blender](models/studies/pueblo-nuevo.blend) · [GLB](models/studies/pueblo-nuevo.glb) · [29 Mapillary views](evidence/blocks/pueblo-nuevo.json) · [Credits](credits/changes/pueblo-nuevo.json)

The gallery lengths, interior parking levels and colors behind the screens are approximate. Adjacent elevated transit is a separate structure.

## Victoriano Lorenzo and Mateo Iturralde

1,691 new building records in the marked area. 3 previously mapped sites retain their existing geometry. 12 studies have editable Blender and GLB files. The raised Line 2 station, El Fuerte parking arcade, both Paris wings and Multi-18 galleries give shape to the main junction. Heights without measurements, wall returns, colors and bay spacing are estimates.

[Open the S1 camera list](zones/san-miguelito/S1/README.md) · [Blender](models/studies/victoriano-lorenzo.blend) · [GLB](models/studies/victoriano-lorenzo.glb) · [30 Mapillary views](evidence/blocks/victoriano-lorenzo.json) · [Credits](credits/changes/victoriano-lorenzo.json)

The selection includes 39 buildings in Mateo Iturralde. The 18.3 m station envelope, supports, retail openings and gallery colors are illustrative estimates. Road clearance is a visual test, not an engineering measurement.

## Western Río Abajo

1,510 new building records in the marked area. 18 previously mapped sites retain their existing geometry. 7 studies have editable Blender and GLB files. Paired curved balconies at Terrano Plaza look down toward a sloping road. The yellow and red bays turn the corner at Plaza Fanny. Heights without measurements, wall returns, colors and bay spacing are estimates.

[Open the C4 camera list](zones/panama-centro/C4/README.md) · [Blender](models/studies/rio-abajo-oeste.blend) · [GLB](models/studies/rio-abajo-oeste.glb) · [25 Mapillary views](evidence/blocks/rio-abajo-oeste.json) · [Credits](credits/changes/rio-abajo-oeste.json)

The retaining wall by the road is outside the building outline and remains for the street pass. King's Point keeps a quick model based on its five mapped floors. Visible approaches did not establish its facade.

## Eastern Río Abajo

1,841 new building records in the marked area. 17 previously mapped sites retain their existing geometry. 10 studies have editable Blender and GLB files. Three upper arches at Banco Nacional stand above a blue canopy. The parish gate and recessed mall fronts follow the street edge. Heights without measurements, wall returns, colors and bay spacing are estimates.

[Open the C4 camera list](zones/panama-centro/C4/README.md) · [Blender](models/studies/rio-abajo-este.blend) · [GLB](models/studies/rio-abajo-este.glb) · [34 Mapillary views](evidence/blocks/rio-abajo-este.json) · [Credits](credits/changes/rio-abajo-este.json)

The automatic search found partial views of the industrial yards. Hidden service walls, gate spacing and roof rises remain approximate. The frontages keep their tagged floor counts, including the single storey at El Satélite.

## Parque Lefevre and the Panamá Viejo approach

671 new building records in the marked area. 193 previously mapped sites retain their existing geometry. 11 studies have editable Blender and GLB files. The white tower at Plaza España I rises above a two-storey podium beside the red balconies of Victoriano Lorenzo. Heights without measurements, wall returns, colors and bay spacing are estimates.

[Open the C4 camera list](zones/panama-centro/C4/README.md) · [Blender](models/studies/parque-lefevre.blend) · [GLB](models/studies/parque-lefevre.glb) · [36 Mapillary views](evidence/blocks/parque-lefevre.json) · [Credits](credits/changes/parque-lefevre.json)

The tower estimate is 38.4 m, based on approximately twelve levels seen in two views. The separate podium keeps the recorded two levels. The selected boundary cuts through the approach to Panamá Viejo.

## Betania and Pueblo Nuevo · Streets

2,812 OpenStreetMap ways covering 303.5 km of streets and paths inside the selected area. The layer includes 267 crossing locations and 45 transit stops. The elevated lanes at Ricardo J. Alfaro keep open space between supports. The revised grade at crossings, deeper shelter seats and broader crowns follow the photo review. The yellow separator is on the two-way approach near Súper 99. The neighboring one-way carriageway retains white dashes. Heights of decks, road widths and sidewalk cross sections are estimates. The 10,057 generic plants and lights have no surveyed node. Mapped fixtures keep their source IDs and versions.

[Street cameras](zones/panama-centro/C3/README.md) · [Betania and the western approach](models/curbs/occidente.json) · [9 photo references](evidence/curbs/occidente.json) · [Pueblo Nuevo](models/curbs/pueblo.json) · [5 photo references](evidence/curbs/pueblo.json) · [Credits](credits/changes/calles-betania-pueblo.json)

### How to update street details

Use the pinned extract with the project Python environment. Run `python scripts/north_streets.py --pbf .cache/panama-latest.osm.pbf` to check the published layers. For an intentional update, append `--write` followed by one or more group IDs from `src/curb-tiles.json`. This recalculates fixture clearance against the neighboring blocks and checks unchanged groups.

Each key under `ways` is the original row index in the city tile. A road may consist of several rows. The last value identifies its OSM way. A mapped object in `items` ends in the source node ID and version. Two zeroes identify visual estimates. Keep placement off intersections, building footprints, water, existing paths and known driveways. Do not infer a painted crossing from a crossing node alone.

Run `node --test scripts/north_streets.test.js`, inspect views at street level and from above, and update the evidence register, the zone page and credits. Changing the shared geometry code changes the digest of each affected group.

## San Miguelito · Streets

399 OpenStreetMap ways covering 41.0 km of streets and paths inside the selected area. The layer includes 22 crossing locations and 9 transit stops. Around Domingo Díaz, the road deck, station and walkways are independent. Two adjoining road segments carry the estimated slope of the Multi-18 crossing. At the bus stop, the pedestrian deck crosses the through lanes above the shelter approach. Heights of decks, road widths and sidewalk cross sections are estimates. The 993 generic plants and lights have no surveyed node. Mapped fixtures keep their source IDs and versions.

[Street cameras](zones/san-miguelito/S1/README.md) · [San Miguelito interchange](models/curbs/miguelito.json) · [6 photo references](evidence/curbs/miguelito.json) · [Credits](credits/changes/calles-miguelito.json)

## Río Abajo and Parque Lefevre · Streets

971 OpenStreetMap ways covering 105.9 km of streets and paths inside the selected area. The layer includes 36 crossing locations and 32 transit stops. Río Abajo adds a retaining wall, driveway break and railing at Terrano Plaza. The pedestrian crossing near Súper 99 follows both switchbacks under a blue canopy. Two estimated landing supports supplement the compiled source layer. The shared street mesh measures the slope across and along the roadway separately. All four street registers now point to the updated renderer. Heights of decks, road widths and sidewalk cross sections are estimates. The 5,168 generic plants and lights have no surveyed node. Mapped fixtures keep their source IDs and versions.

[Street cameras](zones/panama-centro/C4/README.md) · [Río Abajo and Parque Lefevre](models/curbs/rio.json) · [10 photo references](evidence/curbs/rio.json) · [Credits](credits/changes/calles-rio-lefevre.json)

## Bridge approaches in Betania and western Panamá

Nine elevated road segments meet sixteen approaches. The ramps extend onto the adjoining road instead of climbing to full height inside the bridge outline. References cover Ricardo J. Alfaro, two crossings on Simón Bolívar, Calle 80 B Oeste and Avenida de la Amistad. The road connections come from OpenStreetMap. The terrain model cannot resolve the height of each deck. Approach slopes, girders, retaining faces and the grassy bank at Camino de Cruces are visual estimates.

[Profiles](src/west_approaches.js) · [Photo register](evidence/curbs/occidente.json) · [Credits](credits/changes/accesos-betania.json) · [Street views](zones/panama-centro/C3/README.md)

## S1 · Amelia Denis de Icaza

2,848 new building records include 8 individually modeled sites. 2,840 use procedural details inside the mapped outlines. 963 new OSM ways and 39 extensions. 121.2 km of estimated sidewalk strips, counting both sides. Road widths, deck heights, planting, lights and untagged furniture are approximations. ESA WorldCover 2021 classes supply the surrounding terrain.

Look for the bend in the Midtown storefront, the blind end of Aviñón Towers and the contrasting window banks at Limajo. The blue pedestrian bridge follows two switchbacks with level landings. The 31 stair paths retain their mapped axes. The individual risers and the grass medians are estimates.

The approximately 61 m Aviñón height and the Plaza Verbo massing are visual estimates. The old station hold remains in force. Seven of eight candidate recreation surfaces were deferred where a level slab would cut too far into the ground.

Follow [issue #22](https://github.com/Rolilink/open-pty/issues/22). The [building register](models/blocks/amelia.json) links to the [reviewed views](evidence/blocks/amelia.json). Rebuild the editable studies with `python models/studies/amelia.py` after the Blender tile pass.
