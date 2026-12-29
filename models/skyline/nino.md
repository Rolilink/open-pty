# Hospital del Niño · Calle 34 Este

Start at `/#street-nino`. Look left to see daylight under the enclosed
bridge. On the right the blue grid belongs to a five-storey wing.
The red entrance is on a single-storey wing. Move to `/#C1-nino` to
see how those two roofs fit together.

[Blender generator](nino.py) · [Plan](nino.plan.json) · [Source records](nino.sources.json) · [Audit](calle34-audit.json)

## Tour the block

The [web camera links](../../AVENIDAS.md#calles-33-and-34--checkpoint-44)
match the [Godot stops](../../examples/godot/README.md). Each set of
three visits starts above a building and ends at the estimated entrance.
Heights include the embedded base and rooftop details.

| Stops | Site | Mapped levels | Estimated height |
| --- | --- | --- | ---: |
| 122–124 | [Hospital Maternidad](maternidad.md) | 9 | 33.00 m |
| 125–127 | Hospital del Niño | 5 and 1 | 18.80 m |
| 128–130 | [Escuela Panamá](escuelapanama.md) | 2 | 7.95 m |
| 131–133 | [Hotel Innfiniti](innfiniti.md) | 15 and 3 | 53.55 m |

## Two wings and a separate bridge

The [main outline](https://www.openstreetmap.org/way/146800484/history/4)
covers 1,650.78 m². The five-level part w1583849108 occupies 838.23 m²
and the one-level part w1583849109 occupies 812.55 m². The two areas
fill the site exactly. A one-storey base supports the taller wing,
where four additional levels rise above it.

[The bridge](https://www.openstreetmap.org/way/913228418/history/3)
touches the five-level wing along a 5.12 m edge. Across Calle 34
it meets the unnamed hospital outline w913235077 along 4.57 m.
The adjacent outline has five levels in total. Its internal layout
has not been checked. Neither end meets the low wing.

The bridge has `building:min_level=2`, `building:levels=4` and
`layer=1`. That leaves two enclosed storeys above an opening.
The [shared street geometry](../../src/hospital_link.js) uses a
tapered deck, a visible underside, glass and vertical frame members.
Both engines render it in the context tile. Deck height, glass
spacing and finishes are estimates. See [the clearance check](../../AVENIDAS.md#below-the-bridge).

## The red portal

[Virpana’s photograph](https://commons.wikimedia.org/wiki/Special:PermanentLink/1099692828)
shows a red frame over a glazed entrance, a silver support, a blue
grid and coloured fins at the hospital complex. These observations
informed an original design. The photograph has no confirmed position.
The exact wing and the side facing Calle 34 are tentative.

[A second photograph](https://commons.wikimedia.org/wiki/Special:PermanentLink/1101298829)
shows a curved glazed elevation from the Balboa side. We could not
match its curve to this footprint and left that detail out. Six
[Mapillary views](../../MAPILLARY.md#looking-for-a-second-angle) from
the surrounding roads did not resolve the location. No pictures,
logos, lettering or people appear in the model.

## Help with one detail

1. Check [issue #18](https://github.com/Rolilink/open-pty/issues/18) for an
   existing claim. Claim the Hospital del Niño **red portal**.
2. Find a second openly licensed exterior view showing the portal and
   a fixed reference such as the bridge, street corner or end of the
   tall wing. Follow the [mapping skill](../../.agents/skills/map-open-pty/SKILL.md)
   before using the picture. A matching name alone is insufficient.
3. Give the creator, source link, licence, date, position and direction.
   Explain whether the portal belongs on w146800484 or another outline.
   Use `Refs #18` in the research PR. No Blender setup, token or image
   upload is needed. Avoid recording faces, plates or personal details.

## Reproduce the checks

Use the [contributor setup](../../CONTRIBUTING.md). The retained plans
suffice for rebuilding. The four scenes have seven editable Blender
collections and four finish groups apiece.

```sh
for scene in maternidad nino escuelapanama innfiniti
do
  .venv-blender/bin/python -B "models/skyline/$scene.py" || exit 1
done
node scripts/check_sources.mjs
.venv-blender/bin/python -B scripts/check_blender.py maternidad nino escuelapanama innfiniti
.venv-blender/bin/python -B scripts/native_lod.py --only maternidad nino escuelapanama innfiniti
node --test scripts/calle34*.test.js
```

For the independent [audit](../../scripts/check_calle34.py), put the
[26 December 2026 extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
in the ignored cache. We used Python 3.12, osmium 4.2.0 and Shapely 2.1.2.
The script checks the file digest and compares its report byte for byte.
It checks all closed part ways with positive area overlap at the four sites
and bridge. It also checks building and multipolygon relations using any
selected building or part. A mapped contact is evidence of a shared node
or edge only. In a shared worktree, set `OPEN_PTY_PAUSE` to the main
checkout’s marker as described in the project instructions.

```sh
.cache/venv/bin/python -B scripts/check_calle34.py .cache/panama-261226.osm.pbf
```

## Credits

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Retain attribution and offer publicly used derivative databases or qualifying
changes under ODbL. Each plan preserves the processed [terrain](../../TERRAIN.md#checkpoint-44)
notice and disclaimer.

[Virpana](https://commons.wikimedia.org/wiki/User:Virpana), Wikimedia Commons,
1 October 2025, [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
The two photographs are credited [individually](#the-red-portal).
[edward](https://www.mapillary.com/app/user/edward), Mapillary, 27 August 2025,
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
See the [six separate records](../../MAPILLARY.md#looking-for-a-second-angle).

OpenAI Codex for Open PTY · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)
for original modelling details, code, tests and writing in this pass.
Existing work and [external inputs](../../SOURCES.md#checkpoint-44)
retain their own terms.
