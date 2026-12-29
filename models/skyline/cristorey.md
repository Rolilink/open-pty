# Iglesia Cristo Rey · Calidonia

Stand across Avenida Justo Arosemena in `/#street-cristorey`. The
bell tower is to the left of the arched entrance. At the top, look
between the columns through to the sky. Switch to `/#C1-cristorey`
to see how much farther the church extends behind the façade.

[Blender generator](cristorey.py) · [Plan](cristorey.plan.json) · [Source records](cristorey.sources.json) · [Audit](cristorey-audit.json)

## Tour the block

Each group in the [Godot sample](../../examples/godot/README.md)
starts above the roof and continues at street level. The
[web views](../../AVENIDAS.md#cristo-rey--checkpoint-40) have matching
positions. Model heights below include the portion of the base
embedded in the [terrain](../../TERRAIN.md#checkpoint-40).

| Stops | Building | Mapped levels | Estimated height |
| --- | --- | --- | ---: |
| 83–85 | Iglesia Cristo Rey | No total recorded | 21.80 m |
| 86–88 | [Escuela Latinoamericana](escuela.md) | 2 | 8.34 m |
| 89–91 | [Laboratorio Central](referencia.md) | 3 | 11.90 m |
| 92–94 | [Unnamed corner building](esquina.md) | 1 and 2 in adjoining sections | 8.61 m |

## Read the map

The 1,142.15 m² church is w385872844 v3. Three `building:part` ways
account for just over a third of its plan. The remaining 749.11 m²
is still inside the building. The generator fills that space and
preserves the returns of the perimeter. Counting the individual parts
as separate buildings would duplicate the frontage.

| Way | Area | Tagged levels | Interpretation in the model |
| --- | ---: | ---: | --- |
| w1572458634 v1 | 19.70 m² | 3 | Domed bell tower closest to Calle 37 |
| w1572458635 v1 | 47.33 m² | 3 | Taller end of the wing, with three arches |
| w1572458636 v1 | 326.01 m² | Unknown | Lower wing with shuttered windows |

Two more parts lie entirely within w385871402 next door. The two buildings
share a wall with the church along n14325473411 and n14325473412.
Neither adds a floor to the church. The [checker](../../scripts/check_cristorey.py)
tests polygon intersections in the full extract and looks for
building relations using any of the nine rings. It does not reconstruct
every unrelated multipolygon. No metric height, roof shape or entrance
was tagged on the nine rings checked.

## Read the photographs

Virpana’s [first view](https://commons.wikimedia.org/wiki/Special:PermanentLink/1102357012)
shows a tall, dark arch, pilasters, a balcony with balusters, an upper
window and the cross on the raised gable. The [second view](https://commons.wikimedia.org/wiki/Special:PermanentLink/1102357002)
also shows the pale belfry on the left, tiled eaves and three arches
to the right. Both photographs are from 17 October 2025. They have
nearly the same angle. The attribution of those features to individual
map parts remains an interpretation.

The belfry has eight open bays in the model. The door panels, fanlight,
small ornaments, shutters, arch proportions, roof slopes and rear bays
are estimates. The model omits the figure above the dome, insignia,
religious artwork and text. A crossing is visible in a photograph.
Its exact location and extents are unverified, so the model adds no
pedestrian route from it.

## Help with one detail

1. Check [issue #18](https://github.com/Rolilink/open-pty/issues/18)
   for claims. Pick the church roof along Calle 37, the position of
   the avenue crossing, or the entrance to the neighbouring building.
2. Check the [mapping skill](../../.agents/skills/map-open-pty/SKILL.md)
   before opening any image. A view from the side with a verified
   bearing would provide information that the two existing views lack.
3. Record the way or node, revision, camera direction, creator, file
   licence, date and exactly what the evidence establishes. Keep
   unknowns explicit. Send a research-only PR with `Refs #18`. No
   Blender installation or API key is necessary for that task.

## Reproduce the checks

The [contributor guide](../../CONTRIBUTING.md) covers Blender and Node
setup. The retained plans suffice for rebuilding. Each export has
seven editable Blender collections and four finish groups. The
[tests](../../scripts/cristorey.test.js) check all three tiers, including
four lines through opposite belfry openings and the last few centimetres
of each threshold.

```sh
for scene in cristorey escuela referencia esquina
do
  .venv-blender/bin/python -B "models/skyline/$scene.py" || exit 1
done
node scripts/check_sources.mjs
.venv-blender/bin/python -B scripts/check_blender.py cristorey escuela referencia esquina
.venv-blender/bin/python -B scripts/native_lod.py --only cristorey escuela referencia esquina
node --test scripts/cristorey.test.js scripts/cristorey_street.test.js scripts/hatillo_roads.test.js
```

To repeat the map audit, place the [26 December 2026 Panama extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
in the ignored cache. We used Python 3.12, osmium 4.2.0 and Shapely
2.1.2. The script checks the file digest before reading the selected
records. It compares the JSON byte for byte. Use `--json` to inspect
the new report. In a shared worktree set `OPEN_PTY_PAUSE` to the main
checkout’s pause marker as described in the project instructions.

```sh
.cache/venv/bin/python -B scripts/check_cristorey.py .cache/panama-261226.osm.pbf
```

## Credits

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Retain attribution and offer publicly used derivative databases or
qualifying changes under ODbL. Each plan retains the processed
[terrain](../../TERRAIN.md#checkpoint-40) notice and disclaimer.
Virpana released both Wikimedia Commons photographs above under
[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
The [register](cristorey.sources.json) pins both revisions and
original file checksums. The models contain no external image data.
[Mapillary](../../MAPILLARY.md#cristo-rey-and-neighbours) supplied metadata
only. The [block sources](../../SOURCES.md#checkpoint-40) cover all four sites.

OpenAI Codex for Open PTY · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)
for original code, modelling details, tests and writing in this pass.
Pre-existing work and external inputs retain their respective terms.
