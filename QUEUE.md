# Open PTY coverage and work queue

Each checkpoint uses the December 26, 2026 Geofabrik Panama extract.
Bounds are [west, north, east, south] in local metres. Tile counts exclude
empty sea cells. Counts refer to source polygons before landmark replacement,
and road entries count clipped way segments. See the per-tile
[coverage ledger](public/city/manifest.json). A processed tile has automated
geometry checks. Only the camera samples below have visual evidence.
Neither status implies surveyed geometry or verified heights.

| Batch | Bounds | Tiles | Height tag | Levels estimate | Type estimate | Roads |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 01 core | −6000, −6000, 8000, 6000 | 30 | 267 | 22084 | 5562 | 12280 |
| 02 bay | −12000, −8000, 14000, 10000 | 75 | 498 | 30766 | 8398 | 19351 |

## 01 · Core checkpoint

Desktop and mobile views 0–4 cover Bayfront, Casco Viejo, Avenida Balboa,
downtown and Punta Pacífica. Four towers and five civic and religious
models replace matching map polygons. Geographic review identified a
mirrored compass. The fix is covered by a +52° bearing assertion. Landmark
cards now distinguish published heights from rounded model estimates.

## 02 · Bay checkpoint

Final views 5–7 cover Costa del Este, San Felipe and Teatro Nacional.
Amador and Panamá Viejo were visually checked during review. They remain
navigable, with bookmarks deferred until their landmarks are modeled.
The extension adds Ocean Two, Pearl Tower, La Merced and San José. Automated
checks cover all 75 tiles. The western edge is uninspected. Opus 5.6 passed
the combined geographic recheck. The dated extract URL returned HTTP 200.
Fable 5.2 passed all four framing fixes on recheck. The Avenida Balboa
and Punta Pacífica cameras now show BICSA and JW Marriott from base to crown.
The portrait San Felipe view targets La Merced. Teatro and Palacio Nacional
share a close view. Production Chrome checks covered eight views at 1440 ×
900 and emulated 390 × 844, landmark selection, compass, pan and zoom.
No physical phone or street-level survey has been tested.

## Queue

1. Expand to the metro frame and inspect northern and eastern districts
   through Tocumen. Verify coverage edges and scale drift.
2. Check mapped wetland and tidal areas, construction and roof tags, bridge
   approaches, and split towers from podiums, especially w482165280.
3. Investigate compatible open terrain and improve vegetation and public
   spaces. Keep unknown heights explicit and preserve flat-ground export.

For each batch record bounds, height counts, desktop and mobile camera
checks, both independent reviews, corrections and remaining gaps.
