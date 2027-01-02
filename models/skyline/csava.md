# Casco Antiguo · Avenida A y Demetrio Brid

[Issue #1598](https://github.com/Rolilink/open-pty/issues/1598) · [Editable Blender scene](csava.blend) · [GLB](csava.glb) · [Generator](csava.py) · [Plan](csava.plan.json) · [Sources](csava.sources.json)

Dull red pavers lie across each street and turn to herringbone at the mouths on Avenida A. The museum side of Calle 6a has a chipped yellow kerb; the west kerb of its lower part is white. On Avenida Brid, kerb islands curl round two garage aprons and the ochre terrace ends by the old house. A streaked wall with chain link closes the grey car park, and a dark wall with colour fields runs from the corner towards the sea. The old house front on Calle 7a keeps its blocked openings and a mossy yellow slab on maroon brackets.

The mapped gaps between buildings are narrower than the streets in the photographs, so walks and lanes are scaled down in proportion. Calle 5a below its first ten metres has no close photograph. Most of Avenida Brid and the lower parts of Calle 6a and 7a were last photographed close up in 2015. Levels follow the map terrain. All sizes are estimates. The old house front along Calle 7a is shown as photographed in 2015; the map marks the lot behind it as brownfield, so the front may be gone or rebuilt today. The car park slab follows the map terrain and falls more steeply than the aerial photograph suggests. Parts marked as inferred follow the materials, rhythm and roofs of the surrounding blocks. They are not observations. Vehicles seen in the photos are left out. Signs are blank panels. Report corrections in [#1598](https://github.com/Rolilink/open-pty/issues/1598).

| Feature | Name | Observed in photos | Inferred |
| --- | --- | --- | --- |
| w140461891 | Calle 5a Oeste, south part | The first ten metres from Avenida A: pavers, mouth course, kerb colours, caps, patches; the line of the east kerb and the open sea end from afar | Everything south of about z 2060: slab joints, lids, two wall lanterns, pots, the grates at the low end, the concrete floor and the low parapet by the sea. They repeat the observed mouth and the neighbouring streets |
| w140631648 | Calle 6a Oeste, south part | Mouth and corners in 2024, both walks and kerbs in 2015, white west kerb to about z 2062, lanterns, drum, hatch, slatted cover, corner at Brid, and from the air the paved yard with its tree and the dark wall at the south end | Colour of the west kerb further south, most lids, the planters and folded parasol placed from a distant 2024 view, slab pattern and patches of the yard, and the side of the dark wall that faces it |
| w45788335 | Calle 6a Oeste, north part | Road, museum walk and kerb in 2026, both plaza corners, lids, hatches, lanterns and the bowl planter at the palace corner in 2015 | The west walk between the corners, hidden by parked cars in every photograph, and today's presence of the bowl planter, last seen in 2015 |
| w140631646 | Calle 7a Oeste, north part | Plaza bay, both walks, garage apron, step block, lanterns and planter in 2015; the straight west kerb and the covers in 2026 | The state of the middle of the block after 2015, lid positions, the white kerb stones at the plaza corner from a 2020 view |
| w140631649 | Calle 7a Oeste, south part | Mouth in 2024; section, lids, lantern and kerbs in 2015; the old house front with blocked openings, dado, lost plaster, slab and brackets in 2015 | The state beyond z 2055 after 2015, built clean and without fences; the number of openings in the lot front, the outline of the plaster losses away from the corner, the broken foot of its upper storey, and the lot behind it with one tree. The map marks that lot as brownfield today |
| w147098938 | Avenida Demetrio H. Brid | Terrace, lids, grate and pots in 2020; both walks, garage aprons, lanterns, car park wall, gate, broken kerb and planting in 2015; kerb paint, car park slab, booth and dark wall in 2018 | The stretch between the terrace and Calle 6a as it is today, wall heights, slab pattern and fall of the car park, clump of palms behind the terrace, streaks, leaves, weeds, loose stones and which kerb stones beside the gate are broken |

## Evidence and placement

The [register](csava.sources.json) lists 6 OpenStreetMap features, 44 Mapillary photos and 1 Wikimedia Commons photos with dates, creators, links, terms and what each one shows. The photos informed original geometry. The export contains no source photos.

Local origin is -1650 m east, 2055 m south in project coordinates. Its vertical offset is 0.511 m. The highest vertex is 16.60 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#H1-csava), [the street view](https://rolilink.github.io/open-pty/map/#street-centro-csava) and [the detail](https://rolilink.github.io/open-pty/map/#street-centro-csava-detail).

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/area_plan.py --write --only csava
.venv-blender/bin/python -B models/skyline/csava.py
.venv-blender/bin/python -B scripts/check_blender.py csava
.venv-blender/bin/python -B scripts/native_lod.py --only csava
node scripts/check_sources.mjs
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
