# Puente de las Américas

This scene adds the steel, piers, parapets and fittings of the bridge at the
Pacific entrance of the canal. The viewer still draws the mapped carriageways
and walkways from `public/decks.json`. The model brings no second road surface.
Its structural slab stays 0.36 m below the drawn asphalt, so that the GLB also
reads as a complete bridge outside the viewer.

## What supports each dimension

| Part | Basis |
| --- | --- |
| Alignment | Straight midline between the mapped walkways [w1294803418](https://www.openstreetmap.org/way/1294803418/history/1) and [w1294803421](https://www.openstreetmap.org/way/1294803421/history/1). Chainage runs from the west end of [w863696429](https://www.openstreetmap.org/way/863696429/history/7) to the east end of [w147612377](https://www.openstreetmap.org/way/147612377/history/23). |
| Published facts | 344 m main span, 259 m tied arch, 14 spans and a 117 m highest point, from [this Wikipedia revision](https://en.wikipedia.org/w/index.php?title=Bridge_of_the_Americas&oldid=1386170769). |
| Main trusses | Panel counts from the photographs and node heights from the camera fit below. The lower chord runs from 35.5 m at the channel piers to 100.9 m at midspan. The upper chord runs from 78.1 m to 117 m. The east half repeats the west diagonals in mirror image. |
| Truss spacing | The fit gave 8.1 m from the axis. The model uses 8.3 m to clear the estimated walkway width. |
| Approach trusses | Sixteen panels per span, counted. Three spans on the west and two on the east, set inside the piers at 4.45 m from the axis. |
| Fittings | Perforated plates, portal haunches, paired hangers, pier light galleries, tube railing, straight and curved fence, double yellow centre line and lamps were seen in the photographs. Their sizes and spacing are estimates. |

### Camera fit

Hand-picked joints in three Commons photographs were matched to equal panels
between the channel piers. All positions below are chainage, offset from the
axis and height in metres.

| Photograph | Joints | Residual in pixels, median / RMS / largest | Solved camera |
| --- | --- | --- | --- |
| [From the water, west side](https://commons.wikimedia.org/w/index.php?title=File:From_Ship_-_Part_Of_Bridge_-_panoramio.jpg&oldid=1262029956), 2,048 px wide | 56 | 2.8 / 5.2 / 18.8 | 667, 185 north, 9 |
| [From the water, east side](https://commons.wikimedia.org/w/index.php?title=File:Transit_Panama_Canal_-_Pacific_to_Atlantic_-_Panama_-_panoramio_(18).jpg&oldid=952261999), 4,288 px wide | 28 | 1.3 / 3.5 / 13.5 | 885, 533 south, 14 |
| [Ancón Hill](https://commons.wikimedia.org/w/index.php?title=File:Bridge_of_the_Americas,_view_from_Ancon_Hill.jpg&oldid=952462816), 3,072 px wide | 20 | 1.2 / 4.1 / 12.7 | 2,941, 888 north, 193 |

The fit also takes the published 117 m crown, the released road grade within
0.6 m, weak smoothness along each chord, the sea horizon in the first
photograph, the waterline of the east channel pier and a horizon band between
the far shore and the hills in the second. The Ancón camera started at the
summit with a loose 25 m tie. Relaxing that tie to 500 m moved it by 2.4 m.

Formal uncertainty is about 0.5 m at the picked joints and up to 3.4 m along
the upper chord between the crown and the eighth panel, where no joint was
picked. The model stays within 1.5 m of the fit at the picked joints of the
main span and the east anchor arm. On the west anchor arm the scene follows the
released road grade, which leaves its upper chord up to 2.8 m below the fit.
The fit is a consistency check on photographs. It is not a survey, and no
drawing was available.

## Estimates and gaps

- Trees hide the six short spans at the east end in the photographs that frame
  them. The scene divides the remaining length equally and uses plain girders
  on estimated bearings, with an estimated bent beside the last truss.
- Pier foundations, abutments, floor framing, portal sizes, member sizes and
  bearing details are estimates. Perforations are drawn as dark ovals.
- The road grade is the released display estimate. In the model the lowest
  steel is about 62 m above datum across the central 200 m and 50.8 m across
  the central 300 m. Neither figure establishes the navigation clearance.
- The mapped carriageway drifts up to 0.8 m from the straight axis near the
  channel. The kerbs follow the steel, so the visible shoulders differ from
  side to side and one edge line runs under its kerb.
- Steel members take one of three close paint tones by position, and faces that
  look down are darker. This separates the members on screen. It does not
  record the state of the real paint.
- The fence has posts and rails. Its chain-link mesh is omitted because an
  opaque mesh would flicker at viewing distance.
- Nothing here is suitable for engineering, load rating or navigation.

## Files and placement

[Blender scene](americas.blend) · [Generator](americas.py) · [GLB](americas.glb) · [Source register](americas.sources.json)

Place the GLB at (−4958.622, −2, 2968.618) m, with +X east, +Y up and
+Z south. The scene starts at −2 m so that the piers continue below the drawn
water. Use `/#Z2-arch`, `/#Z2-deck`, `/#street-americas-portal` and
`/#street-americas-arch`.

```sh
.venv-blender/bin/python -B models/skyline/americas.py
.venv-blender/bin/python -B scripts/native_lod.py --only americas
.venv-blender/bin/python -B scripts/check_blender.py americas
node --test scripts/americas.test.js
```

The three levels have 8,912, 35,292 and 103,392 triangles. The test checks the
published crown, clear lanes along the whole deck, pier bases and the open
channel below the main span. It also checks the walking strip that the
photographs show between the kerb and the parapet. The mapped
walkway lines run 6.4 to 7.2 m from the axis, along that strip or at the foot
of the parapet.

## Terms

Gilberto Ramos ([cpu-16](https://github.com/cpu-16)) offers the original
geometry in the Blender, GLB and mid-level files and these notes under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), and the generator,
the test and the viewer changes for this bridge under
[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).

Alignment © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Photographs were
viewed privately under the terms in the source register. None are included.
