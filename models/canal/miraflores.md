# Esclusas de Miraflores · Casa de control

[Issue #1578](https://github.com/Rolilink/open-pty/issues/1578) · [Z3 walk](../../zones/canal-y-oeste/Z3/) · [Editable Blender scene](miraflores.blend) · [GLB](miraflores.glb) · [Generator](miraflores.py) · [Sources](miraflores.sources.json)

## Walk under the control house

Stand on the island and look through the two open arches. Move sideways until the third one comes into view. Its recessed back wall stays closed. The openings, window returns, eaves, monitor and stair cast their own shadows at close range. The long elevation and roof lantern should still read from across the lock.

The plan follows [w516775942](https://www.openstreetmap.org/way/516775942). Check the threshold against the [lock apron](../skyline/miracanal.md) at the illustrative 19.40 m level. The blind recess, deck, stair arrangement and proportions are interpretations of exterior photographs. The scene does not include an operating interior.

## Evidence and placement

The [register](miraflores.sources.json) names the OpenStreetMap features and credits 6 Wikimedia Commons photographs. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -7867.518 m east, -2932.746 m south in project coordinates. Its vertical offset is 19.4 m. The highest vertex is 40.42 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z3-miraflores), [the approach](https://rolilink.github.io/open-pty/map/#street-canal-miraflores) and [the detail](https://rolilink.github.io/open-pty/map/#street-canal-miraflores-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
.venv-blender/bin/python -B models/canal/miraflores.py
.venv-blender/bin/python -B scripts/check_blender.py miraflores
.venv-blender/bin/python -B scripts/native_lod.py --only miraflores
node scripts/check_sources.mjs
node --test scripts/miraflores.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
