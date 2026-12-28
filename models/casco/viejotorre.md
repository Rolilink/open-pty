# Torre de la Catedral de Panamá Viejo

Replace [Mirador de la Torre, w669457331 v5](https://www.openstreetmap.org/way/669457331/history/5)
only, tile `1_-3`. The five mapped plan vertices give an area of 77.67 m²
and centroid 9.006701071087436, −79.48525558235049 at city X 3820.739376,
Z −4059.175163 m. The local zero is the foot of the tower. Suggested host
grade 7.32 m ASL, subject to local ground placement. The DSM-derived
sampler returned 7.33–7.42 m at the tile corners of the footprint.

**Height is a model estimate of 30 m above grade.** The mapped ruin has
no metric height or level count. The tower is an original interpretation
with a rectified 7.58 × 8.32 m masonry shell, inset about adjoining ruins,
rotated 9° east of the city X axis toward north. The broken parapet, open
belfry, two intermediate window tiers, lower arches, weathered courses and
lookout at 22.2 m are illustrative. The switchback stair, screens and
rails illustrate access. Their positions and dimensions are estimates.

## Evidence

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[Geofabrik Panama 2026-12-26](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Projected into
city metres using the pinned extract. Credit the database on public
produced works and offer publicly used derivative databases or their
qualifying changes under ODbL.

[Panamá Viejo](https://commons.wikimedia.org/wiki/File:Panam%C3%A1_Viejo.jpg),
[Panamá Viejo – 55395250383](https://commons.wikimedia.org/wiki/File:Panam%C3%A1_Viejo_-_55395250383.jpg)
and [Panamá Viejo – 55395119921](https://commons.wikimedia.org/wiki/File:Panam%C3%A1_Viejo_-_55395119921.jpg)
by **xiquinhosilva**, 26 January 2026, via Flickr and Wikimedia Commons,
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The
[source register](viejotorre.sources.json) records each original link,
revision, byte count and digest. All three Commons file versions matched
their individual SHA-1 values and had passed Flickr licence reviews.
Preserve attribution, notices and licence links, indicating any changes.
There is no share-alike requirement for the photographs.

In Commons files 199077690 and 199077669, pty-lead's in-memory luminance
review found three separated dark spans on the bright belfry face at
20–22% of image height and one opening below. This supports the broad
count. Repeating three round-headed arches on each of four faces is an
estimate, as are the widths, curvature and spacing. Aggregate colour
statistics informed the palette.
No camera locations, tracing, saved images, embedded textures or prior
tower geometry. Nearby models served only as collision obstacles.

## Reproduction and checks

From the project root with Python 3.13 and Blender Foundation bpy 5.3.1
in background mode, run

```sh
.venv-blender/bin/python -B models/casco/viejotorre.py
node scripts/check_sources.mjs
```

The generator reopens the editable metric scene, checks manifold edges
and Principled colours, exports four vertex-coloured meshes and reimports
the GLB. Native coordinates are east, north, up. GLB coordinates are
east, up, south. The 26 parts in five collections have 11 materials.
Far, Mid and Near contain 840, 4,116 and 14,548 triangles respectively.
The far silhouette retains 87.5% of the near plan projection and reaches
the same 30 m peak.

In-memory rays verified twelve through-arches, solid separating piers,
the original clear apex and single openings below at all three levels
of detail. The lower-detail meshes are subsets of the tested full mesh.
The minimum projected gaps across all levels are 0.11 m to the cathedral
ruins, 2.12 m to Cabildo and 27.22 m to Casas Terrín.
