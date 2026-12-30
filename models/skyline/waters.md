# PH Waters on the Bay

[Generator](waters.py) · [Plan](waters.plan.json) · [Evidence](waters.sources.json) · [Block audit](balboaeste-audit.json)

Both the 232 m height tag and 69 floor count are retained. The light outer frame and narrow blue bays are visible in the skyline. The staggered lower crossbars and lateral returns use estimated dimensions.

The [mapped outline](https://www.openstreetmap.org/way/844316664/history/4) covers 1,492.03 m².
The mapped level counts are 69. Each section includes its lower
storeys. The heights of adjoining sections are independent.

The scene rises 232.00 m from its embedded base at
4.98 m EGM2008. Height basis is **OSM height tag**. Ground elevation is estimated.
The model uses estimated floor pitches, finishes and access details.
The footprint has no tagged entrance node in the pinned extract.

## Check the evidence along the avenue

Nine Mapillary photographs by edward (27 August 2025, Wikimedia Commons,
CC BY-SA 4.0) show the westbound sequence. Start at the gold BICSA façade
and follow the fascia past the Hilton entrance in Commons pages 189387035,
189387036 and 189387044. The silver and blue striped screen lies between
the hotel and the gray surround of [YOO](../casco/yoo.md). The view from
the bay by Dronepicr (CC BY 3.0) and a later photograph by RB Photo
(CC BY 2.0) show the narrow white frame beside the hotel. The
[register](waters.sources.json) includes the revisions and terms.
The sequence supports the relative order. It cannot assign exact party
walls or resolve the doors through the trees.

The screen has projecting pale courses, recessed blue slots, narrow fins
and a shaded transition to the lobby. The modeled upper bays have three
light uprights and separate balconies 1.60 m deep. Use
`node scripts/facade_review.mjs waters --bearing 47` to compare colored
and neutral geometry. See the [comparison table](../../AVENIDAS.md#façade-relief--checkpoint-50).

## Read the ground separately

The district renderer keeps a low estimated hotel frontage at w1221217345
near n8243944690. It also models four short recessed screens between the
mapped buildings. A resident reports no public cut-through. No legal
boundary, route or public access rule is inferred from these estimates.

The pinned OSM extract identifies one-way paving stone drives 793806352
and 1211499197 (both v3). Asphalt ways 1124504383 v5, 1327549853 v1 and
1575137198 v2 have three lanes and link 146688136 v6 has two. The code
retains the mapped axes. Paving joints, tree stations and verge widths
are illustrative. Run `node --test scripts/balboa_frontage.test.js` to
check the drives and planted edge against the street and canopy sections.

## Visit these views

| Web view | Bearing from target | Pitch | Godot stop |
| --- | ---: | ---: | ---: |
| `/#C1-waters` | 18.00° | 28.00° | 203 |
| `/#street-waters` | 39.18° | -17.00° | 204 |
| `/#street-waters-detail` | 18.18° | -6.50° | 205 |

For a follow-up, identify a specific façade or doorway from a verified
open photograph showing both the building and a fixed street corner.
Reference [C1](https://github.com/Rolilink/open-pty/issues/18) and cite
the creator, licence, pinned file version and camera direction.

Map geometry © OpenStreetMap contributors, ODbL 1.0. See the linked
records for exact versions and attribution. The original details are
[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
