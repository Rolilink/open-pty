# Paseo Treinta

Paseo Treinta is the project name for two estimated pavements that meet
on the inland corner of Avenida Balboa and Calle 31 Este. Use
`/#C1-paseotreinta` and `/#street-paseotreinta` to inspect them.
The [plan](paseotreinta.plan.json) uses the first segments of
[Avenida Balboa](https://www.openstreetmap.org/way/265170931/history/28)
and [Calle 31 Este](https://www.openstreetmap.org/way/380227012/history/15)
from [their shared junction n1902485290 v3](https://www.openstreetmap.org/node/1902485290/history/3).

The Balboa leg ends at station 67 m, before [Calle 30 Este](https://www.openstreetmap.org/way/28878254/history/16).
The return on Calle 31 ends at station 81 m, about 3.8 m beyond Daniela.
Stations are distances measured along each road axis from the junction.
They include the corner. The shared diagonal seam connects the two
paving surfaces. The lamps, drain grates and bollards are confined to
the wider Balboa side.

## The narrow point at Daniela

The [road renderer](../../src/west.js) gives Calle 31 a 7 m carriageway
and adds a neutral border 0.80 m wide on each side. Where the frontage
gets close, the new paving covers up to 0.70 m of that strip. Tapers
keep the join clear of the corner and far bend. The visible slab leaves
about **1.17 m** inside the curb at the tightest section. The minimum
width inside the curb on Balboa is about 2.18 m before street furniture.

The [generator](paseotreinta.py) intersects pavement triangles with
road surfaces before and after GLB export. With the tile’s rounded
coordinates, the closest horizontal separation from asphalt is about
98 mm. The pavement top remains at least 33 mm above the underlying
border in the full mesh. These are model checks. The widths, kerbs,
grades, furniture, connections and lighting are estimates. Public
access and accessibility have not been verified.

The [terrain record](paseotreinta.plan.json) includes the two original
tile checksums, the [licence](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf)
and the processing of the Copernicus GLO-30 surface into estimated ground.
See the [local elevations](../../TERRAIN.md#checkpoint-32).

Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30.

[Editable scene](paseotreinta.blend) · [Generator](paseotreinta.py) · [GLB](paseotreinta.glb)
· [Source register](paseotreinta.sources.json) · [Placement and rebuild](treinta.md)

Plan © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), Geofabrik Panama,
26 December 2026.
