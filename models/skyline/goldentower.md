# Hotel Las Américas Golden Tower Panamá

[Overview](https://rolilink.github.io/open-pty/map/#C1-goldentower) · [Vía Italia](https://rolilink.github.io/open-pty/map/#street-centro-goldentower) · [Entrance](https://rolilink.github.io/open-pty/map/#street-centro-goldentower-detail) · [Blender](goldentower.blend) · [Generator](goldentower.py) · [Plan](goldentower.plan.json) · [Eight street references](goldentower.sources.json)

## Read the curved wall

Look up from the entry. The dark bronze cladding turns a tight corner over tall piers. The horizontal slots stop short of the diagonal join. Across that join, a band of paler glass follows the longer curve toward Avenida Balboa.

- [Entrance](https://www.mapillary.com/app/?pKey=1641188403346259) and [northwest return](https://www.mapillary.com/app/?pKey=988026046162688) by [kaart_4](https://www.mapillary.com/app/user/kaart_4). These views identify the building and show the canopy ribs and planted edge. The lettering uses original strokes to identify the hotel. The commercial artwork is omitted.
- [North elevation](https://www.mapillary.com/app/?pKey=433963759520259) and [east return](https://www.mapillary.com/app/?pKey=989544602699153) by [kaart_1](https://www.mapillary.com/app/user/kaart_1). The wall facing the Decapolis has a contrasting fin. The blue tower behind the hotel has a separate footprint.

All eight direct photographs are [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The [register](goldentower.sources.json) gives creators, dates, stable links, rendition digests and observation limits. There are no photo textures.

## What is estimated

[Way 385314605 v4](https://www.openstreetmap.org/way/385314605/history/4) supplies the Via Italia outline and hotel use. The name comes from the street images. No floor count or total height is tagged. The 27 modeled tiers include approximately 20 upper ribbon courses. The 99.5 m fin, glass depth, portico, entry trim, service elevation, colors and roof equipment are illustrative. The survey remains in **Unknown floors**.

The adjusted Copernicus perimeter ranges from about 6.95 to 7.09 m EGM2008. The scene begins at 6.88 m, with a maximum foundation allowance of 0.32 m. The terrain grid is unchanged. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. [Source and terrain notices](../../SOURCES.md#golden-tower).

## Check the export

Run `node --test scripts/goldentower.test.js`. It checks curved setback depth on three parts of the wall at four different heights, the solid return and the open entrance at every loading distance. The same three camera stops appear on the contributor map and in the Godot sample.
