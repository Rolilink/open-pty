# La Peatonal in Santa Ana

This provisional [H4 street study](../../zones/casco-antiguo/H4/README.md) follows ten connected pedestrian ways on Avenida Central. It adds a finish to the retained city surface. The underlying streets, buildings and crossings stay in place.

## What is in the model

| Part | Extent | Basis |
| --- | ---: | --- |
| Pedestrian alignment | 876.0 m | The ten projected display lines in the [plan](peatonal.plan.json) |
| Herringbone | 472.2 m | Six ways tagged with paving stones. Color, bond scale and joint widths are estimates. |
| Fitted borders only | 208.3 m | Existing asphalt or unspecified surface retained |
| Other intervals | 195.5 m | Bends, approaches, crossings and narrow gaps. Some have plain transition pieces. |
| Street furniture | 6 groups | Estimated planters, slab seats and lamps. No surveyed locations claimed. |
| Planting and seating near the plaza | 8 palms and 7 benches | Tree and seat points in the extract. Species and orientation are estimates. Two seats and a tree were left out to keep paths clear. |

The herringbone and border-only intervals total 680.5 m. The 379 m² of plain transitions include margins alongside those intervals and add no linear coverage. The sidewalk clearance check covers the modeled furniture groups only. At least 1.61 m remains on each side within the fitted strip. Actual width, accessibility, door thresholds, lighting, tactile guidance and drainage still need a site check.

## How to check the scene

Open the [source register](peatonal.sources.json) beside the local viewer. The two Avenida Central views by Mónica J. Mora on Wikimedia Commons show [the paving, lights and tapered pots](https://commons.wikimedia.org/w/index.php?title=File%3AAvenida_Central_ciudad_de_Panam.jpg&oldid=809004837) and [a slab seat and rectangular planters](https://commons.wikimedia.org/w/index.php?title=File%3AAvenida_Central_ciudad_de_Panam%C3%A1_2018.jpg&oldid=1026464248). Both are CC BY-SA 4.0. Twelve Mapillary frames in the register provide neighborhood context. Some faces are obscured. The photos establish shape and color cues. They do not locate each item along the route.

Use `#H4-peatonal` for the alignment and `#H4-peatonaltramo` for the bend. At walking height, compare `#street-centro-peatonal` with `#street-centro-peatonal-detail`. Also check `#street-centro-peatonalplaza`, `#street-centro-peatonalpalma`, `#street-centro-peatonalsur` and `#street-centro-peatonalnorte`. Look along both sides of the planter, then check the contact between paving and the junction from above.

## Reproduce

From the repository root use the project's mapping Python environment for the first command and a Blender Python environment with bpy and Shapely 2.1 for geometry. Keep the pinned 26 December 2026 Panama extract in the usual local cache. The first command checks the registered plan against it. Use `--write` only when intentionally refreshing the plan.

```sh
python scripts/peatonal_plan.py
python models/skyline/peatonal.py
python scripts/check_blender.py peatonal
python scripts/native_lod.py --only peatonal
node scripts/check_sources.mjs
node --test scripts/east.test.js scripts/streets.test.js
npm run zones
npm run credits -- status
```

The generator samples the same strip triangles as the viewer. It fits the joints and transition pieces to that grade. Elevation is an estimate from the display terrain. Verify new fittings, missing entrances and the omitted crossings in [#1599](https://github.com/Rolilink/open-pty/issues/1599) before promoting this scene to detailed.

Geometry © Open PTY contributors, CC BY 4.0. Data © OpenStreetMap contributors, ODbL 1.0. The [project notices](../../LICENSING.md) and file headers describe the separate terms for inputs and code.
