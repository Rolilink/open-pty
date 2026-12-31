# Plaza de Francia monument · H3

The obelisk of the Panama Canal memorial, the raised floor around it and
five pedestals. The scene adds geometry to an empty part of tile `-1_1`.
It replaces no mapped feature. The origin is
[n5718119322 v5](https://www.openstreetmap.org/node/5718119322/history/5) at
8.9493863, −79.5320252, or X −1322.375168, Z 2279.895834 m.

## What comes from the map

| Feature | OSM | Use |
| --- | --- | --- |
| Monumento al Canal de Panamá | [n5718119322 v5](https://www.openstreetmap.org/node/5718119322/history/5) | Obelisk centre |
| Ferdinand-Marie de Lesseps | [n5718141521 v3](https://www.openstreetmap.org/node/5718141521/history/3) | Pedestal |
| Armand Reclus | [n5718097930 v3](https://www.openstreetmap.org/node/5718097930/history/3) | Pedestal |
| Lucien Bonaparte Wise | [n5718111327 v3](https://www.openstreetmap.org/node/5718111327/history/3) | Pedestal |
| Pedro J. Sosa | [n5718141522 v3](https://www.openstreetmap.org/node/5718141522/history/3) | Pedestal |
| Leon Boyer | [n5718097830 v3](https://www.openstreetmap.org/node/5718097830/history/3) | Pedestal |
| Baluarte de Chiriquí | [w1594967586 v1](https://www.openstreetmap.org/way/1594967586/history/1) | Inner edge limits the floor. The wall is not modeled. |
| Footway | [w696174774 v2](https://www.openstreetmap.org/way/696174774/history/2) | Still drawn by the viewer. It crosses over the brick strip and passes under the raised floor. |

The names of the people follow the OSM tags. Sosa, Lesseps and, faintly,
Boyer can also be read on the pedestals in the photos. The Commons
descriptions of the two 2013 photos name Reclus and Wyse. OSM spells the
last one Wise. The generator uses Wyse.

## What is estimated

OSM has no height for any of these features. The heights come from two
photos taken by the same person on the same day. Each camera position was
solved from the mapped points and the recorded focal length. One of the
photos also shows the sea horizon, which fixes its tilt. The heights were
then read from those cameras. A third photo served as a loose check.

The model puts the top at 17.38 m above the terrain, about 16.8 m above
the ring where the pedestals stand. Other combinations of the photos gave
16.8 to 19.3 m. The highest came from the only pair without the horizon
photo. Allow about 1.5 m either way. Pedestals are 1.5 m, and the Lesseps
one is 2.25 m. Widths, floor curves and colours are estimates too. The
main heights, widths and floor curves are in the
[plan](plazafrancia.plan.json). Colours, plate sizes and small trim are in
the [generator](plazafrancia.py).

Measured from the obelisk, the mapped pedestals are 0.2 to 1.3 m from where
the two photos place them. The model keeps the mapped positions and fits
the kerb around them. Due north the kerb lies about 1.5 m farther out than
the photo from above suggests.

## Choices to know about

- **Busts, finial and panels are plain.** The five busts are one identical
  marker. The bird on top, the medallion and the plates have no artwork,
  portrait, emblem or lettering, as in Parque Belisario Porras.
- **Raised floor.** The project ground is 0 m here and the viewer draws
  paths 0.35 m above it. The floor starts at that level. The round court is
  lower than the ring of pedestals, as in the photos. The outer kerb is 0.25 m high,
  about 8 cm more than the photos suggest, to keep the path hidden.
- **Brick strip.** The real plaza around the kerb is level red brick. The
  model has only a 1.4 m strip of it, which slopes from 0.33 m down to the
  flat ground and softens the step. The slope is ours. It is not on site.
- **Kerb ends.** The kerb circle misses both ends of the mapped wall. A
  straight run closes each gap. The photo from above shows the east side
  running on without a corner. Pedestals hide the west end in the photos.
- **Unseen sides.** Three photos look southwest and one looks south, so none
  shows the south or west faces of the base. Those two repeat the panel frame
  and stay empty.
- **Not included.** The arched wall, the steps, the lamps, the trees and
  the Finlay plaque.

## Photos

| Photo | Author | Terms |
| --- | --- | --- |
| [Plaza de Francia, from above](https://commons.wikimedia.org/w/index.php?title=File:Plaza_de_Francia_...jpg&oldid=1231343689) | Joseph vasquez alen, 2013 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) |
| [Plaza de Francia, close view](https://commons.wikimedia.org/w/index.php?title=File:.Plaza_de_Francia..jpg&oldid=1223461772) | Joseph vasquez alen, 2013 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) |
| [Plaza de Francia, Panamá](https://commons.wikimedia.org/w/index.php?title=File:Plaza_de_Francia%2C_Panam%C3%A1.jpg&oldid=1248386595) | Ivo Kruusamägi, 2015 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| [Ferdinand de Lesseps](https://commons.wikimedia.org/w/index.php?title=File:Ferdinand_de_Lesseps_-_Ciudad_de_Panam%C3%A1.jpg&oldid=1251219912) | Abraham Menahem, 2016 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |

The photos informed observations and measurements. No photograph, texture
or traced outline is in the model. File versions and digests are in the
[source register](plazafrancia.sources.json).

Positions come from the [Geofabrik Panama extract of 26 December 2026](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf).
Credit the map on public works and offer publicly used derivative databases
or qualifying changes under ODbL. Distributed adaptations of the photos
require the same or a compatible licence.

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

## Terms for this contribution

cababa offers the original work in this scene under
[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). That covers
the new code in the generator, the estimates in the plan, the shapes modeled
in `plazafrancia.blend` and `plazafrancia.glb`, this note and the test. Three
things stay outside the grant. The setup, export and check code in the
generator comes from the project's `francisco.py`. The positions and outlines taken from OpenStreetMap remain under
ODbL 1.0. The photos keep their own licences and are not included.

## Rebuild and check

```sh
.venv-blender/bin/python -B models/casco/plazafrancia.py
.venv-blender/bin/python -B scripts/check_blender.py plazafrancia
.venv-blender/bin/python -B scripts/native_lod.py --only plazafrancia
node scripts/check_sources.mjs
node --test scripts/plazafrancia.test.js scripts/east.test.js scripts/west.test.js
```

Views `#H3-plazafrancia`, `#street-plazafrancia` and
`#street-plazafrancia-detail`.
