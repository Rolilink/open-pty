# The Point · Punta Paitilla

Place at 8.971139230206, −79.517835714351 (X 238, Z −126), groundM 0 on the shared Punta Roca pad. Replace **w336197255 only**. No road suppression or terrain changes. Local Blender axes are east, north, up in metres at grade. GLB is east, up, south.

## Plan and evidence

© OpenStreetMap contributors, [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), [attribution](https://www.openstreetmap.org/copyright). The [26 December 2026 Panama extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf) contains [w336197255 v3](https://www.openstreetmap.org/way/336197255/history/3) dated 1 March 2020, tagged **266 m and 67 levels**. It supplies one outline without a separate tower part. The generator projects its twelve corners into a frame rotated 43° from east, insets the podium 0.45 m to separate shared walls and rounds to centimetres. The height is measured from modeled grade.

[Panama 08 2013 The Point 7030.jpg](https://commons.wikimedia.org/w/index.php?title=File:Panama_08_2013_The_Point_7030.jpg&oldid=1322041659), © Mariordo (Mario Roberto Durán Ortiz), 20 August 2013, Wikimedia Commons, [CC BY-SA 3.0 Unported](https://creativecommons.org/licenses/by-sa/3.0/). The creator uploaded their own photograph on 25 August 2013. The original shows blue window grids, pale projecting rounds, vertical piers, stepped penthouses and a raised rectangular cap. Only part of the banded podium is visible. Viewed resized and cropped in memory. No tracing, coordinates from imagery, textures or retained photographs. Photo adaptations require credit, notices, change disclosure and share-alike licensing. [Source manifest](point.sources.json) records exact revisions, digests and obligations.

The shaft location, balcony arcs, entry treatment, unseen elevations, colours, screen profiles and all intermediate heights are estimates. The design allocates seven levels to the 24 m podium, 57 repeating floors at 3.9 m to 246.3 m and three upper levels beneath the roof cap. Thin trim and glass panels are exterior surfaces. This original exterior model has no interiors.

## Reproduction and checks

From the project root with Blender Foundation bpy 5.3.1 run

    .venv-blender/bin/python -B models/skyline/point.py
    node scripts/check_sources.mjs

The reopened native scene contains 21 named mesh parts in seven collections and 16 materials with matching diffuse and Principled values. The unprefixed, Mid and Near cumulative budgets are 364, 6,572 and 11,348 triangles. All retain the 266 m peak and at least 99% sampled crown coverage. The self-contained export is 819,432 bytes with vertex colours and four finishes.

Blender reimport matched oriented triangles, finishes and colours. The independent Blender checker found zero vertex and area delta. Local Three.js tests checked bounds, finite attributes, positive triangle areas and four draws. In-memory views covered shaft, podium and crown. The projected GLB including vertical edges lies at least 0.28 m inside the mapped outline and clears the convex hull of the existing Punta Roca export by over 1.24 m. Roca was used only for collision checking.
