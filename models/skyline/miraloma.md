# Miraflores · Escalinata y talud

[Issue #1578](https://github.com/Rolilink/open-pty/issues/1578) · [Z3 walk](../../zones/canal-y-oeste/Z3/) · [Editable Blender scene](miraloma.blend) · [GLB](miraloma.glb) · [Generator](miraloma.py) · [Sources](miraloma.sources.json)

## From the lower arcade to the visitor doors

Start at the [crossing](https://rolilink.github.io/open-pty/map/#street-canal-mirapeaton) and climb the [covered flight](https://rolilink.github.io/open-pty/map/#street-canal-miracanaleta). The two parallel routes reference [w263823743](https://www.openstreetmap.org/way/263823743) and [w263823744](https://www.openstreetmap.org/way/263823744). The modeled stairs use seven groups of ten risers on each route with handrails and landings. Both finish at the [visitor centre](../casco/mirador.md) at 20.21 m. The stair layout and the shape of the pitched cover are inferred. A continuous step-free route remains unverified.

Compare the [two service stairs](https://rolilink.github.io/open-pty/map/#Z3-miratanque). One climbs to the crest. The other ends on an intermediate platform beside a cylindrical tank. Its size and height are estimates.

The terrace carries six road segments, the upper stop and the [service buildings](mirataller.md). Check the two upper crossings, plantings, crest fence, retaining edge and the toe along the [lower road](miracalle.md). Keep the road heights aligned across all three levels of detail. The [plan](miraloma.plan.json) lists 47 source features and the exact roads replaced by these scenes. The grade between mapped features is a reconstruction.

## Evidence and placement

The [register](miraloma.sources.json) names the OpenStreetMap features and credits 10 Mapillary frames and 3 Wikimedia Commons photographs. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -7860 m east, -3060 m south in project coordinates. Its vertical offset is 3 m. The highest vertex is 30.01 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z3-miraloma), [the approach](https://rolilink.github.io/open-pty/map/#street-canal-miraloma) and [the detail](https://rolilink.github.io/open-pty/map/#street-canal-miraloma-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 scripts/miraloma_plan.py --write
.venv-blender/bin/python -B models/skyline/miraloma.py
.venv-blender/bin/python -B scripts/check_blender.py miraloma
.venv-blender/bin/python -B scripts/native_lod.py --only miraloma
node scripts/check_sources.mjs
node --test scripts/miraflores_arrival.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
