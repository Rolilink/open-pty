# P.H. Miramar Plaza · Bella Vista, C1

The two shafts rise from a shared nine-level podium. The origin is the
projected area centroid of w1568902542 v1, at 8.97496023131536° N,
79.52670440071265° W. Blender axes are east, north and up in metres.
Translate the Y-up GLB to X −737.262833, Z −548.606544 in tile
`-1_-1`. The rotation is baked in. Set Y to the estimated EGM2008 site grade of 5.25 m.
Local zero is the foundation, independent of terrain elevation.

## Plans and estimates

The [26 December 2026 Geofabrik Panama extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
gives the [parent](https://www.openstreetmap.org/way/1568902542/history/1)
and [podium](https://www.openstreetmap.org/way/1568902543/history/1)
the same six corners. The street plinth and deck retain the full outline,
including the step along Avenida Balboa. The [west](https://www.openstreetmap.org/way/1258625492/history/3)
and [east](https://www.openstreetmap.org/way/1568902544/history/1)
shafts each retain twelve projected corners. Their plans are 8.37 m
apart at the closest approach. The separate Ph Miramar w1258625494
stays outside this replacement.

OSM tags give 55 levels for the parent and each tower and nine for the
podium. No metric height tags or published dimensions were used. All
heights and design details are estimates. At 3.2 m per level the model
reaches 176 m. The nine levels count toward 55. Above the 28.8 m deck,
46 storeys lead to a 172.8 m roof with the remaining 3.2 m allocated
to service enclosures.

## Visual evidence

[Torres Miramar.jpg](https://commons.wikimedia.org/w/index.php?title=File:Torres_Miramar.jpg&oldid=969730064)
by 123Hollic, own work, Wikimedia Commons, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
Uploaded 16 December 2008. The capture date is ambiguous. The original
shows equal shafts, smoky blue glazing bands,
pale vertical fins, stacked rounded balcony edges and a pale striped
podium with deep slots and softened corners. The placement of galleries
on the recessed shoulders, façade rhythm, paired entrances, finishes and
roof equipment are original interpretations. No tracing or pixels were used.

Retain the photo credit, notices and links, identify changes and share
photo adaptations under the same or compatible terms. Separately,
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Credit produced
works and offer publicly used derivative databases or qualifying changes
under ODbL. See the [source register](miramar.sources.json) for versions,
digests and the scope of verification.

## Rebuilding and checking

Run from the checkout root with Blender Foundation bpy 5.3.1.

```sh
.venv-blender/bin/python -B models/skyline/miramar.py
node scripts/check_sources.mjs
```

The generator uses the local mesh and export utilities in `point.py`.
The 27 named mesh objects in seven collections use 15 finishes. Gallery
stacks and rooftop assemblies share editable mesh data across the pair.
The generator reopens the scene and compares oriented triangles, colours
and finishes after GLB reimport. The far, intermediate and full selections
contain 680, 6,352 and 13,616 triangles. The self-contained GLB groups the
finishes into four indexed primitives. Once registered, run
`.venv-blender/bin/python -B scripts/check_blender.py miramar`.
