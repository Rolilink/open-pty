# Naos · La Playita y los alquileres

[Issue #1592](https://github.com/Rolilink/open-pty/issues/1592) · [Z1 walk](../../zones/canal-y-oeste/Z1/) · [Editable Blender scene](naosplayita.blend) · [GLB](naosplayita.glb) · [Generator](naosplayita.py) · [Sources](naosplayita.sources.json)

Follow the parking stripes around the low curb and bollards to the courtyard. The three-level block has a continuous gallery, pale ledges and shaded doors. Compare the thinner sheet eave with the raised tile courses at the restaurant. On the service side, look for a grille, exposed ladder, canopy feet and rental equipment.

Six footprints belong to this group. The courtyard route is an estimated 1.1 m wide. The curb remains roughly 12 cm high. The opening locations, parking divisions, roof and service equipment details are estimates. Do not infer wheelchair access or assign an occupant to the stepped footprint.

## Evidence and placement

The [register](naosplayita.sources.json) names the OpenStreetMap features and credits 8 Mapillary frames. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -1090 m east, 6124 m south in project coordinates. Its vertical offset is -0.15 m. The highest vertex is 13.65 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z1-naosplayita), [the approach](https://rolilink.github.io/open-pty/map/#street-amador-naosplayita) and [the detail](https://rolilink.github.io/open-pty/map/#street-amador-naosplayita-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 -B scripts/naos_plan.py --write
.venv-blender/bin/python -B models/skyline/naosplayita.py
.venv-blender/bin/python -B scripts/check_blender.py naosplayita
.venv-blender/bin/python -B scripts/native_lod.py --only naosplayita
node scripts/check_sources.mjs
node --test scripts/naos.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
