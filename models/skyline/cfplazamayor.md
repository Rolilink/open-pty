# Casco Antiguo · Frentes de Plaza Mayor

[Issue #1598](https://github.com/Rolilink/open-pty/issues/1598) · [Editable Blender scene](cfplazamayor.blend) · [GLB](cfplazamayor.glb) · [Generator](cfplazamayor.py) · [Plan](cfplazamayor.plan.json) · [Sources](cfplazamayor.sources.json)

At the museum, walk through the five-arch gallery and follow Calle 6a downhill, where the storeys stay level and the plinth and thresholds grow with the slope. The Palacio Municipal has two free-standing columns, a tall arched window and a tower under a high vault. The Hotel Central carries a balcony round its plaza corner under a grey-olive metal mansard broken by a bell-shaped gable. Casa Góngora keeps its timber gallery over mustard door surrounds.

Heights, bay spacing and colours are estimated from photographs scaled against the mapped widths. They are not surveyed. Party walls, patios, most roof surfaces and the rear slopes are unseen and inferred. The bay count of the museum's east wall is copied from its west wall, and the counts on two hotel walls may be one bay off. The municipal vault is drawn 4.5 m above its springing from the proportions of two photographs, and its top is the least certain height. Sculpture groups and the gable arms are abstract shapes. Parts marked as inferred follow the materials, rhythm and roofs of the surrounding blocks. They are not observations. Vehicles seen in the photos are left out. Signs are blank panels. Report corrections in [#1598](https://github.com/Rolilink/open-pty/issues/1598).

| Feature | Name | Observed in photos | Inferred |
| --- | --- | --- | --- |
| r2389829 | Museo del Canal | north, west and south walls in full, the east wall obliquely, the mansard and the plaza dormers | bay count and doors of the east wall, mirrored from the west wall; slope and end of the ramp; number of side dormers; roof beyond the ridge; paving and back wall details of the gallery; taupe shade of the rough stucco on Avenida A, seen only in its older grey paint; south half of the last surround on Calle 6a and the grey steps on Avenida A, after the other doors; exact outlines of the filler patches |
| w301268537 | Palacio Municipal | north front, east wall to Calle 6a and west wall to Calle 7a | current colours of the west wall, taken from the front; plain south party walls with rain marks; flat roof, tank and A/C units; number of tower side windows; height of the vault, estimated from photograph proportions; exact poses of the sculpture groups, leaf and scroll pattern of the capitals, and the simplified winged reliefs beside the great arch |
| r21800994 | Hotel Central | west front, south wall to Avenida Central and east wall to Calle 4a | exact bay counts of the south and east walls; dormers and mansard on the south and east sides; north party wall with its joints, downpipes and rain marks; displays behind the plate glass; patio galleries and windows; flat roof behind the mansard with its stair head, tanks and A/C units; exact course of the scrolls in the lace |
| r18453898 | Casa Lefevre | plaza front | tile roof slopes behind the eave, rear gable and its windows, party walls with rain marks and the patio with timber doors, after the restored houses of the block |
| w301269005 | Casa Góngora | west wall to Calle 4a and south wall to Avenida Central, with the gallery | lower steps on Calle 4a where the ground falls, the small worn patches on the south plinth, upper doors behind the gallery rail, hipped tile roof and ridge height, north and east party walls |

## Evidence and placement

The [register](cfplazamayor.sources.json) lists 5 OpenStreetMap features, 32 Mapillary photos and 6 Wikimedia Commons photos with dates, creators, links, terms and what each one shows. The photos informed original geometry. The export contains no source photos.

Local origin is -1580 m east, 1960 m south in project coordinates. Its vertical offset is 9.824 m. The highest vertex is 41.59 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#H1-cfplazamayor), [the street view](https://rolilink.github.io/open-pty/map/#street-centro-cfplazamayor) and [the detail](https://rolilink.github.io/open-pty/map/#street-centro-cfplazamayor-detail).

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/area_plan.py --write --only cfplazamayor
.venv-blender/bin/python -B models/skyline/cfplazamayor.py
.venv-blender/bin/python -B scripts/check_blender.py cfplazamayor
.venv-blender/bin/python -B scripts/native_lod.py --only cfplazamayor
node scripts/check_sources.mjs
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
