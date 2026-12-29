# P.H. Punta Roca · Punta Paitilla

## Site and height

Replace only `w336197254` in tile `0_-1`. The grade origin is the projected
outline centroid at 8.971181746484897, −79.51752949430094, or city X 271.67410,
Z −130.70234 m. Host grade 0 m ASL, flat to 83 m and blended to 115 m. The model already
includes the 42.756524338° rotation from east along the Calle Alberto Boyd
frontage. Blender uses east, north, up in metres. The GLB uses east, up, south.

[OpenStreetMap way 336197254 v4](https://www.openstreetmap.org/way/336197254/history/4)
has five distinct plan nodes, approximately 31.74 × 31.26 m and 992.07 m².
The tile simplifies one nearly collinear vertex. The PBF gives 44 levels
and no height in metres. The generic tile estimate is 140.8 m.
[Condominio Punta Roca, Spanish Wikipedia revision 176452251](https://es.wikipedia.org/w/index.php?title=Condominio_Punta_Roca&oldid=176452251)
places the tower within 2 m of the centroid and reports a **129 m roof**
and **138 m maximum**. These are published secondary figures. Use
`heightM: 138`. The article lists 46 floors. The reason for the count
difference is unresolved.

The podium is inset along three shared boundaries with The Point
(`w336197255`), Maresias (`w336197257`) and `w336197253`. A clearance
check against the existing viewer geometry of The Point found its base
reaches roughly 0.8 m inside the mapped edge. The new podium clears it.
The existing building supplied no architectural reference.

## Evidence and interpretation

[Condominio Punta Roca.jpg](https://commons.wikimedia.org/w/index.php?title=File:Condominio_Punta_Roca.jpg&oldid=1139855481)
by **123Hollic**, captured 3 December 2008, via Wikimedia Commons,
[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
The [original upload declaration](https://commons.wikimedia.org/w/index.php?title=File:Condominio_Punta_Roca.jpg&oldid=18008263)
identifies the photographer and own work. The original upload note gives
03-12-08. Both JPEGs have camera timestamps on 3 December 2008, resolving
the malformed date in the page summary. Rotatebot corrected orientation
in 2011. Both the archived original and current file matched the file
history SHA-1 values. The [source register](roca.sources.json) pins both
versions, SHA-256 digests, description revisions, attribution and terms.

The small, partially obscured view supports repeated blue-grey bands,
warm vertical accents and a raised tapering crown. All finer geometry
and finish colours are estimates. For the mapped 44-level rhythm the
design assigns five levels to the base up to 15.9 m, 37 regular tiers
at 2.9 m and two recessed tiers above 123.2 m. The exact distribution,
chamfers, balcony layout, symmetry, penthouse, cap profile and finial
are inferred. The street entrance, garage use, screens, gates, steps
and canopy are illustrative. The photograph cannot verify the street
front or all four sides.

123Hollic’s photograph uses CC BY-SA 3.0. The article by Spanish
Wikipedia contributors uses CC BY-SA 4.0. Only factual observations informed this
original model. No traced or reproduced media, article text or textures.
Retain creator, source, notices, licence and changes for reused CC material.
Distributed adaptations require the same or a compatible licence.
Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[Geofabrik Panama extract, 26 December 2026](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Credit the map
on public produced works. Make publicly used derivative databases available
under ODbL with source or qualifying changes.

## Reproduction and checks

From the standalone repository root with Python 3.13 and Blender Foundation
bpy 5.3.1 in background mode, run

```sh
.venv-blender/bin/python -B models/casco/roca.py
node scripts/check_sources.mjs
```

The generator reopens the native scene, checks closed mesh edges and
Principled colours, exports four self-contained vertex-colour batches
and compares reimported geometry and colours. The native file retains
54 editable parts in five collections, with 19 materials. Unprefixed
parts give 632 triangles at distance. Including `Mid ` gives 2,892 triangles.
Adding `Near ` gives 12,660. All levels reach 138 m.

Local checks on 28 December 2026 found zero vertex and surface-area
deviation at the project verifier's precision. The projected footprint
covers 94.1% of the PBF polygon at both near and far detail. The far mesh
retains 98.2% of the near roof projection above 125 m. In-memory Three.js
checks passed for geometry, material batches, metadata, tile containment,
clearance, roof and entrance heights. Inspected local full-height, crown,
balcony and street views, including a second threshold view after seating
the canopy posts on the steps. No inspection images retained.
