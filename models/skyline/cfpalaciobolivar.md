# Casco Antiguo · Palacio Bolívar

[Issue #1598](https://github.com/Rolilink/open-pty/issues/1598) · [Editable Blender scene](cfpalaciobolivar.blend) · [GLB](cfpalaciobolivar.glb) · [Generator](cfpalaciobolivar.py) · [Plan](cfpalaciobolivar.plan.json) · [Sources](cfpalaciobolivar.sources.json)

Walk Calle 3ra from the plaza: sixteen quiet ochre bays between white pilasters, a row of small arched windows under a crested parapet, two mint portals with blue-grey columns and the low steel gate between them. Look through the gate to the patio and the sea. Round the north corner the ornate front gives way to a long three storey wing with dark sheet awnings and deep eaves.

All heights and depths are estimates read from photos; only the outline is mapped. The map terrain falls about 2.6 m along Calle 3ra where the photos show about 0.6 m, so plinth, windows, portals and gate step down bay by bay while the string course, arcade and cornice stay level. The bays on both sides of the free north-west corner share one level, as the photos show. Because of the same terrain the sea wing storeys are about 15 percent taller than they look. The sea wing and the east side were seen only from across the bay except for the first western bays. The walls to the service yard and the church, the small stair block, the north side of the patio and most of its east side were not seen. Carved emblems are abstract, name signs are blank panels, and the light frame over the patio with its edge beam is a guess from striped shadows and two tall columns. Parts marked as inferred follow the materials, rhythm and roofs of the surrounding blocks. They are not observations. Vehicles seen in the photos are left out. Signs are blank panels. Report corrections in [#1598](https://github.com/Rolilink/open-pty/issues/1598).

| Feature | Name | Observed in photos | Inferred |
| --- | --- | --- | --- |
| r17595349 | Palacio Bolívar | the whole west front with portals and gate; the free 5.7 m of the south front; the north return; the sea wing, near at its west end and from afar elsewhere; the white east end and the north and south parts of the east wing from afar; the south half of the west side and part of the south side of the patio with its floor, one stair and two columns | the south wall of the sea wing and the stair block at the inner corner, from the rhythm of the north side; the walls and light well to the church, as plain plaster with service windows; the middle of the east wing behind a large tree, as more of the same loggias; the north side and most of the east side of the patio and the mirrored stairs, from the sides seen; two of the four columns and the light frame they carry; roof pitches, ridge heights and the line between tile and sheet; the low zone stepped to the map terrain; the size and far end of the steep cross roof behind the south portal, of which only the street end shows; the rails of the ground floor loggia |

## Evidence and placement

The [register](cfpalaciobolivar.sources.json) lists 1 OpenStreetMap features, 11 Mapillary photos and 6 Wikimedia Commons photos with dates, creators, links, terms and what each one shows. The photos informed original geometry. The export contains no source photos.

Local origin is -1410 m east, 1810 m south in project coordinates. Its vertical offset is -0.700 m. The highest vertex is 19.74 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#H2-cfpalaciobolivar), [the street view](https://rolilink.github.io/open-pty/map/#street-centro-cfpalaciobolivar) and [the detail](https://rolilink.github.io/open-pty/map/#street-centro-cfpalaciobolivar-detail).

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/area_plan.py --write --only cfpalaciobolivar
.venv-blender/bin/python -B models/skyline/cfpalaciobolivar.py
.venv-blender/bin/python -B scripts/check_blender.py cfpalaciobolivar
.venv-blender/bin/python -B scripts/native_lod.py --only cfpalaciobolivar
node scripts/check_sources.mjs
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
