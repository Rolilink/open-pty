# Naos · Bosque de Naos

[Issue #1592](https://github.com/Rolilink/open-pty/issues/1592) · [Z1 walk](../../zones/canal-y-oeste/Z1/) · [Editable Blender scene](naosbosque.blend) · [GLB](naosbosque.glb) · [Generator](naosbosque.py) · [Sources](naosbosque.sources.json)

The woodland follows eight vegetation or ground rings. The model includes 24 tagged tree positions, 203 estimated trees and 82 understory clusters. Inspect the path edges, roof clearances and beach before increasing crown size.

The four tagged positions n10011791142, n10226418649, n10226418651 and n10226418650 were left clear because of conflicts. Verify those locations before reintroducing them. The canopy, ages, species, sand and understory remain provisional. Keep the road, shelter, footpath and entrance masks when regenerating.

## Evidence and placement

The [register](naosbosque.sources.json) names the OpenStreetMap features and credits 16 Mapillary frames. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -1350 m east, 6095 m south in project coordinates. Its vertical offset is -0.055 m. The highest vertex is 31.17 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z1-naosbosque), [the approach](https://rolilink.github.io/open-pty/map/#street-amador-naosbosque) and [the detail](https://rolilink.github.io/open-pty/map/#street-amador-naosbosque-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 -B scripts/naos_plan.py --write
.venv-blender/bin/python -B models/skyline/naosbosque.py
.venv-blender/bin/python -B scripts/check_blender.py naosbosque
.venv-blender/bin/python -B scripts/native_lod.py --only naosbosque
node scripts/check_sources.mjs
node --test scripts/naos.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
