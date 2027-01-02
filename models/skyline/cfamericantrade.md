# Casco Antiguo · Plaza Herrera norte

[Issue #1598](https://github.com/Rolilink/open-pty/issues/1598) · [Editable Blender scene](cfamericantrade.blend) · [GLB](cfamericantrade.glb) · [Generator](cfamericantrade.py) · [Plan](cfamericantrade.plan.json) · [Sources](cfamericantrade.sources.json)

Compare the hotel's box oriels, loggia and continuous bottle balustrade on both streets. Walk round the Art Deco hall to see its dark shouldered window frames, stepped black plinth and grey portal. Look up at the curved orange visors and fins of Plaza Central and the cream storey beside its lift tower, the blue pilasters and glass block bow of the lottery building, and the netted shell of the Mansión Baluarte with its curved crest.

Heights are scaled from photos against mapped widths: about 0.5 m uncertain on the hotel, hall and mansion, 0.8 m on Plaza Central and 1.5 m on the lottery building. The terrain falls more along the hall than the photos suggest, so its plinth steps down. Party walls, light wells, the lower rear of Plaza Central, the depth, far side and ownership of the cream storey at the south-west end of its roof, the middle of the hall's east wall, most roofs and the mansion's patio are inferred. The mansion shows January 2024, its newest photographed state. Signs, clock, emblems and the hanging advert are blank. Parts marked as inferred follow the materials, rhythm and roofs of the surrounding blocks. They are not observations. Vehicles seen in the photos are left out. Signs are blank panels. Report corrections in [#1598](https://github.com/Rolilink/open-pty/issues/1598).

| Feature | Name | Observed in photos | Inferred |
| --- | --- | --- | --- |
| w301268565 | American Trade Hotel | the plaza front, the Avenida Central front and the upper west wall near the plaza | Party walls and light wells are plain white with cream windows like the fronts. Ridge lines, connector roof, exact plant positions and the door count behind the north balcony are estimates |
| w301268622 | American Trade Hall | the north, west and south walls, the three southern bays of the east wall and its north end | The middle of the east wall repeats the glazed bays, with the plinth steps placed there to follow the map terrain. Penthouse plan and windows, roof beds, terrace, membrane, skylights, roof units and the pots north of the shrub are estimates. The left part of the fluted recess over the north door is hidden in the photo and mirrors the right part. On the west door the lower part of the leaves, the pulls, the threshold and the foot of the jambs are hidden by a parked car and are inferred. The map grade leaves less height there than the photos, so the door, transom and upper window are slightly lower, with two rows of panes in the upper window instead of three |
| w301269036 | P.H. Plaza Central | both street fronts, the rounded corner, the blank top strip of the rear wall from the avenue corner to the lift tower, the tower faces to the rear and to the avenue, and the avenue side of the cream storey left of the tower: dark eave, set-back wall with one window, flank with canopy and tall windows, end wing and green lean-to | Rear wall below the blank top strip and the party wall: the same faded peach render, with estimated windows, bath vents, downpipes, a closed opening and air conditioners. Corner radius, bay widths, the two hidden tower faces, the depth of the tower doorway, the roof tank and condenser, the depth, back, party side, roof ridge and second wing window of the cream storey, the floor of its court and the rest of the terrace are estimates. That the storey belongs to this building is also inferred: bearings and heights in three photos place its wing in the plane of the mapped rear wall and its set-back wall about 3.5 m behind, inside this outline |
| w301268947 | Lotería Nacional | the avenue front and the two rear bays on the parking | Plain stained party and patio walls, flat roofs, the line between the tall front block and lower rear wing, and the scattered pattern of blue panes and open sashes. The gate and barred bays stand on the mapped grade of the parking; the depth of the threshold is an estimate |
| w301268957 | P.H. Mansión Baluarte | the south front, the chamfered corner, the north blind wall and part of the east ground floor | Bay sizes on the east wall copy the south window group. Ground openings behind the ruin, patio frame, roof ridge and the present extent of scaffold are estimates from the same shell. The right end of the raised wall head on the north side is hidden in the photo and its height is estimated |

## Evidence and placement

The [register](cfamericantrade.sources.json) lists 5 OpenStreetMap features, 34 Mapillary photos and 2 Wikimedia Commons photos with dates, creators, links, terms and what each one shows. The photos informed original geometry. The export contains no source photos.

Local origin is -1905 m east, 1935 m south in project coordinates. Its vertical offset is 11.487 m. The highest vertex is 39.30 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#H1-cfamericantrade), [the street view](https://rolilink.github.io/open-pty/map/#street-centro-cfamericantrade) and [the detail](https://rolilink.github.io/open-pty/map/#street-centro-cfamericantrade-detail).

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/area_plan.py --write --only cfamericantrade
.venv-blender/bin/python -B models/skyline/cfamericantrade.py
.venv-blender/bin/python -B scripts/check_blender.py cfamericantrade
.venv-blender/bin/python -B scripts/native_lod.py --only cfamericantrade
node scripts/check_sources.mjs
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
