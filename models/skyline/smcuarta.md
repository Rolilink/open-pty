# San Miguelito · Avenida 4ta

[Issue #167](https://github.com/Rolilink/open-pty/issues/167) · [Editable Blender scene](smcuarta.blend) · [GLB](smcuarta.glb) · [Generator](smcuarta.py) · [Plan](smcuarta.plan.json) · [Sources](smcuarta.sources.json)

About 190 m of Avenida 4ta in Arnulfo Arias, San Miguelito: a two-lane hillside asphalt street with concrete gutters, three narrow side lanes, lot by lot verges, utility poles and shade trees.

Open street photos from January 2024 show worn asphalt without lane paint, a dark recessed sloped concrete gutter with a few open drain pockets and slab bridges on the northeast side, mostly flush shoulders with short kerbs on the southwest side, a concrete shoulder strip toward the northwest end, a raised lawn behind a low kerb, and verges that change from lot to lot between grass, concrete apron, gravel and dirt. The three side streets open as narrow concrete lanes. Concrete and timber poles carry crossarms, two can transformers, lamps and wires. Widths, lot limits, drain depth, pole and tree positions, heights and species are estimates. Driveways and paths run up to the doors and gates of the neighbouring house scene, which also supplies the fences, walls, porches and door steps. Ground behind the houses is plain. Trees and poles that the photos show tight against house fronts on the northeast side are left out or moved to keep 2 m clear of the house outlines.

This is a quick pass. Every height, width and depth not tagged in OpenStreetMap is an estimate read by eye from open photos. Sides that no photo shows stay plain. Vehicles, people, lettering and logos are left out. Report corrections in [#167](https://github.com/Rolilink/open-pty/issues/167).

| Feature | Name | Tagged levels | Observed in photos | Unseen or plain | Estimates |
| --- | --- | --- | --- | --- | --- |
| w179981183 | Avenida 4ta | — | Full 193 m stretch and both verges from 1212087906614616, 829351858693859, 3747768015540933, 382183034845798, 1735401350330061, 1509995173230010, 2186610058350994, 697291209189654 | Ground behind the houses and beyond the visible verges | Carriageway 6.2 m ±0.5, gutter 0.7 m ±0.15 wide and 0.15 m ±0.05 deep, kerb 0.14 m ±0.05, drain depth 0.24 m ±0.1, poles 10.5 m ±1.5, trees 5.5 to 11 m ±2 |
| w877281970 | Side street on the northeast side, southeast end | — | Mouth and first metres of concrete lane from 829351858693859, 1007574840758900, 3747768015540933 | Lane beyond the first metres | Width 4.4 m ±0.6 |
| w180608023 | Side street on the northeast side, northwest end | — | Narrow concrete lane mouth beside a transformer pole from 1509995173230010, 1144358979949845 | Lane beyond the first metres | Width 3.6 m ±0.6 |
| w878235711 | Living street on the southwest side | — | Concrete mouth seen from 1020300622993436, 1735401350330061, 7638141199556750, partly hidden by parked vehicles | Lane beyond the mouth | Width 3.4 m ±0.6 |

## Departures from the map

- w179981183: carriageway narrowed from the generic mapped 9 m to 6.2 m (2.8 m less), measured from the photos at about 3.3 camera heights with the camera about 1.9 m up and checked against vehicle widths. It widens back toward 9 m over the last 11 m at each end, to about 8.6 m at the northwest end where w874427497 stands close.
- w179981183: carriageway shifted up to 0.6 m southwest between 30 and 136 m from the southeast end, because mapped outlines come within 2.4 m of the centre line while the photos show a gutter and verge there.
- w877281970: lane narrowed from 7 m to 4.4 m and shifted 0.5 m away from w874438909.
- w180608023: lane narrowed from 7 m to 3.6 m and shifted 1.1 m away from w874429325, whose outline reaches within 0.2 m of the mapped line. The mapped line stays paved.
- w878235711: lane narrowed from 5 m to 3.4 m.

## Open points

- The large tree in front of w877281972 and the small trees in front of w874438911 and w874429318 are left out because their crowns cannot keep 2 m from the house outlines.
- Poles seen tight against the northeast fronts near w874429724 are left out for the same reason, and the pole beyond the northwest end is moved about 10 m southeast.
- An unmapped kiosk on the southwest side about 45 m from the southeast end and other unmapped sheds are not modelled; their ground is a plain forecourt.
- The terrain model is smoother than the hillside in the photos, so banks and falling lots look flatter than in reality.
- Camera positions may be a few metres off, so lot limits and pole positions carry about 3 m of error.

## Evidence and placement

The [register](smcuarta.sources.json) lists 4 OpenStreetMap features, 14 Mapillary photos and 0 Wikimedia Commons photos with dates, creators, links, terms and what each one shows. The photos informed original geometry. The export contains no source photos.

Building outlines and road widths come from the pinned city tiles. Tags and versions were read from OpenStreetMap at the instant of the pinned extract, 2026-12-26T21:21:21Z. © OpenStreetMap contributors, ODbL 1.0.

Local origin is 4305 m east, -11078 m south in project coordinates. Its vertical offset is 86.547 m. The highest vertex is 21.41 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#S3-smcuarta), [the street view](https://rolilink.github.io/open-pty/map/#street-centro-smcuarta) and [the detail](https://rolilink.github.io/open-pty/map/#street-centro-smcuarta-detail).

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/miguelito_plan.py --write --only smcuarta
.venv-blender/bin/python -B models/skyline/smcuarta.py
python3 -B scripts/area_register.py --write smcuarta
python3 -B scripts/miguelito_plan.py --clear
.venv-blender/bin/python -B scripts/check_blender.py smcuarta
.venv-blender/bin/python -B scripts/native_lod.py --only smcuarta
node scripts/check_sources.mjs
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
