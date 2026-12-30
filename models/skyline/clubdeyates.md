# Club de Yates y Pesca

Start at [the basin](https://rolilink.github.io/open-pty/map/#C1-clubdeyates),
drop to [water level](https://rolilink.github.io/open-pty/map/#street-cinta-yates)
or look down [the western pontoon](https://rolilink.github.io/open-pty/map/#street-cinta-yates-detail).
The [Miramar landing](https://rolilink.github.io/open-pty/map/#C1-yates-miramar)
sits at the other end of the breakwater.

[Blender](clubdeyates.blend) · [glTF](clubdeyates.glb) · [Generator](clubdeyates.py)
· [Reference photos and sources](clubdeyates.sources.json)
· [Contributions](https://rolilink.github.io/open-pty/contributors/#scene/clubdeyates)

## What is mapped

OSM way w466745407 defines the marina. Sixteen pier areas supply the deck
outlines. Adjacent pontoons share edges. The slipway has a surveyed point,
n1600443710. The detached stone arm follows w890013917. The plan retains
the linear breakwater trace separately. The three gangways, approach lengths,
piles and mooring fittings are estimates. The landward club buildings remain
part of the city context.

The 41 boats illustrate four cabin and deck arrangements. The generator fits
each berth to a pier finger. It tests each oriented hull envelope against the
land mask, rock apron, piers and other vessels. The Commons views show white
cruisers with sloping glass, raised cockpits, radar arches and slim bow rails.
Counts, dimensions, occupancy and paint are illustrative. The water plane is
fixed at −1.4 m in viewer coordinates. Tides, currents and depths are outside
the scope of this scene. Do not use the model for navigation.

## Rebuild both harbors

Use the repository's pinned environment and the 26 December 2026 Panama PBF.
Set `GEO` to the Python interpreter with pyosmium and Shapely, and `BPY`
to the Blender 5.3.1 Python environment. The first two commands create
temporary data under `.cache`. Compare the candidate plan before using
`--write` on the second command.

```sh
"$GEO" -B scripts/cinta_inventory.py --pbf "$PBF"
"$GEO" -B scripts/cinta_harbor.py
cmp .cache/cinta-water-plan.json models/skyline/cinta_water.plan.json
"$BPY" -B models/skyline/clubdeyates.py
"$BPY" -B models/skyline/puertofiscal.py
"$BPY" -B scripts/native_lod.py --only clubdeyates puertofiscal
"$BPY" -B scripts/check_blender.py clubdeyates puertofiscal
node --test scripts/cinta_harbor.test.js scripts/east.test.js
```

[The plan](cinta_water.plan.json) stores coordinates in metres east and south.
Blender uses local east, north and up. The origin is (−772, −155) in plan
coordinates at −1.89 m. The scene has 130 editable parts in seven collections
and 11,493 / 25,006 / 74,831 triangles at far, middle and near distances.
See [the source terms](../../SOURCES.md#cinta-costera-harbors) for map,
elevation and photo credits. Update the [contribution record](../../credits)
whenever the model or its references change.
