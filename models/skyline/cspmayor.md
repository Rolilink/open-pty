# Casco Antiguo · Calles de Plaza Mayor

[Issue #1598](https://github.com/Rolilink/open-pty/issues/1598) · [Editable Blender scene](cspmayor.blend) · [GLB](cspmayor.glb) · [Generator](cspmayor.py) · [Plan](cspmayor.plan.json) · [Sources](cspmayor.sources.json)

Dull red pavers lie across the street and turn to herringbone at the junctions. Look for the chipped yellow kerbs, the old tram rails curving round the south of the square, the slate walk with its red brick course, the ball bollards and iron lanterns. On Avenida B, zinc canopies run beside a rubble ruin with blocked openings.

Street widths come from the mapped building outlines, which follow eaves and balconies, so Avenida B is about 2 to 3 m narrower than in the photos and keeps only the proportion of road to sidewalk. Positions of covers, lanterns and bollards are good to a few metres. Kerb paint changes between the 2020 and 2026 photos, so the run of colours is an estimate. Heights of walls, canopies, posts and ruins are estimates. Plants are by look only. Mapped zebra crossings are left out because no photo shows paint. The guard huts and the grey cabinet at Calles 5a and 6ta stand north of this scene and belong to Avenida Eloy Alfaro. Paving at the mouths of the side streets ends where the neighbouring plans begin. Parts marked as inferred follow the materials, rhythm and roofs of the surrounding blocks. They are not observations. Vehicles seen in the photos are left out. Signs are blank panels. Report corrections in [#1598](https://github.com/Rolilink/open-pty/issues/1598).

| Feature | Name | Observed in photos | Inferred |
| --- | --- | --- | --- |
| w45788517 | Avenida Central, south side of the square | paving, kerb, slate walk, rails at both ends, bowl planters | middle run of the rails, sidewalk joints, width of the slate walk next to the older floor |
| w45788520 | Avenida Pedro A. Sosa | paving, bare north-east kerb, covers, camera pole | north sidewalk west of Calle 6ta, hidden by barriers and cars |
| w49703439 | Calle 7a passage | north mouth, floor near it, amber lamp, yellow surrounds and stained corner | floor beyond the mouth, second lamp, both open gate leaves, number and pattern of doors and windows of the corner house and its upper floor |
| w82930616 | Calle 6ta | paving, west sidewalk, cover, shut gate | east sidewalk, mirrored from the west one |
| w140590579 | Calle 5a north | paving and kerbs from both ends | both sidewalks in the middle of the block |
| w140590581 | Calle 5a south | Avenida A corner, kerbs, lanterns, ramp rail | covers and sidewalk tone in the middle, ramp rise, length and width, its landing and two steps |
| w147097594 | Calle 5a, east side of the square | paving, rails, covers, bollards, hotel sidewalk | today's kerb paint on the side of the square |
| w299168016 | Avenida B | paving, kerbs, covers, canopies, ruins' street faces, open lot, apron with planters, bed and white wall | south sidewalk under the canopies, north sidewalk x -1675 to -1692, upper floors and backs of both ruins, number and place of the openings west of the barred door, layout and spacing of the apron planters, door in the white wall, sidewalk before the school, plants in the lots |
| w387438771 | Calle 7a, west side of the square | paving, bollards, rails, manholes, south-west kerb | exact joints of the cathedral sidewalk, width of both corner sidewalks where they meet the neighbouring plans |
| w1169334587 | Avenida Sosa, west mouth | paving, strip of grates, camera pole | kerb paint at the north corner, radius of the cathedral corner |
| w1194029726 | Calle 5a, mouth at the square | paving, manholes, corner kerbs | open gate leaf folded at the mapped gate |
| w1256096112 | Calle 6ta, mouth at Avenida B | herringbone, lift gates, barrier, kerbs, strip of lids, bar grates, yellow hydrant | lengths of the booms, exact size of the grates |
| w1582298381 | Calle 5a, mouth at Avenida B | herringbone, manhole, grate, lift gate | kerb radius on the east corner |

## Evidence and placement

The [register](cspmayor.sources.json) lists 13 OpenStreetMap features, 37 Mapillary photos and 2 Wikimedia Commons photos with dates, creators, links, terms and what each one shows. The photos informed original geometry. The export contains no source photos.

Local origin is -1625 m east, 1915 m south in project coordinates. Its vertical offset is 9.852 m. The highest vertex is 24.27 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#H1-cspmayor), [the street view](https://rolilink.github.io/open-pty/map/#street-centro-cspmayor) and [the detail](https://rolilink.github.io/open-pty/map/#street-centro-cspmayor-detail).

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/area_plan.py --write --only cspmayor
.venv-blender/bin/python -B models/skyline/cspmayor.py
.venv-blender/bin/python -B scripts/check_blender.py cspmayor
.venv-blender/bin/python -B scripts/native_lod.py --only cspmayor
node scripts/check_sources.mjs
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
