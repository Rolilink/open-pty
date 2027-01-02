# San Miguelito · Transístmica en San Isidro

[Issue #169](https://github.com/Rolilink/open-pty/issues/169) · [Editable Blender scene](smisidrovia.blend) · [GLB](smisidrovia.glb) · [Generator](smisidrovia.py) · [Plan](smisidrovia.plan.json) · [Sources](smisidrovia.sources.json)

About 300 m of the Carretera Transístmica around San Isidro Metro station, with two concrete carriageways, a wide median holding bus lanes behind concrete barriers with green posts, and a U-turn east of the station. Sidewalks, shop forecourts, viaduct piers, utility poles and rows of palms complete the corridor.

January 2024 street photos show both carriageways as two lanes of jointed concrete, although OpenStreetMap tags parts of them as asphalt. Low concrete barriers topped with green posts and rails line both inner edges from the west end to the U-turn. Behind them run paved bus lanes around a raised concrete island under the station. The U-turn leaves the westbound lanes beside a yellow-nosed barrier, and east of it the median is bare soil and grass. Zebra crossings span the two northern driveways, with a yellow kerb at the mapped crossing. The northern side is concrete forecourt in front of unmapped shops and turns to soil and grass at the foot of the hill. The southern side has a sidewalk, a fence and dense palms and shrubs. All widths, heights, the barrier and pier spacing and the positions of palms and poles are estimates. The long canopies over the median west of the station, temporary sheeting, portable crowd barriers, street stalls, painted lettering and vehicles are left out.

This is a quick pass. Every height, width and depth not tagged in OpenStreetMap is an estimate read by eye from open photos. Sides that no photo shows stay plain. Vehicles, people, lettering and logos are left out. Report corrections in [#169](https://github.com/Rolilink/open-pty/issues/169).

| Feature | Name | Tagged levels | Observed in photos | Unseen or plain | Estimates |
| --- | --- | --- | --- | --- | --- |
| w622376477 | Westbound carriageway | — | Along its length in 316839464831072, 775253074598183, 1015223287052324, 3624871131061271, 1492927301314246, 436247212662950 | — | width 6.2 m ±0.6, barrier 0.7 m ±0.1, green posts 0.95 m ±0.15 |
| w622376476 | Eastbound carriageway | — | Along its length in 755217329849352, 439448728972549, 1250843469215532, 341630588782281, 486115717411995, 989273232664479 | — | width 6.2 m ±0.6, sidewalk 2.8 m ±0.6, fence 2.0 m ±0.3, palms 10 to 13 m ±2 |
| w620697035 | Eastbound approach from the west | — | 755217329849352, 439448728972549, 443091688481350 | — | width 6.2 m ±0.6, opening to 11 m at the clip end |
| w346387797 | U-turn east of the station | — | 1389304891755680, 466437475717540, 456587706722390, 775253074598183, 486115717411995 | — | lane 4.4 m ±0.6, yellow barrier nose 0.7 m ±0.1 |
| w1088632425 | North bus lane in the median | — | Seen across the barrier in 1461857927803727, 1015223287052324, 481649567714182, 436247212662950 | Stretch west of the station partly hidden by sheeting | width 4.6 to 6 m ±1.5 |
| w1088632426 | South bus lane in the median | — | Seen across the barrier in 755217329849352, 439448728972549, 341630588782281, 423420534013223 | Stretch west of the station partly hidden by sheeting | width about 6.5 m ±1.5 |
| n12256290513 | Crossing over the northern driveway | — | 481649567714182, 1015223287052324 | — | zebra 8.4 m long and 3.0 m wide ±0.8 |
| w1324489181 | Walk from the north entrance to the crossing | — | 3624871131061271, 481649567714182, 1492927301314246 | — | walk 3.0 m ±0.8 at sidewalk level |
| w1324489182 | Walk to the south entrance | — | 439448728972549, 755217329849352 | — | paved apron about 9 m deep ±1 |
| w1324835885 | Walk to the north median stair | — | Seen at a distance in 2819169241576318, 436247212662950 | Mostly hidden by sheeting; left as plain paving | walk 3.0 m ±1 |
| w1324835888 | Walk to the south median stair | — | Seen at a distance in 439448728972549, 755217329849352 | Mostly hidden by sheeting; left as plain paving | walk 3.0 m ±1 |

## Departures from the map

- w622376476: centre moved 1.8 m north and width cut from 11 m to 6.2 m between x 575 and 670, following the shared section; moved up to 2.5 m south beside the U-turn to make room for its exit leg.
- w622376477: centre moved 0.8 to 1.5 m north and width cut from 11 m to 6.2 m between x 575 and 670; the inner kerb opens up to 1.5 m near x 670 so the mapped line stays on the road; moved 2 to 4 m north between x 680 and 740 to make room for the U-turn entry.
- w622376477, w620697035, w346387797: surfaced as concrete slabs, as the joints in the photos show, although tagged asphalt.
- w346387797: legs run parallel to the carriageways, up to 2.2 m off the mapped line, with a 4.4 m lane; the mapped line stays on road-level paving.
- w1088632425: bus lane drawn 0.2 to 3.1 m north of its mapped line, just behind the barrier.
- w1088632426: bus lane drawn 2.3 to 5.1 m north of its mapped line, which falls inside the eastbound carriageway.
- w692009182 widened from 4 m to 9 m, w692009183 to 7 m, w180049503 to 8 m and w1324490461 to 6.5 m to match the mouths in the photos.
- w1264663535, w1324835891, w1324835890: service lanes behind the north footbridge drawn as forecourt paving.
- The floor rises 0.1 m at both clip ends and up to 0.6 m in the last metres at the north-east end to cover the old map ribbons.

## Open points

- The south sidewalk beside the station has a kerb about 0.5 m high in the photos; it is kept at the standard sidewalk level to meet the entrance.
- The long canopies over the median west of the station are not modelled, and the ground under them is guessed.
- The barrier beside the U-turn exit ends sooner than in the photos so that it stays off the mapped centre line.
- No opening in the barriers was seen for the two walks from the median stairs.
- Old map ribbons still show through by up to 3 cm in the last metre at the west clip end (25 m2).
- Pier positions are evenly spaced estimates and may be several metres off the real piers.
- The calibrated eastbound cameras sit on the outer kerb; the paired renders move them about 2.7 m into the lane.

## Evidence and placement

The [register](smisidrovia.sources.json) lists 11 OpenStreetMap features, 20 Mapillary photos and 0 Wikimedia Commons photos with dates, creators, links, terms and what each one shows. The photos informed original geometry. The export contains no source photos.

Building outlines and road widths come from the pinned city tiles. Tags and versions were read from OpenStreetMap at the instant of the pinned extract, 2026-12-26T21:21:21Z. © OpenStreetMap contributors, ODbL 1.0.

Local origin is 660 m east, -10500 m south in project coordinates. Its vertical offset is 84.943 m. The highest vertex is 17.51 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#S3-smisidrovia), [the street view](https://rolilink.github.io/open-pty/map/#street-centro-smisidrovia) and [the detail](https://rolilink.github.io/open-pty/map/#street-centro-smisidrovia-detail).

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/miguelito_plan.py --write --only smisidrovia
.venv-blender/bin/python -B models/skyline/smisidrovia.py
python3 -B scripts/area_register.py --write smisidrovia
python3 -B scripts/miguelito_plan.py --clear
.venv-blender/bin/python -B scripts/check_blender.py smisidrovia
.venv-blender/bin/python -B scripts/native_lod.py --only smisidrovia
node scripts/check_sources.mjs
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
