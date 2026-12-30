# P.H. Roca Mar

[Generator](rocamar.py) · [Plan](rocamar.plan.json) · [Evidence](rocamar.sources.json) · [Block audit](balboatowers-audit.json)

The tower follows the irregular upper outline over a four-level base. Look for the angled corner, stacked sunshades and balcony returns. The estimated entrance faces the open side of the lot, away from the adjacent low building.

The [mapped outline](https://www.openstreetmap.org/way/146645077/history/4) covers 919.84 m².
The mapped level counts are 25, 4. Each section includes its lower
storeys. The heights of adjoining sections are independent.

The scene rises 82.76 m from its embedded base at
6.64 m EGM2008. Neither number is a surveyed height.
The model uses estimated floor pitches, finishes and access details.
The footprint has no tagged entrance node in the pinned extract.

## Inspect the relief

Stacked loggias switch sides in groups of three floors. Check the slab ends,
railings and inset glazing above the lower section. The pattern and rear
balconies remain estimates.

Run `node scripts/facade_review.mjs rocamar --bearing 59`.
The [profile generator](balboa_relief.py) builds the projecting geometry.
The [comparison table](../../AVENIDAS.md#façade-relief--checkpoint-50)
records the near and middle distance measurements.

## Visit these views

| Web view | Bearing from target | Pitch | Godot stop |
| --- | ---: | ---: | ---: |
| `/#C1-rocamar` | 26.00° | 36.00° | 161 |
| `/#street-rocamar` | 11.06° | -17.00° | 162 |
| `/#street-rocamar-detail` | -9.94° | -6.50° | 163 |

For a follow-up, identify a specific façade or doorway from a verified
open photograph showing both the building and a fixed street corner.
Reference [C1](https://github.com/Rolilink/open-pty/issues/18) and cite
the creator, licence, pinned file version and camera direction.

Map geometry © OpenStreetMap contributors, ODbL 1.0. See the linked
records for exact versions and attribution. The original details are
[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
