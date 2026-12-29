# Panama City skyline

The table below records the original procedural collection. The viewer retired its version of The Point in checkpoint 21. See [the current Blender source, placement and credits](point.md). [Ocean Two](ocean.md) also moved to Blender in checkpoint 22. Prior credits remain here for historical reference.

Call `build(THREE)` from `index.js`. Each record carries WGS84 latitude and longitude, height in metres, source URLs, and the OSM IDs to suppress in the ordinary building layer. Place its Group once at the ground elevation of that point. Local +X is east, +Y up and +Z south. Rotations are already baked in. Each landmark uses one indexed vertex-colour mesh, with no textures, network requests or external loaders.

## Placement and attribution

Ground origins are polygon area centroids of the linked building ways in the project's [Geofabrik Panama extract](https://download.geofabrik.de/central-america/panama.html). Ground plans use simplified local metre offsets and approximate bearings from the same ways. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Retain that credit in the viewer. The coordinates identify mapped podium centres, which can differ from a tower pin or a street entrance.

Heights follow the linked individual articles by Wikipedia contributors ([CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)). The procedural models interpret architectural features from open references. No photo pixels, traced imagery, text, logos or private data are included.

| Building and height source | Ground footprint | Published height | Modeling choices and estimates |
| --- | --- | ---: | --- |
| [F&F Tower](https://en.wikipedia.org/wiki/F%26F_Tower) | [383703904](https://www.openstreetmap.org/way/383703904) | 242.9 m | Approx. 38 × 44 m base. The article and OSM give 52 levels. The [twist list](https://en.wikipedia.org/wiki/List_of_twisted_buildings) gives 53 and 315° overall. Model distributes 315° across 40 stepped plates above 12 podium levels, with estimated 29 m typical width and a tapered fin from 214 m. |
| [JW Marriott Panama](https://en.wikipedia.org/wiki/JW_Marriott_Panama) | [886544488](https://www.openstreetmap.org/way/886544488) | 284.4 m | Published 70 floors including 13 base floors. Approx. 112 × 92 m base to 46 m. West-facing opening, V plan, curved white ribs, balcony projections, bridge at 149 m and deck pools are estimates. |
| Retired · [The Point](https://en.wikipedia.org/wiki/The_Point,_Panama_City) | [336197255](https://www.openstreetmap.org/way/336197255) | 266 m | 67 floors represented by six parking bands, 60 residential terraces and penthouse. Estimated 24 m podium, offset bays, curved balcony ends and floating roof slab. |
| [BICSA Financial Center](https://en.wikipedia.org/wiki/Bicsa_Financial_Center) | [387006639](https://www.openstreetmap.org/way/387006639) | 267 m | Both [Spanish](https://es.wikipedia.org/wiki/Bicsa_Financial_Center) and English articles agree on height. OSM and Spanish give 68 floors, English 66. Bands suggest storeys only. Approx. 33 × 60 m shaft, bronze glazing, fin lengths and projecting crown are estimates. |
| [Ocean Two](https://en.wikipedia.org/wiki/Ocean_Two) · retired, [current scene](ocean.md) | [386075633](https://www.openstreetmap.org/way/386075633) | 245.7 m | OSM rounds to 246 m. Mapped [73-level shaft](https://www.openstreetmap.org/way/1317933093) at the south end of a [six-level podium](https://www.openstreetmap.org/way/1317933096). Estimated 59 × 79 m base, setbacks near 121 and 178 m, projecting balcony stack and simplified mechanical crown. |
| [Pearl Tower](https://en.wikipedia.org/wiki/Pearl_Tower) | [548994115](https://www.openstreetmap.org/way/548994115) | 242 m | OSM gives 242.2 m. The linked [70-level tower](https://www.openstreetmap.org/way/1310746022) and [six-level base](https://www.openstreetmap.org/way/1310746024) guide the curved footprint. Belt courses near 89 and 166 m and roof cap proportions are estimates. |

## Visual references

Wikimedia Commons views used for observation only. Mario Roberto Durán Ortiz (Mariordo) made the 2013 views under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).

- F&F [oblique](https://commons.wikimedia.org/wiki/File:Panama_08_2013_F%26F_Tower_7101.JPG) and [2015 elevation](https://commons.wikimedia.org/wiki/File:F%26F_Tower_03_2015_Panama_1341.JPG) by Mariordo, the latter under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- Marriott [atrium](https://commons.wikimedia.org/wiki/File:Panama_08_2013_Trump_Ocean_Tower_7085.JPG) and [street context](https://commons.wikimedia.org/wiki/File:Panama_08_2013_Trump_Ocean_Tower_7086.JPG) by Mariordo. The [side view](https://commons.wikimedia.org/wiki/File:Side_view_JW_Marriott_Panama_2022-11-28.jpg) is by Em3rgent0rdr, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- [The Point](https://commons.wikimedia.org/wiki/File:Panama_08_2013_The_Point_7030.jpg), [Paitilla skyline](https://commons.wikimedia.org/wiki/File:Panama_08_2013_7046.JPG) and [BICSA](https://commons.wikimedia.org/wiki/File:Panama_08_2013_BICSA_7028.JPG).
- Ocean Two [ocean-facing bays](https://commons.wikimedia.org/wiki/File:Ocean_two.jpg) and [stepped silhouette next to Vitri](https://commons.wikimedia.org/wiki/File:Torre_Vitri_centro.jpg) by 123Hollic, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
- [Pearl Tower](https://commons.wikimedia.org/wiki/File:Rascacielo_Pearl.jpg) by Josesuarez53, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Verification

Run `node --test models/skyline/skyline.test.js` at the repository root. Tests check group independence, metadata, extents, finite attributes, triangle areas, geometry budget and mapped ground corners. For visual checks, compare views from the west, southeast, southwest and northeast, including an elevated view of the podiums and crowns. These are simplified skyline exteriors. Interior spaces, exact floor heights, glazing colours, roof equipment and structural details are illustrative.
