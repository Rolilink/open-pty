# San Miguelito · Estación San Isidro

[Issue #169](https://github.com/Rolilink/open-pty/issues/169) · [Editable Blender scene](smisidro.blend) · [GLB](smisidro.glb) · [Generator](smisidro.py) · [Plan](smisidro.plan.json) · [Sources](smisidro.sources.json)

Elevated San Isidro station of Metro Line 1 over the Transístmica, with a barrel-vaulted steel truss canopy above a clad concourse box on paired round columns. Two covered footbridges at the west end lead to stairs with curved canopies, one with a glazed lift tower, and two more stairs descend into the median under a long curved canopy.

The form comes from Mapillary panoramas of January 2024 and three Commons photos by José Chuito. They show the banded concourse cladding with louvres, the ribbed deck, crossbeams on close pairs of round columns whose projecting ends carry further columns and side galleries, the truss canopy with a central skylight and lower translucent bands, louvred platform screens, louvred footbridges with curved roofs and an open daylight band, a tapered crossbeam flush with the east face, a long curved canopy over the median to the west, and the braced glazed lift with a solid cap at the south access. All dimensions are estimates. The concourse floor is set 4.7 m below the rail so the bridges keep 5 m over the carriageways, which makes the box a little shallower than it looks in the photos. The number of crossbeams, the extent of the side galleries, the position of the western platform cabins and the size of the unmapped canopy over the median are approximate. The interior of the concourse, the stairs between concourse and platforms and the temporary sheeting around the median stairs are not modelled.

This is a quick pass. Every height, width and depth not tagged in OpenStreetMap is an estimate read by eye from open photos. Sides that no photo shows stay plain. Vehicles, people, lettering and logos are left out. Report corrections in [#169](https://github.com/Rolilink/open-pty/issues/169).

| Feature | Name | Tagged levels | Observed in photos | Unseen or plain | Estimates |
| --- | --- | --- | --- | --- | --- |
| n6417126124 | South entrance | — | NW: 439448728972549, 755217329849352 | none | threshold flush with the sidewalk |
| n6417126127 | North entrance | — | SE: 3624871131061271 | none | threshold flush with the sidewalk |
| w684889030 | South platform | — | Commons 168367999, 168368813, 168367570; E: 835298625188495 | none | 1.1 m above rail ±0.1; 3.7 m wide ±0.8 |
| w684889031 | North platform | — | Commons 168367999, 168368813, 168367570; E: 1014091383635320 | none | 1.1 m above rail ±0.1; 3.7 m wide ±0.8 |
| w684889032 | South access steps | — | NW: 439448728972549 | steps themselves hidden by the louvre screen | rise 6.0 m in two flights |
| w684889033 | North footbridge walkway | — | W: 2819169241576318; E: 3624871131061271 | interior | deck at 97.55 m absolute ±0.8 |
| w684889034 | South footbridge walkway | — | W: 439448728972549; E: 994813202056072 | interior | deck at 97.55 m absolute ±0.8 |
| w684889035 | North access steps | — | S: 1492927301314246; SE: 3624871131061271 | steps themselves hidden by the louvre screen | rise 7.4 m in three flights |
| w1324835884 | North median stair | — | N: 2819169241576318; NW: 436247212662950 | foot hidden by temporary sheeting | 2.4 m wide ±0.5; canopy 4.6 m wide ±0.8 and 2.9 m above the stair ±0.4 |
| w1324835886 | North median stair landing | — | N: 2819169241576318 | interior | landing at concourse level, 2.4 m wide ±0.5 |
| w1324835887 | South median stair | — | W: 439448728972549; SE: 1250843469215532; W: 755217329849352 | foot hidden by temporary sheeting | 2.4 m wide ±0.5; canopy 4.6 m wide ±0.8 and 2.9 m above the stair ±0.4 |
| w1324835889 | South median stair landing | — | W: 439448728972549 | interior | landing at concourse level, 2.4 m wide ±0.5 |
| n13185756253 | San Isidro station node | — | same station as w684889038 | concourse interior | see w684889038 |
| n13186232700 | San Isidro stop position | — | platform and track beside w684889030 | — | rail level estimated, see below |
| n3529301118 | San Isidro stop position | — | platform and track beside w684889031 | — | rail level estimated, see below |
| w684889038 | San Isidro station | — | S: 439448728972549, 835298625188495; N: 1014091383635320, 3624871131061271; E: 775253074598183; W: 436247212662950; interior: Commons 168367999, 168368813; NE: Commons 168367570 | none | concourse floor 4.7 m below rail ±0.8; box 16.4 m wide ±1.5 and 102 m long ±4; canopy 25.6 m wide ±2, crown 12.2 m above rail ±1.5; eight crossbeams at 13 m ±2 |
| w684889036 | North footbridge | — | W: 2819169241576318, 436247212662950; E: 3624871131061271 | none | deck 6 m wide ±1; roof crown 3.9 m above deck ±0.5; about 5.5 m clear over the road |
| w684889037 | South footbridge | — | W: 439448728972549; E: 994813202056072 | none | deck 6 m wide ±1; roof crown 3.9 m above deck ±0.5; about 6 m clear over the road |
| w1324835892 | North access stair | — | S: 1492927301314246; SE: 3624871131061271; W: 2819169241576318; canopy colour: Commons 168367570 | N | canopy eave 2.8 m above the stair ±0.4 |
| w1324835893 | South access stair and lift | — | NW: 439448728972549, 755217329849352; E: 994813202056072 | S | canopy eave 2.8 m above the stair ±0.4; lift 3.2 m square, about 11 m tall ±1 |

## Departures from the map

- w684889038: centred on the two tracks, 1.0 m south of the mapped centroid; canopy narrowed from 30.3 m to 25.6 m (north edge 2.8 m inward, south edge 1.9 m inward) to match the proportions in the photos; concourse box 16.4 m wide, ending 5.7 m short of the mapped east tip
- w684889030: platform edge moved 0.2 m south to keep the train envelope clear; lengthened 3.7 m west
- w684889031: platform edge set 4.5 m from the axis, up to 0.5 m from the mapped line; lengthened 3.4 m west
- w684889036: narrowed from about 8 m to 6 m and stopped 5 m short of the mapped north tail, following the photos
- w684889037: narrowed from 8.6 m to 6 m, following the photos
- w1324835893: stair continues 1 m east of the outline to meet the bridge; lift tower stands 7 to 10.5 m east of the outline, where photo 994813202056072 shows it
- w1324835892: stair continues 0.9 m west to meet the bridge; no lift tower is modelled here because the photos show open space under the bridge head
- w1324835884: moved 0.4 m north and lengthened 3.3 m west to clear the tracks and ease the slope
- w1324835887: moved 1.8 m south and lengthened 3.1 m west to clear the train envelope and ease the slope
- w1324835886, w1324835889: absorbed into the concourse and the landings at the head of the median stairs
- w1324835884, w1324835887: each canopy is centred 0.7 m outward of its stair and reaches 1.8 m beyond the stair's outer edge, following the photos; its outer edge overhangs the edge of the bus lane by up to about 1 m
- Unmapped structure: an estimated curved canopy 14.4 m wide on slender posts runs about 44 m west from the stair feet along the viaduct axis over the median, cut off at the scene edge near x = 545
- Engineered deck height: the viewer holds the rails level through the station at 102.25 m. This estimated track level is separate from the terrain and from the building height.

## Open points

- No lift is modelled at the north access; none is clearly visible in the photos.
- The number and spacing of crossbeams and the extent of the side galleries are approximate.
- Several cameras appear 10 m or more off (1492927301314246, 1014091383635320), so the station can look smaller or farther away than in the photos.
- The canopy over the median is unmapped; its width, height and post layout are estimates and it stops at the scene edge although the real one continues west.
- The feet of the median stairs were hidden by temporary sheeting.

## Photo coverage by side

Mapillary capture with a line of sight from each compass direction, near then far. `unseen` means no usable capture was found.

| Feature | N | NE | E | SE | S | SW | W | NW |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| w684889032 | 439448728972549 / 436247212662950 | 2819169241576318 / unseen | unseen | unseen | unseen | unseen | unseen | 755217329849352 / 443091688481350 |
| w684889033 | unseen | unseen | unseen | 1492927301314246 / 341630588782281 | 1250843469215532 / 994813202056072 | unseen / 439448728972549 | 2819169241576318 / 436247212662950 | unseen |
| w684889034 | unseen / 2819169241576318 | 1250843469215532 / 3624871131061271 | 994813202056072 / 341630588782281 | unseen | unseen | unseen | unseen | unseen / 436247212662950 |
| w684889035 | unseen | unseen | unseen | 3624871131061271 / 1015223287052324 | unseen / 994813202056072 | unseen / 1250843469215532 | unseen | unseen |
| w1324835884 | 2819169241576318 / unseen | unseen | 1492927301314246 / 3624871131061271 | unseen / 994813202056072 | 1250843469215532 / unseen | 439448728972549 / unseen | unseen / 755217329849352 | 436247212662950 / 837790511570779 |
| w1324835887 | 2819169241576318 / unseen | unseen | 1492927301314246 / 3624871131061271 | 1250843469215532 / 994813202056072 | unseen | 439448728972549 / unseen | unseen / 755217329849352 | 436247212662950 / 837790511570779 |
| w684889038 | 3624871131061271 / unseen | unseen | 481649567714182 / 1389304891755680 | 423420534013223 / 835298625188495 | 341630588782281 / unseen | 994813202056072 / unseen | 1250843469215532 / 755217329849352 | 1492927301314246 / 436247212662950 |
| w684889036 | unseen | unseen | unseen | 1492927301314246 / 481649567714182 | 1250843469215532 / 994813202056072 | 439448728972549 / unseen | 2819169241576318 / 436247212662950 | unseen |
| w684889037 | 2819169241576318 / unseen | 1492927301314246 / unseen | unseen / 3624871131061271 | 994813202056072 / 341630588782281 | 1250843469215532 / unseen | unseen | 439448728972549 / 755217329849352 | unseen / 436247212662950 |
| w1324835892 | unseen | unseen | unseen | 3624871131061271 / 1015223287052324 | 994813202056072 / 341630588782281 | 1492927301314246 / 439448728972549 | 2819169241576318 / 436247212662950 | unseen |
| w1324835893 | 2819169241576318 / unseen | 1492927301314246 / unseen | 1250843469215532 / 3624871131061271 | unseen | unseen | unseen | unseen | 439448728972549 / 436247212662950 |

## Evidence and placement

The [register](smisidro.sources.json) lists 20 OpenStreetMap features, 14 Mapillary photos and 3 Wikimedia Commons photos with dates, creators, links, terms and what each one shows. The photos informed original geometry. The export contains no source photos.

Building outlines and road widths come from the pinned city tiles. Tags and versions were read from OpenStreetMap at the instant of the pinned extract, 2026-12-26T21:21:21Z. © OpenStreetMap contributors, ODbL 1.0.

Local origin is 638 m east, -10518 m south in project coordinates. Its vertical offset is 87.130 m. The highest vertex is 27.49 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#S3-smisidro), [the street view](https://rolilink.github.io/open-pty/map/#street-centro-smisidro) and [the detail](https://rolilink.github.io/open-pty/map/#street-centro-smisidro-detail).

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/miguelito_plan.py --write --only smisidro
.venv-blender/bin/python -B models/skyline/smisidro.py
python3 -B scripts/area_register.py --write smisidro
python3 -B scripts/miguelito_plan.py --clear
.venv-blender/bin/python -B scripts/check_blender.py smisidro
.venv-blender/bin/python -B scripts/native_lod.py --only smisidro
node scripts/check_sources.mjs
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
