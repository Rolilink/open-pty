# Biomuseo · Calzada de Amador, Panamá

`build(THREE)` in `index.js` returns one landmark. Use the returned latitude
and longitude, place the group at grade, and suppress **w74450873**. The
geometry already has its final orientation in metres, X east, Y up and Z
south. The group contains one opaque vertex-colored mesh with 16-bit indices,
10,374 vertices and 4,844 triangles. It uses back-face culling
and includes roof soffits, fascias and the underside of the raised deck.

## Placement and evidence

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/). The local
[Geofabrik Panama extract](https://download.geofabrik.de/central-america/panama.html)
in `.cache/panama-latest.osm.pbf` had replication timestamp
`2026-12-26T21:21:21Z`. [Way 74450873](https://www.openstreetmap.org/way/74450873)
version 18 provides the museum outline, name and identity. Way
[687411132](https://www.openstreetmap.org/way/687411132) extends over the
grounds and stays in the map. The [drop-off](https://www.openstreetmap.org/way/387009650),
[north steps](https://www.openstreetmap.org/way/1313553712) and
[garden steps](https://www.openstreetmap.org/way/1313553714) help locate
the entrances. The separate paths and drives remain in the city layer.

The OSM outline spans approximately **80.0 × 108.9 m**. Plan coordinates
in the source files are offsets from 8.9325° N, 79.545° W using the city
scales 109,967 m per degree east and 110,601 m per degree south. Triples
are ordered `[east, south, height]`. The mesh builder converts them to Three
coordinates and centers the complete envelope, including the projecting
café roof. The returned anchor is about **8.9319232, −79.5447725** or
**(−2724.16, 4211.34)** in city X/Z. Precision is for repeatable placement.

## What is estimated

The way has neither a height nor a level count. **28.2 m** is a model
estimate to the highest red ridge above local ground. The canal elevations
show roughly 28 m of rise for about 110 m of projected building width.
The orange block and the south glass gable set the scale in the two long
views. The relative positions of the café arch, red cone and yellow drums
help separate the roof planes in depth. The highest thin aerials are omitted.

| Element | Modeled dimensions and assumptions |
| --- | --- |
| Full envelope | 83.56 m east–west, 110.40 m north–south |
| North | 14.77 m orange box, three cobalt peaks near 17 m, folded yellow drop-off |
| Center | Open 4 m deck, branching steel braces and overlapping red, green, blue and yellow skins |
| West | Slanted red light well about 19 m high, rolling orange café canopy about 13.8 m high |
| South | Stepped yellow drum about 16 m high, blue roof descending to a 4.6 m eave |
| East | Red gallery and projecting return with a glazed band, inferred especially from the distant east view |

Twenty roof surfaces use 83 quadrilateral patches. Each has a separate
underside and a perimeter return. Skin depths of 0.25–0.40 m include the
visible edge trim. Roof seams, hidden junctions, structural sections,
stairs, landscaping and colors are approximations. Closed shells intersect
where members meet. This is an exterior visualization with opaque glazing,
without interior exhibits or a modeled park. All geometry is procedural.
No imagery, map tiles, textures or third-party mesh files are embedded.

## Open photographic references

The pick panel links to the footprint and five principal views. The
following Wikimedia Commons photographs informed shape and color. The
construction views help locate the exposed frame. Later views guide the
finished roof colors.

- [IsabellaKadoch, canal elevation](https://commons.wikimedia.org/wiki/File:Biomuseooo.jpg)
  and [Bärbel Miemietz, ship view](https://commons.wikimedia.org/wiki/File:2026-03-15_Biomuseo_Panam%C3%A1_1380861.jpg)
  ([CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)).
- F Delventhal, [oblique view](https://commons.wikimedia.org/wiki/File:Biomuseo_%2810243255965%29.jpg)
  and [long view](https://commons.wikimedia.org/wiki/File:Biomuseo_%2810229212235%29.jpg),
  and [David Stanley, canal view](https://commons.wikimedia.org/wiki/File:Biomuseo_of_Panama.jpg)
  ([CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)).
- ArnoldReinhold, [rear, cropped](https://commons.wikimedia.org/wiki/File:Biomuseo_rear_stereo_pair_R.agr_%28cropped%29.jpg),
  [café](https://commons.wikimedia.org/wiki/File:Biomuseo_cafe_view.agr.jpg),
  [ceiling](https://commons.wikimedia.org/wiki/File:Biomuseo_ceiling_detail.agr.jpg)
  and [structure](https://commons.wikimedia.org/wiki/File:Biomuseao_structure_detail.agr.jpg)
  ([CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)).
- Richard N Horne, [forecourt](https://commons.wikimedia.org/wiki/File:Frank_Gehry%E2%80%99s_Biomuseum.jpg),
  [stair](https://commons.wikimedia.org/wiki/File:Frank_Gehry%E2%80%99s_Biomuseum_entrance.jpg)
  and [skyline context](https://commons.wikimedia.org/wiki/File:Frank_Gehry%E2%80%99s_Biomuseum_viewed_from_aboard_ship_close_to_the_south_end_of_the_Panama_Canal.jpg)
  ([CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)).
- Editorpana, [north approach](https://commons.wikimedia.org/wiki/File:Biomuseo_panama.jpg)
  ([CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)),
  [construction](https://commons.wikimedia.org/wiki/File:Biomuseo.jpg)
  and [distant structure](https://commons.wikimedia.org/wiki/File:Museo_biodiversidad.jpg),
  plus [Ayaita, east view](https://commons.wikimedia.org/wiki/File:CintaCostera3_Biomuseo.jpg)
  (latter three [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)).
- [Michael Gallagher, early design model](https://commons.wikimedia.org/wiki/File:Gehry_design_for_BioMuseo%2C_Panama%2C_January_2011-_Global_Plants_Initiative_meeting.jpg)
  ([CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/)), used for context.

## Checks

Run `node --test models/amador/biomuseo.test.js`. Tests cover metadata,
mapped corner alignment, the render budget, finite attributes, unit normals,
face area and winding, and edge pairing after welding identical positions.
Downward raycasts verify the exposed colors and heights and pick through
several distinct roof layers to the raised atrium deck.

A local plan check compared the polygon in city tile `-2_2` (about 4,074 m²)
with the union of the modeled wall rings, decks, stairs and garden bank.
Intersection over union was **93.7%**. Including the roof overhangs and
framing covered **99.8%** of the mapped polygon, with **83.6%** intersection
over union. The larger projection is expected for the broad eaves. These
metrics check plan placement only. Browser-free depth-buffer previews of
the generated triangles were checked from the canal, the approach, above
and the southeast. No preview files are required.
