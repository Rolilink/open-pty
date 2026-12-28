# Vía Centenario road renderer

`buildRoad(THREE, ways)` returns an unshifted Three.js Group. Add it once in the global city coordinate system. The host supplies the graded centre lines, suppresses corresponding generic roads and owns terrain cuts, lids and the separate Puente Centenario landmark. The renderer reads no files or services. An optional third argument supplies nearby road segments as `[id,width,[x,z],[x,z]]` to clear the median hardware around additional junctions.

Each whole way has an OSM `id`, full paved `width`, total `lanes`, boolean `bridge`, `tunnel` and `oneway`, and a `points` array of `[x,y,z]` metres. X runs east, Y is final pavement height and Z runs south. Supply one-way axes in travel order. The default is one-way. The optional `groundY` array gives terrain elevation for each point. Missing values use an estimated 7 m drop for bridge supports. On ordinary roads the optional `way.elevation(x,z)` samples the actual verge. Nonfinite edge samples fall back to `groundY`. With neither input the side ends at the 0.30 m pavement lip.

- Repeated IDs and the two cable-stayed bridge ways are skipped. The four adjacent ends use the existing landmark's skew cuts. Set their pavement heights to the same 104 m as the landmark.
- Shared XYZ endpoints rounded to millimetres connect pairs of ways. The renderer joins their edge angles and averages widths at the seam, tapering over up to 30 m per side. Branch intersections retain independent strips. Turn lanes, intersection polygons and traffic controls are outside this model.
- Edge stripes meet the pavement in the same profile. Lane dashes are 4.5 m long on a 13 m cycle, raised 35 mm for visibility. Two-way streets with even lane counts have a solid yellow centre stripe. Opaque meshes share a material and are grouped in 2,048 m spatial batches.
- On nonbridge, nontunnel segments the dark retaining faces continue from the pavement lip to 8 cm below grade. The renderer samples both edges independently at the section ends and at interior crossings of the host’s 5 m terrain grid and SW–NE diagonals. Each lower chord drops by the largest intervening dip to close the gap with a single quad. The faces stay vertical, do not extend across road ends and do not alter the travel surface.
- Viaduct parapets occupy 0.42 m **outside** each paved edge. The box girder reaches 1.65 m below the surface. End abutments and intermediate supports on spans over 70 m follow the supplied ground samples. The Río Perico pair leaves the middle half of the span between bents.
- Tunnel pavement and paint continue through the bore. Each exposed mouth has a 2 m inward collar, shortened for tunnels under 4.45 m. It leaves the full road width open with 5.5 m clear above pavement. The external cheeks are 0.65 m wide and the lintel reaches 6.25 m. Keep the terrain cut open to the mouth, then overlap the last 0.25 m of collar with the lid. There are no transverse barriers, interior walls beyond the collars or terrain meshes.

## Optional median details

The host selects supported stretches. Both flags default to false. The renderer ignores them on bridges, tunnels and two-way streets.

- `way.median` adds a folded metal barrier to the left of the paved edge in travel order. The nearest crest is 0.43 m beyond the pavement. Posts sit 0.62 m out, spaced up to 6 m apart. Rails stop 5 m before each way end. The renderer checks surrounding supplied road segments every 1.5 m or less, breaks the rail where the post line has at most 1.25 m of lateral clearance and drops fragments under 3 m.
- `way.lights` adds twin-arm poles on the designated eastbound carriageway. Only one carriageway should carry this flag. Poles start 22 m from the way end and repeat every 46 m. They approach the midpoint of the opposing gap up to 3.6 m beyond the edge. The fallback offset is 1.45 m if no opposing way is found. The 0.64 m footings stay in the verge and the paired heads reach 11.4 m above pavement. Lamps use geometry only.
- Clearance checks use the provided axes and paved widths. Include nearby ramps in the input or omit the flags at those junctions. Verge vegetation and terrain stay with the host.
- Each tunnel collar has two exposed transverse concrete members up to 0.38 m deep along the road. The underside between them is recessed to 5.94 m. The clearance below both beams remains 5.5 m.

## Evidence and estimates

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), via the cached [Geofabrik Panama extract](https://download.geofabrik.de/central-america/panama.html). XZ map offsets use the scales in `scripts/city.py`. All geometry is procedural.

| Feature | OSM observations |
| --- | --- |
| Main crossing | [147612784](https://www.openstreetmap.org/way/147612784) and [147612785](https://www.openstreetmap.org/way/147612785) have asphalt surfaces. Both are omitted. |
| Southwest | Three-lane approaches [147612759](https://www.openstreetmap.org/way/147612759) and [160390032](https://www.openstreetmap.org/way/160390032), with short bridges [160390011](https://www.openstreetmap.org/way/160390011) and [160390016](https://www.openstreetmap.org/way/160390016). |
| Northeast | Three-lane approaches [147613374](https://www.openstreetmap.org/way/147613374) and [147613375](https://www.openstreetmap.org/way/147613375) meet two-lane bridges [147613373](https://www.openstreetmap.org/way/147613373) and [147613372](https://www.openstreetmap.org/way/147613372). |
| Río Perico | [1262628877](https://www.openstreetmap.org/way/1262628877) and [1262628880](https://www.openstreetmap.org/way/1262628880) cross [835872424](https://www.openstreetmap.org/way/835872424) on approximately 107 m and 110 m alignments. |
| Tunnels | [1329174229](https://www.openstreetmap.org/way/1329174229) and [1329174232](https://www.openstreetmap.org/way/1329174232) are separate one-way, two-lane concrete ways on layer −1, approximately 55 m and 117 m long. |

The remaining named corridor ways have concrete or concrete plate tags. The neutral surface, lane paint, shoulder widths, parapets, reflectors, girder sections, support layout, portal shape and clearances are visual estimates. The PBF establishes horizontal alignment and way classifications. It does not supply the model's vertical grades.

### Public reference observations

The project team checked these five public Mapillary views. Attribution follows [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) as supplied by the lead. The descriptions informed the procedural silhouettes. No imagery was traced or included.

- [kaart_1, 10 January 2024](https://www.mapillary.com/app/?pKey=358332150127660) shows exposed concrete transverse members in a box tunnel.
- [kaart_1, 7 January 2024](https://www.mapillary.com/app/?pKey=986188192873441) shows a metal rail and grassy verge.
- [kaart_2, 9 January 2024](https://www.mapillary.com/app/?pKey=1077183226690852) shows a metal median barrier, twin-arm lights and dashed markings.
- [kaart_2, 6 January 2024 local time](https://www.mapillary.com/app/?pKey=921959502661478) shows buildings and poles at the urban arrival.
- [kaart_1, 10 January 2024](https://www.mapillary.com/app/?pKey=1922165014867906) shows the central stay barrier on the separate Puente.

The heights, spacing, number of exposed beams and extents of these features are modelling estimates.

## Checks

Run `node --test models/skyline/centenario.test.js`. The tests cover edge-height fallbacks, a 5.15 m retaining drop, open bridge and tunnel transitions, guarded and unguarded stretches, narrow medians, an intersecting ramp, paired lamps, beam clearances, duplicate suppression, grade, curves, paint continuity, two-way markings, a split tunnel, bridge clearance, the four skew ties and both mapped tunnel alignments.

An in-memory check used all 87 named Vía Centenario motorway and trunk ways in the cached PBF, including the two excluded Puente IDs. Test inputs used a uniform 104 m surface, 94 m ground and widths of 9.5 m or 13.4 m. All 768 retained segment midpoints hit pavement. The result had 14 batches, 27,462 triangles with both optional flags off and no degenerate faces. In-memory browser previews covered the paired Río Perico spans and a portal approach. Terrain fit and final scene counts depend on the host's graded samples.


A second check flagged the paired axes 147612760/385011842, 160390045/858579406 and 425616182/147613376 for rails, with lamps on the first way of each pair. This test selection produced 70,772 triangles in 14 batches. All 768 midpoint checks passed again, with no degenerate triangles. A browser preview along 147612760 checked the paired lights and rails, and a close approach to 1329174229 checked the recessed beams.

### Graded approach check

The 137 ways in `public/centenario.json` were checked in memory with the local relief grid and `cutTerrain`, without landmark pad adjustments. The 13,874 retaining quads reached grade at all 21 samples per lower edge. A close view at [w160390043](https://www.openstreetmap.org/way/160390043) near (−14783, 1563) showed about 5 m of drop at the [w160390030](https://www.openstreetmap.org/way/160390030) abutment. The span over [w1262721248](https://www.openstreetmap.org/way/1262721248) remained open. These results depend on the supplied elevation function.

Terrain credit from `public/relief/grid.json`. Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.
