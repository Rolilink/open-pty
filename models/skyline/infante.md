# Hospital del Niño · Avenida Balboa construction site

[Blender scene](infante.blend) · [Model script](infante.py) · [OSM plan and terrain](infante.plan.json) · [Source files and licenses](infante.sources.json)

## Recognizing the site

Follow the westbound carriageway past the curved parking deck. The new
hospital has a much lighter skin, long upright slots and an open work level.
A lattice hoist and a large pale project board stand beside the temporary
fence. The board is modeled without lettering or logos. The neighboring
parking deck and the [older hospital on Calle 34](nino.md) are separate
buildings.

The site is still marked as construction in the pinned OpenStreetMap
extract. Way [1307997344 v2](https://www.openstreetmap.org/way/1307997344/history/2)
covers 7,417 m². Its [ward block](https://www.openstreetmap.org/way/1574243705/history/1)
has 16 mapped levels and the [return](https://www.openstreetmap.org/way/1574243706/history/1)
has six. Both figures include the lower storeys. Each section has its own
roof. The main volume is 53.10 m tall from the embedded toe. That height
is an estimate, including the base and mechanical screen.

## What the images establish

Seven Mapillary frames by edward, 27 August 2025, CC BY-SA 4.0 via
Wikimedia Commons, show one continuous approach. The [first clear
corner](https://commons.wikimedia.org/w/index.php?oldid=1316634173)
shows the unfinished soffit and narrow bays. [Closer to the
hoist](https://commons.wikimedia.org/w/index.php?oldid=1316636559)
the pale board partly masks the ground level. [Looking along the
fence](https://commons.wikimedia.org/w/index.php?oldid=1316636294)
reveals open framing, a barrier and low rails. See the register for
the file hashes, authors and modifications.

The photographs predate the November 2026 OSM section revisions and
cannot confirm the current stage of construction. Most upper floors
are outside the frame. Window groupings, work equipment, hoist position,
roof plant and concealed sides are approximate. The model depicts
construction and makes no claim about the eventual entrance or finishes.

## Reproduce the checks

The site uses the existing adjusted Copernicus terrain. The perimeter
ranges from 5.01 to 7.53 m EGM2008, with an embedded base at 4.87 m.
No leveling pad was added. The site replaces one generated parent in
the Centro tile and retains both part identifiers.

```sh
.venv-blender/bin/python -B models/skyline/infante.py
.venv-blender/bin/python -B scripts/native_lod.py --only infante
.venv-blender/bin/python -B scripts/check_blender.py infante
node --test scripts/infante.test.js scripts/centro.test.js
```

Inspect `/#sky-centro-infante`, `/#street-centro-infante` and
`/#street-centro-infante-detail`. The checks cover the two roof
heights, parent and part containment, the recessed ground floor and
separate ownership of the existing hospital geometry.

Map data © OpenStreetMap contributors, ODbL 1.0. The plan includes
the terrain notices. Original geometry details are dedicated under CC0 1.0.
