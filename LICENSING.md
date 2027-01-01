# Using Open PTY

Choose the row that describes the part you want to use. The defaults below cover original material that Open PTY has the right to license. A file header, a named contribution or a source record with its own grant takes precedence for that material. A single scene may contain several layers.

| Material | Default terms | What travels with a copy |
| --- | --- | --- |
| Viewer, website, tooling, tests and examples | [MIT](LICENSE) | Copyright and permission notice |
| Blender Python scripts that call its API, including generators using `bpy` or `bmesh` | [GPL-3.0-or-later](LICENSES/GPL-3.0-or-later.txt) | Source, notices and the GPL. Mark changes and dates. This applies to the script, independently of its output. |
| Original artwork in cleared Blender scenes and exports, including GLB, original illustrations, documentation and research prose | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) | Credit the author and Open PTY, link the source and [license](https://creativecommons.org/licenses/by/4.0/), keep notices and describe changes |
| Material explicitly dedicated to the public domain | [CC0 1.0](LICENSES/CC0-1.0.txt) | Preserve the dedication and provenance in the project. Attribution is appreciated. |
| OpenStreetMap features, Open PTY’s adapted map database and derived location records | [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) | Credit [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright), link the license and provide the applicable adapted database or a qualifying set of changes under section 4.6 |

The [Blender FAQ](https://www.blender.org/support/faq/) explains the distinction between scripts and models. Existing permissive grants on individual contributions remain available. When distributing a script that uses the Blender API, keep those notices and distribute the combined script under GPL version 3 or any later version. Ordinary viewers can load the exported GLB without including the Python generator in their code.

## Reuse a scene

1. Read the model note, its sibling `.sources.json` and the [contributor record](credits/). Identify the creator, version and source of each part. See the [Plaza de Francia grant](models/casco/plazafrancia.md#terms-for-this-contribution) for an example of CC0 geometry and ODbL locations in one scene.
2. Use the released scene catalog from the build. The [hold list](models/held.json) and [evidence policy](SOURCES.md#evidence-held-out-of-new-work) identify inherited material pending review. The project makes no new grant over third-party rights or uncleared assets. Keep those assets out of redistributions.
3. For a render, show the applicable map and terrain credits. When sharing an adapted database or a work made from one, offer recipients the corresponding machine-readable database or qualifying changes. See the [full notices](GUIDE.md#coverage-and-attribution) and [terrain terms](TERRAIN.md#credits).

For example, a credit for an adapted CC BY model could read “Open PTY, [author and model title], [permanent link], CC BY 4.0. Materials and level of detail changed.” Replace the brackets and link the license. Include separate map and terrain notices when used.

### Las Bóvedas and Puente de las Américas

- [cababa’s ten Plaza de Francia and Las Bóvedas scenes](https://github.com/Rolilink/open-pty/pull/104) use [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) for the original work. Each scene has its own reference register.
- [Puente de las Américas](models/skyline/americas.md#terms) by Gilberto Ramos ([cpu-16](https://github.com/cpu-16)) uses [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) for the geometry and notes. The generator, test and contributed viewer changes carry his CC0 1.0 dedication. The viewer places the original model over the mapped road and walkways.

Both contributions retain the separate OpenStreetMap and photo credits in their source registers.

## Data, images and dependencies

- The [source register](SOURCES.md) and [research directory](research/) identify the applicable sources and modifications. Copernicus WorldDEM-30 requires its modified-product credit and disclaimer. ESA WorldCover, census tables and other independent data retain their stated terms.
- [Mapillary photographs](https://help.mapillary.com/hc/en-us/articles/115001770409-CC-BY-SA-license-for-open-data) remain under CC BY-SA 4.0. Credit each original and creator, link the license and identify modifications. Keep adaptations under the applicable share-alike terms. Publish [derived geographic metadata](https://help.mapillary.com/hc/en-us/articles/115001777705-OpenStreetMap-compatibility) as publicly accessible ODbL data. Wikimedia Commons terms vary by file. Check each original before reuse.
- Photographs, logos, music, recordings, linked media, third-party dependencies and data keep their own terms. An image license covers the photo. Check separate rights in depicted works. Three.js retains its MIT notice, which ships with the viewer.

To submit work, follow the [contribution terms](CONTRIBUTING.md#your-own-work). Include the license and limits of your own contribution and the credits for material you used.
