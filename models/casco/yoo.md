# YOO Panamá · Avenida Balboa

[Native Blender scene](yoo.blend) · [Generator](yoo.py) · [GLB](yoo.glb) ·
[Machine-readable credits](yoo.sources.json)

## Placement and ownership

Replace only **w387006638** in `-1_-1`. Place the ground origin at
**8.97647278633964, −79.52350474464468**, projected X **−385.406254**,
Z **−715.896642**. The integrated base is **5.10 m ASL**, padded to 108 m and
blended to 145 m. Raw ground samples at the four corners range from 5.12 to 6.64 m
ASL. The grid is levelled to seat the full plinth. The entrance
faces the bay across the mapped frontage drive, way 793806352.

Blender uses metres, X east, Y north and Z up. The GLB has X east, Y up
and Z south. Both already contain the 11.077245° rotation of the bay
frontage. The model height is **247 m** above the base, from the OSM
height tag. The recommended bay view targets (−385, 125, −716) with
a distance of 365 m, bearing −10° and pitch 5°. For the street entrance
target (−377, 15, −674) at 38 m, bearing 23° and pitch 2°.

## Extent and interpretation

The PBF records one quadrilateral of about 42.37 × 92.33 m and 3,911 m².
It contains no separate tower or podium parts. The model uses one connected
residential mass with bay and city faces joined through a recessed core.
The two sides step back at different levels. The full outline is retained
at the base. The closest mapped building is w1220432250, 3.90 m away.
The gaps to PH Waters on the Bay (w844316664) and Princesa y Condesa del
Mar (w146804082) are 6.84 m and 11.94 m. All remain separate.

The **78 levels** are tagged. Their distribution is estimated as a lobby,
seven screened podium levels, 68 repeated residential levels and two upper
levels on the bay side. The terrace at 28.47 m, transfer to the main
shaft at 30 m, three-metre typical pitch, shorter rear stack, glazing,
blade walls, balcony depth and rail heights, mechanical screens, canopy,
doors and entrance steps are original visual estimates. No architectural
plans or measured floor schedule were available.

## Source record and reuse

The [source ledger](yoo.sources.json) records versions, dates, licence
links, attribution, modifications and share-alike conditions. The following
are the evidence used for this model.

- Plan data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
  [Yoo Panama, way 387006638](https://www.openstreetmap.org/way/387006638),
  version 4 dated 4 October 2023, supplies the corners, height and levels.
  The [Geofabrik Panamá extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
  has replication timestamp 26 December 2026 at 21:21:21 UTC. The ledger
  records its SHA-256. Local plan coordinates were projected using the
  city scale. Preserve OSM credit and licence notice. A publicly used
  adapted database carries ODbL share-alike and access requirements.
- [Yoo & Art Tower en el 2013.jpg](https://commons.wikimedia.org/wiki/File:Yoo_%26_Art_Tower_en_el_2013.jpg)
  by Panamá (Stefanlop), Wikimedia Commons, **16 December 2015**,
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
  The date is the file record date. The year in its title is different.
  The file page declares own work and a grant by the copyright holder.
  The structured author record links Panamá to the uploader Stefanlop.
  Checked the original 750 × 1,115 file in memory against the published
  277,954-byte size and SHA-1. Coarse tonal patterns informed the light
  and dark vertical divisions, stepped silhouette and repeating bays.
  There was no tracing, image reproduction, texture use or saved photo.
- [Arts Tower, Spanish Wikipedia revision 176573654](https://es.wikipedia.org/w/index.php?title=Arts_Tower&oldid=176573654),
  Spanish Wikipedia contributors, 3 December 2026,
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
  The reported 246.8 m, 78 levels and bay/city orientation were used as
  factual cross-checks. No article text or illustrations are reproduced.

For redistribution of the CC material, retain creator and source credits,
licence links and notices, and identify changes. Share adaptations under
CC BY-SA 4.0 or a permitted compatible licence without additional restrictions.
No Mapillary, street-view or proprietary imagery is used here.

## Reproduction and checks

Tested with Python 3.13 and Blender Foundation bpy 5.3.1 in background
mode. From the repository root the first command regenerates both assets.

```sh
.venv-blender/bin/python -B models/casco/yoo.py
.venv-blender/bin/python -B scripts/check_blender.py yoo
```

The scene has 48 editable meshes in five collections and 18 named
finishes. The generator disables backups, reopens the file, checks
manifold edges and synced Principled and diffuse colours, then batches
a separate viewer copy. The uncompressed GLB contains four vertex-coloured
primitives for concrete, glass, metal and paint. Reimport matches every
world triangle at 0.1 mm precision, palette, bounds and surface area.
The repository Blender validator also reported zero vertex and area
deviation with the proposed placement record.

| Level | Selection | Triangles | Height |
| --- | --- | ---: | ---: |
| Far | Omit `Near ` and `Mid ` | 708 | 247 m |
| Mid | Omit `Near ` | 4,612 | 247 m |
| Near | All parts | 13,940 | 247 m |

Projected triangle unions at 2 mm precision gave 99.99% intersection over
union with the tile footprint. Far retains 99.57% of the near projection
above 125 m. Tests check containment, neighbour and service-road clearances,
the eight entrance steps, terrace rows, crown and credit metadata. Offline
inspection used the GLB in isolation and with neighbouring tile footprints
at their mapped or estimated heights. No stills are retained.
