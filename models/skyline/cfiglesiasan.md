# Casco Antiguo · La Merced, San José y San Felipe Neri

[Issue #1598](https://github.com/Rolilink/open-pty/issues/1598) · [Editable Blender scene](cfiglesiasan.blend) · [GLB](cfiglesiasan.glb) · [Generator](cfiglesiasan.py) · [Plan](cfiglesiasan.plan.json) · [Sources](cfiglesiasan.sources.json)

Look for the brown stone front of La Merced between two white towers of different height, and its side door above Avenida Central. San José has a stone-toothed tower with a concave spire. San Felipe Neri turns its corner under a wide tile eave, with a curved bell gable behind and tile hoods along Calle 4a Este.

All heights are read by eye from street photos, about half a metre low down and up to two metres at the spires. The map terrain is flatter at La Merced than the photos show, so the terrace stands about 1.8 m over Avenida Central instead of 2 to 3 m. Party walls, patio walls and most roof planes are not visible in any open photo. The front of La Merced has nine equal granite risers where the photos show five or six, for the same reason. Its apex height is scaled from one frontal photo. The niche figures appear in 2012 photos, are missing in one from 2009 and may not be there today. Crests, plaques, notices and dates are left blank. Parts marked as inferred follow the materials, rhythm and roofs of the surrounding blocks. They are not observations. Vehicles seen in the photos are left out. Signs are blank panels. Report corrections in [#1598](https://github.com/Rolilink/open-pty/issues/1598).

| Feature | Name | Observed in photos | Inferred |
| --- | --- | --- | --- |
| w301268556 | Iglesia de La Merced | stone west front, west faces of both towers, south wall with side door and terrace, east gable on Calle 9a | north wall and its three windows (interior photos show light from that side), rear faces of the north tower, ridge and slope of the sheet roof, width of the forecourt paving, exact tower heights, presence of the two figures in the lower niches today (shown in 2012 photos, absent in c13785156 from 2009 and in c51902519), number of steps at the forecourt, panel count of the main door |
| w1590457489 | Capilla de la Virgen del Campanario | west front, south side with door, roof lantern, north and east walls at an angle | roof planes of the front part, hidden foot of the north and east walls, lantern window on the rear face, the two buried steps below the side door |
| w157401240 | Iglesia de San José | front on Avenida A, tower, long side on Calle 8a | west and south walls, small round vent in the rear gable, infill of the aedicule on Calle 8a as a closed door, spacing of the two windows nearest the tower, roof pitch behind the front. The side door follows the lower map grade at the south end, far end and sag of the cable on the tower, length and exact place of the skylight strip on each roof slope, upper end of the thin conduit beside the tower |
| r18208304 | Iglesia San Felipe Neri y convento | Avenida B from the corner to the tiled low front, Calle 4a Este from the corner to the south end | patio elevations, lean-to and paving, west and south party walls, rear roof slopes, some upper window positions on Calle 4a, both wings round the patio, exact profile of the curl near the top of the bell gable, shape of the worn relief on the bell gable. On the convent front: exact heights of the storeys, which are fitted between the dado and the eave, details of the iron scrolls, course of the lowest 0.3 m of the door step |

## Evidence and placement

The [register](cfiglesiasan.sources.json) lists 4 OpenStreetMap features, 27 Mapillary photos and 17 Wikimedia Commons photos with dates, creators, links, terms and what each one shows. The photos informed original geometry. The export contains no source photos.

Local origin is -1745 m east, 1945 m south in project coordinates. Its vertical offset is 6.000 m. The highest vertex is 39.65 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#H1-cfiglesiasan), [the street view](https://rolilink.github.io/open-pty/map/#street-centro-cfiglesiasan) and [the detail](https://rolilink.github.io/open-pty/map/#street-centro-cfiglesiasan-detail).

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/area_plan.py --write --only cfiglesiasan
.venv-blender/bin/python -B models/skyline/cfiglesiasan.py
.venv-blender/bin/python -B scripts/check_blender.py cfiglesiasan
.venv-blender/bin/python -B scripts/native_lod.py --only cfiglesiasan
node scripts/check_sources.mjs
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
