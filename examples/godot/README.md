# Open PTY · Panama City in Godot 4

In the Open PTY checkout, install the Node dependencies and Chrome, then run
`npm run godot` from the repository root. Open the printed project path
with Godot 4.7 and press F5. A prepared copy already has a `scenes/`
directory and needs no build, API key or online services.

The eastern stops include Paseo del Mar, Town Center, the shopping streets
and San Gerardo. Each terrain block, overview tile and near model has
its own gzip file. Godot opens these when needed and checks both the
packed and decoded bytes. Terrain records live in `scenes/context.json`.
For buildings, read `near` and `far` in `scenes/catalog.json`. The field
`glbSha256` matches the original GLB. The web catalogue is unchanged.

To inspect an individual model elsewhere, decompress a copy of its
`.glb.gz` with gzip. Keep the published filenames in the sample itself.

Use the left and right arrow keys to visit the cameras. Drag with the left
mouse button to orbit and the right button to pan. The wheel zooms. Space
toggles between the overview meshes and full nearby GLBs. Home resets the
view. These are inspection cameras and can move through walls.

Stops 19–24 cover the [western Cinta Costera park](https://github.com/Rolilink/open-pty/blob/main/models/skyline/cintasur.md).
Inspect the gazebo from above and beside its benches, follow the approach
to the Atheyna Bylon training centre and compare the southern crossing
from the deck and the lower sidewalk. The deck height is an estimate.

Stops 25–30 visit [Avenida Balboa and Calle 31 Este](https://github.com/Rolilink/open-pty/blob/main/models/skyline/treinta.md).
Compare the tower and its six-level podium, see the notch in Edificio
Daniela from above and follow the estimated pavement around the corner.

Stops 31–40 visit [Atalaya, Element and Calle 32 Este](https://github.com/Rolilink/open-pty/blob/main/models/skyline/calle32.md).
Compare the balcony patterns from the avenue, then follow the southwest
sidewalk past the three estimated thresholds and the service drive.

Stops 41–44 cover the [parking boundary and signalised crossings](https://github.com/Rolilink/open-pty/blob/main/models/skyline/balboa-access.md). Follow the park path back 182.6 m from the parking boundary to find the branch across Avenida Balboa. The parking aisle has no mapped pedestrian connection to that endpoint.

Stops 45–54 visit [La Exposición](https://github.com/Rolilink/open-pty/blob/main/models/skyline/exposicion.md). See Palacio de España, the Gobernación and the clock above the former Palacio de Arte, then walk towards the two stone piers in Parque Belisario Porras. The monument and six secondary artworks are abstract markers. Stops 53–54 show the small circular building between the palaces. Its conical tile roof follows OpenStreetMap tags.

Stops 55–60 visit the three [Calle 42 towers](https://github.com/Rolilink/open-pty/blob/main/models/skyline/calle42.md). Compare the diagonal upper floors at Marina Terraces, the broad setback at Nuovo and the smaller Aquazul tower. The entrances and finished heights are estimates.

Stops 61–68 follow [Calles 39 and 40](https://github.com/Rolilink/open-pty/blob/main/models/skyline/vista.md) in Calidonia. Each pair shows an aerial and a street view. Look for the perforated panels at Vista Balboa, the opening in the screens at South Beach, the red fins at Balboa Bay and the ochre frame at Alexa. Heights, finishes, gates, doors and signal hardware are estimates.

Stops 69–76 explore [Calle 41 and Avenida Cuba](https://github.com/Rolilink/open-pty/blob/main/models/skyline/bonanza.md). Each pair starts above the roof and ends at the estimated entrance. Compare the setbacks at Bonanza Plaza and Torre Habana with the single outlines at Tarraco and Escuela Americana. Heights, finishes and street hardware are estimates.

Stops 77–82 show the [Hatillo block](https://github.com/Rolilink/open-pty/blob/main/models/skyline/hatillo.md) and two neighbours. Look through the upper wings of City Hall and down into its courtyard. The other pairs show the Gorgas faculty building and Hotel Latino. Heights and entrance locations are estimates.

Stops 83–94 visit [Iglesia Cristo Rey and three neighbours](https://github.com/Rolilink/open-pty/blob/main/models/skyline/cristorey.md). Each group of three begins above the roofs and continues with two street views. Look for the bell tower and the arched entry, the school screen, the laboratory sunshades and the two roof heights of the corner building. Heights and entrance locations are estimates.

Stops 95–103 cover [Torre Mundial, Supreme Storage and Condominio Anayansi](https://github.com/Rolilink/open-pty/blob/main/models/skyline/mundial.md). Look down on four roof levels at Torre Mundial and two narrow five-level ends at the storage building. Then look up at the balconies on Avenida 5a Sur. Each group has an aerial and two street cameras. Heights, finishes and entrances are estimated.

Stops 104–112 visit [P.H. Bella Vista, Carmana and Connie](https://github.com/Rolilink/open-pty/blob/main/models/skyline/bellavista.md). Look for the low wing in the first aerial view. From above Carmana, follow the edge of its base where it meets Connie. Each group has two street views after the aerial view. The façades, heights, entrance positions and allocation of 20 levels to the taller part of P.H. Bella Vista are estimates.

Stops 113–121 visit [Clínica Bella Vista, Centro Médico Integral and Hospital Nacional](https://github.com/Rolilink/open-pty/blob/main/models/skyline/nacional.md). Each visit starts overhead and continues with two street views. The one-level strip beside the hospital is about 2.1 m wide. The four-level hospital is a separate building. An open photograph informed the canopy and window details. The entrance side and heights remain estimates.

Stops 122–133 cover [Calles 33 and 34](https://github.com/Rolilink/open-pty/blob/main/models/skyline/nino.md). Visit Hospital Maternidad, Hospital del Niño, Escuela Panamá and Hotel Innfiniti. Each aerial view leads to two street views. Look through the opening under the hospital bridge and follow the narrow roof around three sides of the hotel. The bridge clearance, heights and entrances are estimates.

Stops 134–145 visit [Avenida Ecuador west of Avenida México](https://github.com/Rolilink/open-pty/blob/main/models/skyline/ecuadoroeste.md). Start above Las Dunas and Cancún, then compare the two frontages from Calle 33. Cross to Residencial México and the row of four palms. Each sequence has one aerial and two street views. Façades, doors, heights and the landscaping are estimates.

Stops 146–157 visit [Basílica Don Bosco and Avenida Central](https://github.com/Rolilink/open-pty/blob/main/models/skyline/basilica.md). Compare the white arches from street level with the eight mapped parts from above. Continue to Edificio Central, La Granja and Saloon. The 30 m height applies only to the bell tower. The other heights and the side street entrances are estimates.

Stops 158–175 visit [Avenida Balboa and Calles 42–43](https://github.com/Rolilink/open-pty/blob/main/AVENIDAS.md#avenida-balboa-and-calles-4243--checkpoint-47). Each group of three covers the skyline, the street and an estimated entrance.

Stops 176–211 follow [eastern Avenida Balboa](https://github.com/Rolilink/open-pty/blob/main/AVENIDAS.md#eastern-avenida-balboa--checkpoint-48). The two buildings called Los Delfines are separate mapped footprints.

Press **End** to reach the first neighborhood model. Each site has three
views in order. Look down at the roof, move to street level and then
inspect the façade. The export reads the same camera positions as the web
links on the [contributor map](https://rolilink.github.io/open-pty/contributors/).
The [street register](https://github.com/Rolilink/open-pty/blob/main/STREETS.md)
explains the estimates and references.

The tour also includes Bayfront, Grandbay, PH Bahía Balboa and Decapolis.
Follow the glass bridge between Decapolis and the mall. Drive beneath it
to check the opening against the two separate landings.

The demonstration starts at Marañón. It contains the four original
two-kilometer blocks plus the blocks that own the street models. This
sample has edges where the wider city continues in the web viewer.
The sea is a flat plane at −1.4 m and the renderer uses simpler materials.
The full catalog can include sites outside the demo boundary.

All positions use metres with X east, Y up and Z south. Use the overview
GLB as-is. When replacing a named node with its high-detail GLB, give
the local model exactly one translation of `[x,groundM,z]` in the
same coordinate system. The datum, projection, tile keys and relative
filenames are in `scenes/catalog.json`. The hidden `.gdignore` in
`scenes/` prevents editor pre-import. Keep it when copying the project.

For a headless check run `godot --headless --path . -- --verify` in the
prepared project. The check covers tile membership, file digests, camera
positions, model placement and returning to overview. It does not render
a GPU screenshot.

## Data credits

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Derived
map data and build scripts are in [Open PTY](https://github.com/Rolilink/open-pty).
Heights, lighting, finishes and water levels include estimates. Elevations
are derived from a surface model and use EGM2008.

Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus
Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European
Union and ESA; all rights reserved. The organisations in charge of the
Copernicus programme by law or by delegation do not incur any liability
for any use of the Copernicus WorldDEM-30.

The shared library credits Zanaga et al.,
[ESA WorldCover 10 m 2021 v200](https://doi.org/10.5281/zenodo.7254221),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), for sampled
and filtered canopy estimates where that source applies.
© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data
(2021) processed by ESA WorldCover consortium.

Retain `scenes/credits.json` for the exact notices, source versions,
individual photo credits, terms and changes. These licences cover their
respective inputs. The example code uses the MIT licence in `LICENSE`.
Original cleared artwork © Open PTY contributors is available under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit
[Open PTY](https://github.com/Rolilink/open-pty) and describe any changes.
See the [terms by layer](https://github.com/Rolilink/open-pty/blob/main/LICENSING.md).
