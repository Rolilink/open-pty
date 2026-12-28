# Vía Centenario woodland

`buildWoodland(THREE, trees, elevation)` returns one opaque Three.js mesh per tile.
Supply an array of `[x, z, radius, height]` rows, all in global city metres with
X east and Z south. Add the result directly to the scene at the identity transform.
An empty array produces an empty mesh.

The caller owns placement, density, exclusions and tile assignment. This renderer
samples final ground Y once at each centre. The crown reaches ground Y plus
the supplied height. The trunk extends 0.6 m below grade to meet slopes.
Every vertex stays within the assigned horizontal disk, including the offset
tip. The widest ring reaches at most 99.5% of the radius before Float32 rounding.
The input range is 2.5–6 m radius and 7–19 m height.

## Appearance and cost

Each tree uses 15 indexed vertices and 22 triangles, with 18 for the closed
crown and four for the tapered trunk. Crown depth varies from 52% to 76% of
height. Global coordinates seed the silhouette and shade. Broader patches of
warm and cool green cross tile boundaries. A generated 128 × 128 texture
adds mottled foliage up close and filters down through mipmaps at distance.
Shapes, colour and dimensions are illustrative. Individual trees and species
have no survey claim.

The mesh receives shadows and skips the shadow caster pass. Dispose only
`mesh.geometry` on tile eviction. All tiles share one Lambert material and
texture per Three.js namespace. At viewer teardown dispose that map and
material once. Index buffers switch to 32-bit for more than 65,535 vertices.
15,000 trees in a single tile use 330,000 triangles and about 9.36 MiB of
attribute and index data.

## Credits and verification

The corridor's forest and wood boundaries come from
[© OpenStreetMap contributors, ODbL](https://www.openstreetmap.org/copyright)
via the [Geofabrik Panamá extract](https://download.geofabrik.de/central-america/panama.html).
The project supplies placements derived from `landuse=forest` and
`natural=wood`. Geometry and texture are original procedural work with
no external image assets.

Run `node --test models/casco/woodland.test.js` for footprint, height,
sampling, winding, buffer size, shading consistency and tile ordering checks.
An in-memory Chrome inspection used 15,000 synthetic placements at roadside,
oblique and aerial viewpoints. The renderer recorded one woodland draw plus
two reference planes. This checks the canopy independently of corridor placement.
