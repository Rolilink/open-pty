# Don Bosco · Línea 2

The editable source is [donbosco.blend](donbosco.blend). Its 38 mesh objects
are organised into five collections for the substructure, side platforms,
barrel canopy, covered crossing and street entrances. Twelve named materials
separate finishes. Native coordinates are metres with X east, Y north and Z
up. The scene origin is at grade under the centre of the station roof.

[donbosco.glb](donbosco.glb) is the Y-up viewer export. X points east and Z
south. The single indexed mesh has 6,108 triangles and one vertex-colour
material. It contains no textures, track slabs, roads or ground. Place it at
**9.0631074, −79.4203761**, projected **(10955.34, −10297.77)** in the city.
The viewer supplies the pad elevation. The model height of **22.65 m** is
an estimate above this pad.

## Reproduce and verify

Tested from the repository root on the Mac mini with Python 3.13 and Blender
Foundation bpy 5.3.1 in background mode. These commands regenerate both
assets from [donbosco.py](donbosco.py) and test the exported model.

```sh
.venv-blender/bin/python -B models/casco/donbosco.py
node --test models/casco/donbosco.test.js
```

Regeneration overwrites the two assets. Preserve any manual edits separately.
The generator constructs solid parts directly with Blender meshes and BMesh.
It disables backups and file previews, saves, reopens the native scene and
checks closed edges, part counts and metric bounds. It builds the colour
batch from the reopened objects in memory. After importing the GLB into an
empty Blender scene it compares every triangle in world coordinates rounded
to 0.1 mm, surface area, bounds and the colour palette. The generator checks
for home-directory metadata and an unwanted backup.

The Node tests load the GLB with Three.js, verify its Y-up bounds and PBF
control points, and test both train envelopes, the adjacent automatic pier,
the covered crossing and all treads on both exterior flights. The integrated
viewer was inspected in memory at `#E2-close` and `#E2-line`. At 390 × 844,
the close view crops the outer end of the south stair. For a desktop view
towards both flights use city target (10914, −10265), distance 113 m, bearing
−95° and pitch 18°.

## Survey and integration

Plan geometry derives from © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), local
[Geofabrik Panamá extract](https://download.geofabrik.de/central-america/panama.html)
dated 26 December 2026. Projection uses 109,967 m per longitude degree and
110,601 m per latitude degree. The origin averages the four outer roof
corners. The long axis points 23.9823° north of east. Intermediate way
vertices are retained as alignment checks.

| Feature | OSM references | Integration |
| --- | --- | --- |
| Station roof, approximately 99.5 × 29.4 m | [684874791](https://www.openstreetmap.org/way/684874791) | Replace the generic station. |
| West bridge and two entrances | [1324864534](https://www.openstreetmap.org/way/1324864534), [1324864535](https://www.openstreetmap.org/way/1324864535), [1324864536](https://www.openstreetmap.org/way/1324864536) | Replace the three generic buildings. |
| Covered bridge axis and end connections | [1264154357](https://www.openstreetmap.org/way/1264154357), [1324864531](https://www.openstreetmap.org/way/1324864531), [1324864532](https://www.openstreetmap.org/way/1324864532) | Suppress the elevated path ribbons. |
| Covered stairs | [1264154355](https://www.openstreetmap.org/way/1264154355), [1324864533](https://www.openstreetmap.org/way/1324864533) | Suppress these elevated ways if present. Keep ground paths. |
| Entrance feet | [12259567554](https://www.openstreetmap.org/node/12259567554), [12259567560](https://www.openstreetmap.org/node/12259567560) | Both meet the pad. |
| Side platforms | [684887093](https://www.openstreetmap.org/way/684887093), [684887094](https://www.openstreetmap.org/way/684887094) | Fit each platform edge to its track. |
| Line 2 tracks | [618627370](https://www.openstreetmap.org/way/618627370), [684868237](https://www.openstreetmap.org/way/684868237) | Retain the two existing guideways. |
| Avenida Domingo Díaz | [81950224](https://www.openstreetmap.org/way/81950224), [387201930](https://www.openstreetmap.org/way/387201930) | Retain both carriageways beneath the crossing. |

The viewer levels a 135 m radius around the origin with a transition out
to 235 m. It suppresses automatic piers within 58 m. The nearest west
approach pier is 58.48 m from the origin. The bridge edge is recessed
locally by about 0.6 m to clear its cap. The mapped entrance footprints
are simplified to the stair widths and landings. The north and south
stairs meet opposite ends of the approximately 59 m covered bridge.

Each guideway uses the supplied 3.35 m width, 1.6 m depth and nominal 12 m
rail level. Both axes pass off-centre through the roof. No model triangles
enter their 3.35 m wide corridors above the bearing surface at 10.4 m
through 17.5 m. The station supplies five pairs of piers and crossheads.
The crossing underside is at 6.04 m, its deck at 6.65 m and cover at
9.87 m. The platforms are at 13 m. These are illustrative model coordinates.
The heights, stair counts, internal flights, supports, roof curvature,
frame spacing, skylights and colours are estimates.

## Reference credits

[Don Bosco (estación)](https://es.wikipedia.org/wiki/Don_Bosco_%28estaci%C3%B3n%29),
Wikipedia contributors, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/),
confirms two platforms and tracks on the elevated line. The following
Wikimedia Commons references show other stations on Línea 2. They informed
the architectural treatment only. The exact appearance at Don Bosco
remains unverified. No photographs, textures, logos or lettering are embedded.

- José Chuito, [Cerro Viento exterior](https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_Cerro_Viento_L2_-_2024.jpg)
  and [24 de Diciembre platforms](https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_24_de_Diciembre_L2_-_2026_%28Andenes%29.jpg),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Curved canopy,
  transverse trusses, longitudinal roof lights and open side screens.
- Beardo, [Corredor Sur platform](https://commons.wikimedia.org/wiki/File:Train_at_Corredor_Sur_station%2C_27_January_2019.jpg),
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Roof
  glazing colours, metal framing and yellow edge tiles.
