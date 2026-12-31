# Neighborhood blocks

The [3D map](https://rolilink.github.io/open-pty/) loads these Blender meshes with the surrounding two-kilometre city tile. Pick a building to see the source of its height. Follow the contributor link to check its author, model, review stage and any matched photographs. Godot uses the same terrain, vertices and outlines.

## Calidonia and Bella Vista

[Calidonia from above](https://rolilink.github.io/open-pty/#C1-alturas) · [Edificio Medallón](https://rolilink.github.io/open-pty/#street-centro-medallon) · [Bella Vista](https://rolilink.github.io/open-pty/#C2-trama) · [El Cangrejo](https://rolilink.github.io/open-pty/#street-centro-mariadelcarmen)

| District | Already modeled, 3+ | New, 3+ | New context | Other prior models without levels | Unresolved | Below 3 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Calidonia | 144 | 320 | 19 | 3 | 40 | 466 |
| Bella Vista | 400 | 385 | 647 | 7 | 60 | 839 |

All 1,249 distinct outlines with at least three tagged levels have a model in the two districts. The 666 context models use estimated heights. They are outside that count. Neither this result nor the count of references measures how many real buildings in the city have been identified. The 100 unresolved outlines still use the base map. Most are low, small or specialized structures, or have insufficient height information.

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
* **Context** preserves the existing OSM building-type estimate for selected building classes without levels or heights and at least 60 m² in plan. It changes the shape and façade treatment, without establishing a floor count. **Unresolved** covers other uncounted outlines. Missing levels may hide real high-rises.
* Boundaries use each valid polygon's interior representative point. The [older tower census](CENTRO.md), [corridor sample](STREETS.md) and this inventory have different scopes. Do not sum them.

Terrain follows [the published local grade](TERRAIN.md), including transport cuts. Sample the footprint perimeter at one metre or closer. The datum uses the midpoint of the range, raised on steep sites to keep the uphill edge at most 1.3 m above it. Ordinary foundations reach at least 40 cm below the low sample. Explicit raised passages retain the tagged opening. The modeled ground, exposed downhill walls and water levels remain estimates.

Geographic database and derived tiles © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. The original generator is CC0. Photo terms apply separately to the originals. No source imagery is distributed here.
