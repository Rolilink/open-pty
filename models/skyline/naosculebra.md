# Naos · Punta Culebra y la terminal

[Issue #1592](https://github.com/Rolilink/open-pty/issues/1592) · [Z1 walk](../../zones/canal-y-oeste/Z1/) · [Editable Blender scene](naosculebra.blend) · [GLB](naosculebra.glb) · [Generator](naosculebra.py) · [Sources](naosculebra.sources.json)

Compare the open entry gate with the screen wall behind it. Walk toward the museum pavilions and check where the pale aprons turn into the aquarium, dome, terminal and Touch Q entrances. The tapered shoulders account for slopes at both sides of the openings.

These 21 structures are provisional. The gate profile, screens, terminal and dome openings need closer views. The narrow strip on the water is the retained way w660810368. It lies outside this model. Check the supporting structure independently. See [#1593](https://github.com/Rolilink/open-pty/issues/1593).

## Evidence and placement

The [register](naosculebra.sources.json) names the OpenStreetMap features and credits 11 Mapillary frames. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -962 m east, 6417 m south in project coordinates. Its vertical offset is -0.045 m. The highest vertex is 6.82 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z1-naosculebra), [the approach](https://rolilink.github.io/open-pty/map/#street-amador-naosculebra) and [the detail](https://rolilink.github.io/open-pty/map/#street-amador-naosculebra-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 -B scripts/naos_plan.py --write
.venv-blender/bin/python -B models/skyline/naosculebra.py
.venv-blender/bin/python -B scripts/check_blender.py naosculebra
.venv-blender/bin/python -B scripts/native_lod.py --only naosculebra
node scripts/check_sources.mjs
node --test scripts/naos.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
