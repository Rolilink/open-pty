# Princesa y Condesa del Mar

[Blender generator](princesa.py) · [Plan](princesa.plan.json) ·
[Photo and map credits](princesa.sources.json) · [Block audit](balboaeste-audit.json)

One [mapped building](https://www.openstreetmap.org/way/146804082/history/4)
covers 1,850.74 m² and has 33 tagged levels. It has two unequal residential
wings and a shared base. Count this as one site in the district inventory.

## What the photographs show

Seven [Mapillary frames by edward](https://commons.wikimedia.org/w/index.php?oldid=1316636115)
on 27 August 2025 show the approach west along Avenida Balboa. Follow the
frontage from YOO to the name above the dark entrance. The beam carrying
the name is straight. The pale bands above it curve across the frontage.
The white ends of the balconies return around the dark glass. The frame
sequence is a single pass. The mapped camera heading alone does not
establish the direction of view.

The [2016 view by Dronepicr](https://commons.wikimedia.org/w/index.php?oldid=1322651543)
and the [2025 view by RB Photo](https://commons.wikimedia.org/w/index.php?oldid=1315817583)
place these wings just west of YOO. Look for the dark central slot and
the white inner uprights above the lower glazing. The red roof peaks and
tall arched windows farther west are a different pair of buildings.

## Geometry and limits

The estimated height is **109.30 m** above an embedded 4.98 m EGM2008
base. The floor pitch, entrance position, degree of curvature, window
divisions, roof steps, side walls and rear are estimates. There is no
tagged entrance node. No photograph is used as a texture.

The Blender scene and its three render distances keep both incisions in
the mapped outline. In the district, the [site layer](../../src/balboa_frontage.js)
continues the podium bands across the street-side notch. Its depth is
an estimate. It does not alter OSM, the tower footprint or routing.
Check the underside from street level in the assembled Three.js or Godot
scene. Use the isolated mesh to inspect the rounded balcony returns.

Run `node scripts/facade_review.mjs princesa --bearing 59` to compare
the same oblique view with and without color.

## Visit these views

| Web view | Bearing from target | Pitch | Godot stop |
| --- | ---: | ---: | ---: |
| `/#C1-princesa` | -12.00° | 28.00° | 185 |
| `/#street-princesa` | 38.63° | -17.00° | 186 |
| `/#street-princesa-detail` | 17.63° | -6.50° | 187 |

[C1 tracking issue](https://github.com/Rolilink/open-pty/issues/18).
Map geometry © OpenStreetMap contributors, ODbL 1.0. Street photographs
by edward via Mapillary and Wikimedia Commons under CC BY-SA 4.0. Skyline
photographs by Dronepicr under CC BY 3.0 and RB Photo under CC BY 2.0.
The [source register](princesa.sources.json) gives the exact revisions,
file digests and terms. The original design details are
[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
