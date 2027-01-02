# Casco Antiguo · Palacio Nacional y Teatro Nacional

[Issue #1598](https://github.com/Rolilink/open-pty/issues/1598) · [Editable Blender scene](cfpalacionacional.blend) · [GLB](cfpalacionacional.glb) · [Generator](cfpalacionacional.py) · [Plan](cfpalacionacional.plan.json) · [Sources](cfpalacionacional.sources.json)

The white theatre front on Avenida B has three panelled doors under an iron canopy, two statues in niches and pediments with leafy crests. Arcades on both sides carry terraces with globe lamps. The palace on Avenida Central has a cream channelled ground floor, giant columns, arched windows with small columns and a segmental crest.

Heights, bays and depths are estimated from photographs scaled against the mapped widths. The map terrain falls about six metres across the block, much more than the real pavement, so the theatre stands 2.85 m below the palace and the podium, the theatre and portico steps, the tall east base and the flights at the east doors are adaptations, not observations. The real cornices run level round the whole block. The stage tower stands on the palace datum plus 0.7 m, so that its bracket cornice clears the palace parapet as in the 2009 photograph although the map's street lies lower there; it therefore rises about 3.5 m more over the auditorium than in reality. Pots and condensers stand on concrete pads that reach the map terrain. Theatre form comes mostly from 2009 to 2012 photographs and its colours from 2024. Roofs are not seen after 2018; the stage tower's low gabled roof is seen in 2009 and 2018, and in the 2024 views from the north-west its parapet would hide it. Parts marked as inferred follow the materials, rhythm and roofs of the surrounding blocks. They are not observations. Vehicles seen in the photos are left out. Signs are blank panels. Report corrections in [#1598](https://github.com/Rolilink/open-pty/issues/1598).

| Feature | Name | Observed in photos | Inferred |
| --- | --- | --- | --- |
| w140348512 | Palacio Nacional y Teatro Nacional | theatre front, both porticoes, end arches, auditorium sides and roof, north and west faces of the stage tower; palace south front, both courts, east front, north returns, and the west front at an angle | podium, extra steps, side flights at the east doors and stepped plinths, all to fit the map terrain; door leaves and base of the west centre and base of the east centre, copied from visible parts; north half of the east portico and hidden inside walls, from the other portico; south face of the stage tower and the number of its blind arches, from the visible parts; the west end of its gabled roof, from the east end; concrete pads under pots and condensers; exact form of the court roof, roof condensers and sheet slopes, from one distant aerial; floor pattern of the east portico, from the older interior photographs; carving, medallions and arms simplified to blank relief |

## Evidence and placement

The [register](cfpalacionacional.sources.json) lists 1 OpenStreetMap features, 17 Mapillary photos and 8 Wikimedia Commons photos with dates, creators, links, terms and what each one shows. The photos informed original geometry. The export contains no source photos.

Local origin is -1445 m east, 1935 m south in project coordinates. Its vertical offset is 3.692 m. The highest vertex is 37.03 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#H2-cfpalacionacional), [the street view](https://rolilink.github.io/open-pty/map/#street-centro-cfpalacionacional) and [the detail](https://rolilink.github.io/open-pty/map/#street-centro-cfpalacionacional-detail).

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/area_plan.py --write --only cfpalacionacional
.venv-blender/bin/python -B models/skyline/cfpalacionacional.py
.venv-blender/bin/python -B scripts/check_blender.py cfpalacionacional
.venv-blender/bin/python -B scripts/native_lod.py --only cfpalacionacional
node scripts/check_sources.mjs
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
