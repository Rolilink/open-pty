# Miraflores · Cine junto al mirador

[Issue #1578](https://github.com/Rolilink/open-pty/issues/1578) · [Z3 walk](../../zones/canal-y-oeste/Z3/) · [Editable Blender scene](miracine.blend) · [GLB](miracine.glb) · [Generator](miracine.py) · [Sources](miracine.sources.json)

## Look across the forecourt

The curved corner and tall glass wall face the arrival road. Look [up at the glass return](https://rolilink.github.io/open-pty/map/#street-canal-miraventanales) and compare the [street approach](https://rolilink.github.io/open-pty/map/#street-canal-mirabulevar). Follow the recessed glazing under the projecting canopy to a pair of doors at an estimated 8.46 m. Inspect the return of the door jambs, the change from solid wall to glass, the lights and the turn up to the visitor terrace. The wall behind the arcade needs to stay clear of the inclined walk.

The plan follows [w854961024](https://www.openstreetmap.org/way/854961024). Its identification as a cinema is inferred from the dated views near the entrance. Confirm it with another clear, recent sign before adding lettering. The threshold level, unseen elevations and roof are estimates. Only the exterior is modeled.

## Evidence and placement

The [register](miracine.sources.json) names the OpenStreetMap features and credits 5 Mapillary frames. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -7760 m east, -3005 m south in project coordinates. Its vertical offset is 6.5 m. The highest vertex is 32.30 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z3-miracine), [the approach](https://rolilink.github.io/open-pty/map/#street-canal-miracine) and [the detail](https://rolilink.github.io/open-pty/map/#street-canal-miracine-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
.venv-blender/bin/python -B models/skyline/miracine.py
.venv-blender/bin/python -B scripts/check_blender.py miracine
.venv-blender/bin/python -B scripts/native_lod.py --only miracine
node scripts/check_sources.mjs
node --test scripts/miraflores_arrival.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
