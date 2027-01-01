# How we model Panama City

[En español](docs/estrategia.md) · [Choose a block](research/) · [See the current evidence](research/field/maps/zones/132.png) · [Open the contribution guide](CONTRIBUTING.md)

**The Panama Canal comes first.** Take one continuous stretch of road, waterfront or public space. Name the two ends and the feature IDs. A useful first contribution can be as small as the route from one crossing to a building entrance.

## Which places need individual models?

| Where | What to build | First walk or crossing |
| --- | --- | --- |
| [Canal and both banks](zones/canal-y-oeste/) | Each structure along the Canal, including Miraflores, Pedro Miguel and Cocolí. Trace the two bridge approaches, the locks, public buildings and changes in water level. | Check both approaches to [Puente de las Américas](zones/canal-y-oeste/Z2/) and [Puente Centenario](zones/canal-y-oeste/Z4/). Inspect the underside from below. |
| [Amador](zones/canal-y-oeste/Z1/) and [Ciudad del Saber](zones/canal-y-oeste/Z3/) | Every building, entrance and workplace. Connect the campus and the Calzada de Amador (Causeway) to the paths, docks, trees and grass around them. | Follow the Biomuseo threshold to the promenade. Continue through Naos, Perico and Flamenco in separate tasks. |
| [Panamá Centro](zones/panama-centro/) | Every footprint and façade, including small homes, kiosks, offices and garages. Pay particular attention to Calidonia, San Francisco, Coco del Mar and Paitilla. | Check the bases of adjacent towers on Avenida Balboa. Walk each driveway to its sidewalk and crossing. |
| [Casco Antiguo](zones/casco-antiguo/) | Every building and street edge, including balconies, arcades, plazas, narrow streets and the sea wall. | Walk the pedestrian sections of Avenida Central, **La Peatonal**. Match the shopfronts, paving transitions and cross streets. |
| [Costa del Este and Santa María](zones/panama-este/E1/) | Every tower, house, office and entrance. Include parks, tidal channels and connections to Corredor Sur. | Follow a shaded path past a lobby, service access and drainage edge. Check the next intersection at walking height. |
| [Other neighborhoods](zones/) | Model landmarks individually. Use local, varied building families for ordinary structures. Preserve each mapped footprint, street and grade. | Compare several different blocks before deciding which features recur. |

These are goals for modeling. Use the atlas and [contributor records](credits/) to see which objects already have work. A zone can contain more than one treatment. Follow the physical place through a tile or district boundary and give each shared object one owner.

## What every street needs

1. **Work from open evidence.** Follow [automatic discovery](MAPILLARY.md#automatic-discovery) and [source clearance](SOURCES.md). Match the footprint and date to multiple independent, credited views. Check the return wall, back or opposite approach. A camera position alone proves very little. Preserve previous grants and record changes under the [applicable terms](LICENSING.md).
2. **Start at the threshold.** Model doors, glazing, recessed entries, awnings, loading areas, office drop-offs, parking, ramps and stairs where supported. Preserve party walls, real gaps and courtyards. Check the roof, front and side together. Individual towers, malls and landmarks require editable Blender geometry and a portable export.
3. **Follow the pedestrian.** Look for a continuous path past each entrance, crossing and bus stop. Match curb cuts, tactile paving, street and sidewalk materials, signals, lighting, cycle paths and drainage. Keep pedestrian-only sections free of through traffic. Where a route is uncertain, leave a gap to check.
4. **Continue into the park.** Trace paths, steps, shade, benches, grass edges, planted beds, trees, play areas and fountains that can be verified. Choose species or tree forms and planting patterns from local evidence. Keep vegetation clear of doors and paths.
5. **Check the grade.** Compare the pinned elevation surface with the scene. Inspect road ramps, bridge decks, bank edges, water levels and building pads separately. Keep missing elevations blank. A surface sample can include tree canopy or a roof.

### Local building families

Choose dated views from several positions on more than one street. Note roof shape, building mass, shade, railings, wall finishes, shop fronts, vegetation and setbacks. Separate recurring patterns from one-off features. Keep a source note with each set.

Vary compatible components by a stable footprint ID. Respect known dimensions, access and shared edges. Inspect a full row for repeated combinations and a side angle for floating foundations. Reuse a design in another neighborhood only after a local comparison. Keep generated context marked **quick** until the individual object is checked.

### Metro access now and a connected system later

Every Metro entrance deserves individual detail, including in areas that use building families. Trace the public route from the curb through stairs, lifts, escalators and covered crossings. Check bus transfers, the accessible route and the space under elevated tracks. Retain a stable entrance ID and distinguish public, paid and service areas.

Link [Metro epic #1575](https://github.com/Rolilink/open-pty/issues/1575) for future work on connected platforms, transfers, portals, tunnels, viaducts and riding a train. Report a missing link explicitly. A visible canopy alone cannot establish an underground connection.

## Keep the journey smooth

Use a light silhouette at a distance and stream closer geometry in small areas. Prefetch along the route, keep the previous level visible until its replacement is ready and release unused resources after leaving. Reuse shared meshes and materials. Keep the same coordinates, entrances and collision surfaces when detail changes.

Use the [local route profiler](PERFORMANCE.md) to measure memory, frame timing and recovery after a missing tile. Compare the same route before and after a change on the same device. Start cold, climb a hill, turn back, cross a tile edge and pass beneath or over a bridge. Record time to first usable view, median and 95th-percentile frame time, stalls, peak memory and memory after returning. Include the device, viewport, quality and route. Check for missing ground, disappearing buildings, abrupt swaps and blocked paths. Say which engines you tested.

## What qualifies as finished?

| Record | Evidence to leave |
| --- | --- |
| **Detailed** | An individually checked model, its sources, estimates, matched street and overhead views, an entrance or landmark close-up, and independent review. |
| **Quick** | A footprint or local treatment that still needs individual work. Identify the reusable components and estimates. |
| **On hold** | A precise question, the conflicting or missing evidence, the next view or measurement needed and the affected IDs. Leave the uncertain detail out. |

For a large area, set a **review checkpoint** and a **hard stop** before starting. At the checkpoint, compare the remaining blocks with the time and resources left. If they will not fit, use approved local families for provisional context where possible. Open a linked follow-up issue for the outstanding individual work. Leave the neighborhood open for the next contributor.

A useful follow-up names the parent locality, block limits, exact IDs, current treatment, missing details and acceptance views. For example, “Amador · [#1238](https://github.com/Rolilink/open-pty/issues/1238) · verify the roof return and pedestrian approach at [w74450873](https://www.openstreetmap.org/way/74450873). Compare an oblique view with a walk from the curb and record which dimensions remain estimates.”

In the PR, include the [source record and contributor credits](AGENTS.md), the visual review findings, fixes and performance results. Use `Refs #` with the locality number. A successful export or a photograph count alone does not complete a block.
