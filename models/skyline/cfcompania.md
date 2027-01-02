# Casco Antiguo · Compañía de Jesús y Arco Chato

[Issue #1598](https://github.com/Rolilink/open-pty/issues/1598) · [Editable Blender scene](cfcompania.blend) · [GLB](cfcompania.glb) · [Generator](cfcompania.py) · [Plan](cfcompania.plan.json) · [Sources](cfcompania.sources.json)

At La Compañía, look for the stone and brick front with paired columns on two levels, the curved gable with its round opening, and the stout two-stage tower that stands forward on the corner. At Santo Domingo, pass the lime-washed brick front with its worn sandstone niche and its free-standing ring and find the very low brick arch across the nave. The white chapel beside it has three green round-headed doors, an oval window and a small belfry.

All heights and most widths are read by eye from photos, about half a metre in plan and a tenth in height. The flat arch stands 7.35 to 8.25 m behind the front, and photos do not settle that distance. The upper front is set 0.72 m thick between two thicker side piers, tuned until the sky seen through its windows matches the plaza photo. The portal and the broken end of the wall on Calle 3a can be off by 1.5 m. Stains and lost plaster follow the photos in place and tone, not stone by stone. The south side of the chapel is compressed to fit its mapped length. Several inner and rear walls are inferred and listed by building. The long wall on Calle 7a and the nave of La Compañía are known only from photos of 2015 and 2017. Parts marked as inferred follow the materials, rhythm and roofs of the surrounding blocks. They are not observations. Vehicles seen in the photos are left out. Signs are blank panels. Report corrections in [#1598](https://github.com/Rolilink/open-pty/issues/1598).

| Feature | Name | Observed in photos | Inferred |
| --- | --- | --- | --- |
| w666335620 | Iglesia de la Compañía de Jesús | Main front, south and west faces of the tower, the wall and portal on Calle 7a Oeste, and the inner face of the west wall. The Calle 7a wall was only seen at an angle | North end wall with a wide blind arch, from a glimpse through the main gate. Outer west wall, the inside of the tower and its north face with doorway, blocked arch and string course, and the backs of the front and of the street wall, all drawn from the visible masonry. The wall tops seen from above, the wall thickness at the round opening, the ragged edge where the pebble forecourt meets the street floor, and the exact place of each plant |
| w301268840 | Arco Chato, church ruin of Santo Domingo | South front and its back, flat arch, nave recesses, Calle 3a wall with portal and low yard wall, south face of the sanctuary wall, and the patio side near the doorway | North-east annexe with its rubble walls, earth floor and palm, and at its south end an old doorway closed with coursed masonry set 13 cm behind the wall face, the north face of the sanctuary wall, the northern part of the east wall with two brick pier stumps at its joints, the low stub beside the white gable, and the raised edge and soil of the palm bed behind the yard wall, all from the exposed masonry of the ruin |
| w301268554 | Museo de Arte Religioso Colonial, former chapel of Santo Domingo | West gable with belfry and terrace, south side on Avenida A, the west end of the north wall and the south half of the west gallery | East half of the chapel north wall, the south gallery beyond its west end, the north half of the west gallery, the small white north-east room under its lean-to roof, the east party wall, the full extent of the patio and its circles, and the roof from above, repeated from the visible corner of the patio |

## Evidence and placement

The [register](cfcompania.sources.json) lists 3 OpenStreetMap features, 15 Mapillary photos and 14 Wikimedia Commons photos with dates, creators, links, terms and what each one shows. The photos informed original geometry. The export contains no source photos.

Local origin is -1535 m east, 2030 m south in project coordinates. Its vertical offset is 5.100 m. The highest vertex is 27.05 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#H1-cfcompania), [the street view](https://rolilink.github.io/open-pty/map/#street-centro-cfcompania) and [the detail](https://rolilink.github.io/open-pty/map/#street-centro-cfcompania-detail).

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/area_plan.py --write --only cfcompania
.venv-blender/bin/python -B models/skyline/cfcompania.py
.venv-blender/bin/python -B scripts/check_blender.py cfcompania
.venv-blender/bin/python -B scripts/native_lod.py --only cfcompania
node scripts/check_sources.mjs
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
