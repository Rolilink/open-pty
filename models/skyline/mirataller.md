# Miraflores · Talleres y pabellones

[Issue #1578](https://github.com/Rolilink/open-pty/issues/1578) · [Z3 walk](../../zones/canal-y-oeste/Z3/) · [Editable Blender scene](mirataller.blend) · [GLB](mirataller.glb) · [Generator](mirataller.py) · [Sources](mirataller.sources.json)

## Provisional service buildings

Eight footprints along the crest have distinct rooflines and doors. The longer pavilion has a projecting roof and a band of upper vents. Check the service steps and door thresholds against the [terrace](miraloma.md) at the estimated 20.21 m level.

These are provisional exteriors. The distant views establish broad patterns but leave roof penetrations, materials, individual entrances and heights uncertain. [Issue #1579](https://github.com/Rolilink/open-pty/issues/1579) tracks the replacements. Match each entry to its own footprint in the [shared plan](miraloma.plan.json) before promoting it to detailed coverage.

[w477886487](https://www.openstreetmap.org/way/477886487) · [w477886489](https://www.openstreetmap.org/way/477886489) · [w477886492](https://www.openstreetmap.org/way/477886492) · [w1113407513](https://www.openstreetmap.org/way/1113407513) · [w1113407514](https://www.openstreetmap.org/way/1113407514) · [w1113415339](https://www.openstreetmap.org/way/1113415339) · [w1113432894](https://www.openstreetmap.org/way/1113432894) · [w1113432895](https://www.openstreetmap.org/way/1113432895)

## Evidence and placement

The [register](mirataller.sources.json) names the OpenStreetMap features and credits 8 Mapillary frames and 4 Wikimedia Commons photographs. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -7900 m east, -3135 m south in project coordinates. Its vertical offset is 16.9 m. The highest vertex is 25.99 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z3-mirataller), [the approach](https://rolilink.github.io/open-pty/map/#street-canal-mirataller) and [the detail](https://rolilink.github.io/open-pty/map/#street-canal-mirataller-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 scripts/miraloma_plan.py --write
.venv-blender/bin/python -B models/skyline/mirataller.py
.venv-blender/bin/python -B scripts/check_blender.py mirataller
.venv-blender/bin/python -B scripts/native_lod.py --only mirataller
node scripts/check_sources.mjs
node --test scripts/miraflores_arrival.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
