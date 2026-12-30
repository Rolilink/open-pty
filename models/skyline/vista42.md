# P.H. Bella Vista

[Generator](vista42.py) · [Plan](vista42.plan.json) · [Evidence](vista42.sources.json) · [Block audit](balboatowers-audit.json)

This nine-level building near Calle 42 shares a name with a different building in Perejil. The orange floor edges and shaded windows are a tentative match to open street views. The door location and upper storeys remain estimates.

The [mapped outline](https://www.openstreetmap.org/way/146645039/history/5) covers 553.20 m².
The mapped level counts are 9. Each section includes its lower
storeys. The heights of adjoining sections are independent.

The scene rises 32.76 m from its embedded base at
6.62 m EGM2008. Neither number is a surveyed height.
The model uses estimated floor pitches, finishes and access details.
The footprint has no tagged entrance node in the pinned extract.

## Inspect the relief

The gallery has a separate edge, railing, return and inner window plane.
Check the short elevation from the pavement. Upper spacing and the back wall
remain estimates.

Run `node scripts/facade_review.mjs vista42 --bearing 59`.
The [profile generator](balboa_relief.py) builds the projecting geometry.
The [comparison table](../../AVENIDAS.md#façade-relief--checkpoint-50)
records the near and middle distance measurements.

## Visit these views

| Web view | Bearing from target | Pitch | Godot stop |
| --- | ---: | ---: | ---: |
| `/#C1-vista42` | 81.00° | 41.00° | 173 |
| `/#street-vista42` | 87.80° | -12.80° | 174 |
| `/#street-vista42-detail` | 66.80° | -6.50° | 175 |

For a follow-up, identify a specific façade or doorway from a verified
open photograph showing both the building and a fixed street corner.
Reference [C1](https://github.com/Rolilink/open-pty/issues/18) and cite
the creator, licence, pinned file version and camera direction.

Map geometry © OpenStreetMap contributors, ODbL 1.0. See the linked
records for exact versions and attribution. The original details are
[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
