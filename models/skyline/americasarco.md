# Puente de las Américas · Arco y accesos

This earlier study is preserved for comparison. The [active model by Gilberto Ramos](americas.md) supplies the steel and piers in the viewer and Godot export. The camera links below now show that model. For the original placement, levels of detail and build instructions, use [the earlier revision](https://github.com/Rolilink/open-pty/tree/6decd2cc4d75fa0c29d20e82be962b5cb5c89b7f).

[Issue #1580](https://github.com/Rolilink/open-pty/issues/1580) · [Z2 walk](../../zones/canal-y-oeste/Z2/) · [Editable Blender scene](americasarco.blend) · [GLB](americasarco.glb) · [Generator](americasarco.py) · [Sources](americasarco.sources.json)

The model follows the [four mapped road and walkway axes](../../public/decks.json). Follow the [west approach](https://rolilink.github.io/open-pty/map/#street-puentes-americasoeste), look at the [screen from beside the deck](https://rolilink.github.io/open-pty/map/#street-puentes-americasanden) and inspect a [pier from the water](https://rolilink.github.io/open-pty/map/#street-puentes-americaspie). Walkway cameras describe the model and imply no right of access.

## What to check

- The central arch spans about 352 m in this model. Thirteen paired support stations sit below the approach trusses and arch feet. Check bearing contact at both ends and clear views through the waterway.
- From a driver's perspective, compare the double yellow centre, gap, screen ribs, suspended lamps and open steel at the portals. The upper arch, main trusses and support positions persist at distance. Fine perforation detail, screens and steel connections simplify as the camera withdraws.
- The scene supplies steelwork and fittings. The road layer supplies both carriageway halves and the two walks exactly once. The export assigns the four ways to tile `-3_1` alongside the model, including the ends beyond that cell.
- Estimated details include footing immersion, steel dimensions, pavement elevation, lamp spacing and wire pitch. The far bank, rocky shore, vegetation and lower-road clearances still need a separate field comparison.

## Evidence and placement

The [register](americasarco.sources.json) names the OpenStreetMap features and credits 10 Mapillary frames and 2 Wikimedia Commons photographs. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -4939.12 m east, 2960.62 m south in project coordinates. Its vertical offset is -1.5 m. The highest vertex is 116.60 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z2-americasarco), [the approach](https://rolilink.github.io/open-pty/map/#street-puentes-americasarco) and [the detail](https://rolilink.github.io/open-pty/map/#street-puentes-americasarco-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
.venv-blender/bin/python -B models/skyline/americasarco.py
.venv-blender/bin/python -B scripts/check_blender.py americasarco
.venv-blender/bin/python -B scripts/native_lod.py --only americasarco
node scripts/check_sources.mjs
node --test scripts/americasarco.test.js scripts/canal_decks.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
