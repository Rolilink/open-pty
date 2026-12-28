# Centro de Visitantes de Miraflores

Replace [w388289618 v2](https://www.openstreetmap.org/way/388289618/history/2)
only in tile `-4_-2`. The museum [n1538872772 v10](https://www.openstreetmap.org/node/1538872772/history/10)
identifies the site. The eight-corner public building polygon covers
1,661.72 m². Place the origin at its centroid, latitude 8.997135280315572,
longitude −79.59106676152072, city X −7814.998564 and Z −3001.189138 m.
The −44.507876° rotation is baked in. Blender axes are east, north, up,
and GLB axes east, up, south in metres.

**Estimated height 32 m above grade.** The PBF provides neither height
nor level count. The host grade is 7.86 m ASL, giving an estimated summit
of 39.86 m ASL. The pre-pad DSM-derived model surface ranged from 6.71 to
8.39 m at footprint corners. This model includes no grading, shoreline,
off-lot stairs, cinema or chamber works.

The original design interprets the projecting northeast bay as the
entrance and places the open galleries along the southwest lock frontage.
Slab tops at 12.35, 16.55, 20.75 and 24.95 m are illustrative. The first
is at 20.21 m ASL, above the adjacent modeled chamber edge near 19.4 m.
The number and spacing of decks, entrance, screens, materials, roof,
service core and window layout are estimates. The chamber mesh served
only for collision clearance. No earlier visitor model was used.

## Credits

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[Geofabrik Panama 2026-12-26](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Projected and
inset the plan. Credit public produced works and offer publicly used
derivative databases or qualifying changes under ODbL.

- [08-130Centro de Visitantes](https://commons.wikimedia.org/wiki/File:08-130Centro_de_Visitantes_-_Flickr_-_Salvador.C.jpg)
  by Salvador.C, 26 June 2010, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/).
  FlickreviewR confirmed the [Flickr grant](https://www.flickr.com/photos/85985753@N04/8031721158/)
  on 29 September 2012.
- [Miraflores Visitors Center at the Panama Canal](https://commons.wikimedia.org/wiki/File:Miraflores_Visitors_Center_at_the_Panama_Canal.JPG)
  by MusikAnimal, 9 February 2013, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
  Own work and grant by the original uploader.

Both original files matched Commons SHA-1 values and byte counts.
The [register](mirador.sources.json) includes revisions, SHA-256 and
licence obligations. Only aggregate colour and contrast statistics were
used for warm exterior and darker glazing choices. No image coordinates,
tracing, retained media or textures. Preserve attribution, notices and
licence links and mark changes. Distributed adaptations of MusikAnimal's
photograph require the same or a compatible licence.

## Checks

From the standalone root using Python 3.13 and Blender Foundation bpy 5.3.1
in background mode, run

```sh
.venv-blender/bin/python -B models/casco/mirador.py
node scripts/check_sources.mjs
```

The generator reopens the editable model, checks mesh edges, triangles
and synchronized Principled colours, then verifies the reimported GLB.
49 parts in five collections use 14 materials. Four vertex-colour export
batches preserve the geometry with zero measured vertex and area deviation.
Far, Mid and Near use 484, 1,396 and 6,892 triangles and all reach 32 m.

The model covers 95.07% of the parent and stays inside it. Far retains
99.80% of the full plan projection. The closest projected chamber gap
is 0.36 m and the nearest other generic building clears by 2.74 m.
Local Three.js checks covered geometry, metadata, entrance roof, viewing
levels and unobstructed outward rays. Numerical visibility samples from
the approach, locks and above found no coincident first hits.
