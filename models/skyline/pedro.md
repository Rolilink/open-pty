# Esclusas de Pedro Miguel

This is a static illustration of the twin locks. The two chambers show different intermediate fills so the change in water level is visible from above. These are illustrative model elevations, unsuitable for navigation, operating the locks or inferring a measured tide or present lake level.

## Placement and ties

The origin is 9.01681693656, −79.61250957105 at model elevation 15 m. The estimated roof peak is 42 m, giving heightM 27. Blender uses metres east, north and up. The GLB uses east, up and south. The working frame has u increasing southeast toward Miraflores and v increasing northeast, both in metres.

    X = -10173 + 0.7460553253 u + 0.6658839626 v
    Z =  -5178 + 0.6658839626 u - 0.7460553253 v
    Y = model elevation − 15

The model occupies −195 ≤ u ≤ 220 and −50 ≤ v ≤ 50. No building or road replacements. Keep w854960196. Host scope includes excavation, approaches, rail continuation and surrounding banks. The host should clip generic tracks inside this rectangle.

| Tie | SW wet v | NE wet v | Water | Deck | Coping and running rails |
|---|---|---|---:|---:|---:|
| NW u −195 | −43.68 to −8.24 | 8.43 to 42.45 | 26 | 28.50 | 28.65 |
| SE u 220 | −41.58 to −10.00 | 8.43 to 42.64 | 16.82 | 19.32 | 19.47 |

All three decks hold the NW level to u 145, descend linearly to u 200, then hold the SE level. The rail centres at these two **outer ends** are given below. The turnout w1201833019 diverges at (8.871, 48.220) and cuts at (23.299, 50). Each strip is clipped independently at v 50.

| Rail | v at −195 | v at 220 |
|---|---:|---:|
| w1115779041 | −47.150 | −48.166 |
| w1115779043 | −4.734 | −5.015 |
| w1115779044 | 3.213 | 3.733 |
| w1201833020 | 45.316 | 44.330 |
| w1115779042 | 48.269 | 48.164 |

## Evidence and interpretation

Plan © OpenStreetMap contributors, [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), [attribution](https://www.openstreetmap.org/copyright). The [Geofabrik extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf) is dated 26 December 2026. The generator contains rounded local plan coordinates. [pedro.sources.json](pedro.sources.json) pins the extract hash, individual entity versions and dates, context checks, photo revision, original hashes, credits and licence obligations.

- [NE w472165622](https://www.openstreetmap.org/way/472165622/history/3) and [water r11382235](https://www.openstreetmap.org/relation/11382235/history/4) use gates w69545333, w854668031, w854668037, w69545361 and w854668035 in NW to SE order. Estimated surfaces in metres are 26, 25, 23.2, 21, 18.8 and 16.82. [w854668031](https://www.openstreetmap.org/way/854668031/history/1) identifies the inner NW gate for picking.
- [SW w472165625](https://www.openstreetmap.org/way/472165625/history/4) and [water r11711879](https://www.openstreetmap.org/relation/11711879/history/2) use w854668030, w69545377, w854668038, w69545391 and w854668036. Estimated surfaces are 26, 24, 19.8, 18.5, 17.4 and 16.82.

Gate heels and mitres follow the mapped vertices, including both reversed final pairs. Chamber edges follow the water boundaries and extend to the agreed cuts. Rail strips follow projected ways with nominal 1524 mm gauge. Deck grades, gate thicknesses and heights, rack and track profiles, hardware, light spacing and the central house placement and proportions are estimates. Thin faces stand in for track sections and handrails. The model omits machinery interiors, overhead electrification, vessels and moving equipment.

[Canal de Panama - Esclusas de Pedro Miguel - CJRD.JPG](https://commons.wikimedia.org/w/index.php?title=File:Canal_de_Panama_-_Esclusas_de_Pedro_Miguel_-_CJRD.JPG&oldid=1224451224), © Carlos J. Ramirez, 18 May 2013, Wikimedia Commons, [CC BY-SA 3.0 Unported](https://creativecommons.org/licenses/by-sa/3.0/). The photograph informed the dark gates, ochre accents, clustered lights and pale arched control house with a glazed gallery and red hip roof. Viewed at reduced size in memory. No pixels, textures or traced geometry were retained. Adaptations of the photograph require credit, change notices and share-alike licensing as detailed in the manifest.

## Reproduction and checks

Run from the repository root with Blender Foundation bpy 5.3.1.

    .venv-blender/bin/python -B models/skyline/pedro.py
    .venv-blender/bin/python -B scripts/check_blender.py pedro
    node scripts/check_sources.mjs

The reopened native file has 59 named parts in seven collections and 24 materials. Unprefixed meshes retain both channels, all gates, walls and roof at 831 triangles. Adding Mid gives 2,531 and Near gives 6,857. All retain the 27 m peak. The self-contained GLB has four vertex-coloured finishes, Concrete, Metal, Glass and Paint. Reimport checks oriented triangles, colours and finishes. Local Three.js checks cover finite vertices, triangle areas, bounds and 56 downward probes of stages, decks, coping and tracks. Visual review used in-memory overhead, gate and house views.
