# Reviewing façade relief in Open PTY

Use this check for a detailed high-rise, landmark or a reported flat façade.
Keep the review local to the changed buildings. A district mesh can be useful
context while a specific elevation still needs photographic verification.

## Prepare one brief

Use the approved block evidence. Match a permanent corner, street direction
and neighboring outline before assigning any photograph. A shared podium
does not establish that both towers have identical balconies.

Write three short lines for the worker.

1. **Locked facts.** Record the OSM owner, version, measured or tagged
   height, level count, footprint, mapped parts and the terrain datum.
2. **Visible form.** Identify the street-facing side. Describe the outline
   and where glazing sits behind a slab, pier, canopy, arch or return.
   Record which view supports each observation. Note obscured elevations.
3. **Task and proof.** Name a generator function, the specific geometric
   change and the two camera positions that should reveal it. Separate
   estimates from tagged dimensions. Preserve source credits.

For example, at [Le Méridien](../../../../models/skyline/meridien.md)
the [cleared street observations](../../../../models/skyline/meridien.sources.json)
support a covered colonnade, brackets, tall arched windows, a balustrade
and a recessed service bay in the visible end wall. The tagged 48 levels
and 159 m height constrain the envelope. The depth of the recess and
repetition above the photos are estimates. The adjacent Vista Marina tower
has a separate outline and a different raised frontage.

## Diagnose before editing

| What you see | What to change in Blender | What to inspect |
| --- | --- | --- |
| A long striped wall with no change at the corner | Set back the glazing plane. Give piers, sills and slab edges a front, underside and end returns. | Orbit past a corner. The end faces should become visible and reveal the space behind them. |
| Balconies look painted on | Model the projecting slab, its underside, a return and a railing attached at the slab. Keep the door behind the rail. | From below, see the soffit. From the side, see daylight or shadow between rail and door. |
| A portico looks like a dark rectangle | Cut back the lobby. Continue the overhang onto supports and leave a clear path to the door. | At pedestrian height, the columns should occlude different parts of the lobby as the camera moves. |
| A patterned end wall hides a recess | Cut the slot in the shell first. Add the back wall, side returns, window reveals and horizontal lips that the observations support. | Check an untextured view for a real recess. Check that a solid wall does not fill it. |
| Every tower looks alike | Compare podium height, shaft count, setbacks, bay rhythm, parapet and roof profile with that building's evidence. Change the relevant section. | In an aerial view, identify the building by shape with signs and colors hidden. |
| The only evidence is an OSM outline | Build the terrain-fitted context mass and any recorded parts. Label illustrative details and list the missing elevations. | Keep it in the generated category until the relevant views have been checked. |

A smooth wall may be accurate. Preserve it when the evidence supports it.
Do not add arbitrary ridges, logos or a neighbor's balconies to pass review.
Use the least geometry that preserves the observed shadow breaks at each
viewing distance. Keep supports, corners, large balconies and major setbacks
in the middle distance. Reserve handles and mullions for the near mesh.

## Run a small review

From the repository root with the project dependencies and Chrome installed,
capture a released building before the edit. Rebuild the approved Blender
export between the two captures. The label keeps each sheet separate.

```sh
node scripts/facade_review.mjs meridien --bearing 59 --label before
# Edit the generator, rebuild the model and refresh the distance meshes.
node scripts/facade_review.mjs meridien --bearing 59 --label after
node scripts/facade_review.mjs meridien --bearing 54 --height 11 --label entrance
```

For a second opinion, compare those sheets yourself or preview the optional
worker request below. Use only credited project renders. Add `--run` once to
request a review if the preview is correct and the worker is available.
Use the block and ID from the building’s audit. For a new site without a
baseline, use the revised and street views and say the baseline is missing.

```sh
python3 scripts/map_worker.py visual --block balboaeste --only meridien \
  --image .cache/facades/meridien.before.jpg \
  --image .cache/facades/meridien.after.jpg \
  --image .cache/facades/meridien.entrance.jpg \
  --task 'Compare the same corner. Check the paired windows, end slot and supports. Name a visible gap, one uncertainty and the next view needed. The recess depth is estimated.'
```

A useful response names the object and the correction. For example,
“Frame 2, east wall. The unpainted surface still spans the space between
the two window rows. Cut back the shell first. Check the center ray hits
farther inside than both sides.” Reject a suggestion that just adds
stripes. If the reviewed mesh already has that recess, record the visible
result and move on. For these Balboa scenes,
`node --test scripts/facade_depth.test.js` checks the modeled sections and
shoots those three rays at Le Méridien.

## Proof and acceptance

- Run `node scripts/facade_review.mjs meridien --bearing 59` with the actual
  ID and a bearing that exposes the front and the adjoining wall. Inspect
  the full mesh and the untextured close-up. The sheet is a diagnostic,
  separate from the neighborhood views. Use `--height 12` for a detail 12 m
  above the base. Check the lower storeys and shaft separately.
- Read the measurement beside the image. The command samples horizontal,
  downward-facing right triangles 20–90% up the exported shaft. It keeps
  the largest short leg at each distinct centimetre of elevation for spans
  ≥1.4 m and depths of 0.12–2.5 m, then reports the count, median and maximum.
  These are model dimensions. They cannot verify a real balcony depth.
  A wide buried slab can produce a large value. A curved or flush façade
  can have no sample. Check the actual gap in the unpainted view. Never add
  geometry just to increase a number.
- Compare the same camera before and after the change. Check an oblique
  overview, a pavement-height view, and a close angle that shows both a
  projecting edge and what lies behind it. Check the full mesh actually
  loaded on desktop and phone. A successful click alone cannot prove depth.
- Keep one source of ownership. Check that fins stay in the approved
  perimeter, rails sit on slabs, entrances meet ground, and no opening
  is blocked. Confirm tagged heights and roof steps at each detail level.
- For a batch, check **every changed building**. A good neighboring tower
  cannot clear a flat one. Mark each as verified, estimated context or
  blocked, and say which elevation remains uncertain. A change in paint,
  an increased triangle count or a passing export alone cannot clear a
  reported relief defect.
- Report one bounded correction per failed view. Give the frame, object,
  observed defect and acceptance condition. If the evidence runs out,
  preserve the uncertainty and ask the coordinator to review the gap.
  Keep photos and temporary captures outside Git and attach only credited
  project renders to a public PR.

## Group review

After each group, the coordinator sends one bounded comparison to an
independent reviewer: the strongest visual model the contributor
[picked](workers.md#pick-your-models), at high effort, or a person. Use a
fresh session that only returns feedback. A cheap preliminary review cannot
sign off a group.

1. Index every site in street order and state the direction. Attach real
   photographs from verified OSM-linked evidence, Mapillary or Wikimedia
   Commons alongside the group's aerial, street and clay renders. Give
   creator, licence, pinned revision, direction and landmarks for each.
   Keep references private. Never send tokens or raw metadata. Use only
   permitted open photographs. Missing or ambiguous views mean an open
   evidence gap for that site. Do not invent the obscured side.
2. Ask for feedback only. For each ID report the frame pair, severity,
   visible mismatch, uncertainty, one correction and a way to verify it.
   Start with roof height order and offsets. Check the same silhouette
   from two angles, then check overlaps, street continuity, shared bases,
   entrances, physical returns, arches and finally material zones.
3. The coordinator checks the claims, fixes the model and repeats the
   affected views. Add one validated rule here before the next group.
   Flag unresolved mismatches on the PR. Keep source imagery out of Git.

### Lessons from Avenida Balboa

BICSA passed a slab measurement while its upper volumes still formed a
box. Compare the low framed waterfront section, silver shoulder and rear
bronze crown separately. From east to west check BICSA, Hilton, Waters,
YOO and Princesa/Condesa together. A small separation between outlines
does not prove a usable passage. Inspect the pedestrian sightline and
mapped roads before adding any closure. Treat local reports as observations,
not measurements. Check the common podium under both residential wings.

For each adjacent pair on Avenida Balboa, check pinned OSM streets, paths and
open lots against cleared Mapillary street views. Preserve true breaks. Never
fill the whole corridor automatically. Keep uncertain connections flagged.

### Checking a curved base

On Princesa y Condesa, the readable sign sits on a straight lintel. The
courses above it bow in plan. The tall arched windows visible farther west
belong to a different frontage. A single word such as “arched” cannot
distinguish these forms.

Before authoring, compare several checked Mapillary frames from approach,
broadside and departure where possible. Use a sign and two fixed neighbors
to follow the same building across the sequence. Check Commons skyline
views from a different vantage for the roof and the ends of the slabs.
Consecutive frames from one pass count as one viewpoint sequence. Record
missing angles rather than inferring them from a camera heading.

Test a shared base in the assembled district. A Blender view can omit the
site geometry. Check an upward ray under every projecting section and a
horizontal ray through the central recess above it. A flat top with no
underside leaves holes at eye level. Preserve the mapped notch and label
any estimated connecting section separately.

### Separate neighboring entrances

Follow a street sequence through the corner, then compare its sequence
order with OSM and an independent skyline view. At Le Méridien the
canopy turns onto the side street. The dark garage and yellow markings
across that street are at Villa del Mar. Check the adjoining bank sign and the road before assigning the
nearby arches to a property. Keep gates, vehicular recesses and through streets distinct.

Check both sides of a paired building. Vista Marina has circular openings,
capped masonry and a fence where the hotel has horizontal glazing. Record
the capture date before borrowing a silhouette from it.
The 2016 scene shows the bank under construction. A later view shows the
finished facade. Measure the depth between mullions and floor edges so a
projecting belt cannot stand in for a missing fold.

### Test the space between buildings

Capture a street sequence and a bay view with both neighbors visible.
Check the order of the podiums, service drives, trees, covered entrances
and stacked balconies. A mapped gap may be a private recess. An access
drive can run across a continuous podium. In this stretch the resident
account, image sequence and OSM ways support short inset screens and
two separate drives. Document the uncertainty before adding any infill.
Give estimated planting its own local coordinates. Check the road width
at every trunk and shrub and leave the through lanes clear.

If a wraparound balcony is chamfered, a rectangular underside sampler
can miss its projection. At YOO the sample found a 0.29 m feature.
Parallel rays through the slab edge and the glass above its railing
instead give about 2.6 m of modeled depth. Test at least two bays in
the near and middle meshes, then look up at the soffit from below.

Include the threshold, posts and planted strip in a close entrance view.
Keep a second street angle across the lane that shows neighboring façades.
Check that a desktop click and a phone tap hit the intended exposed wall
after the trees are present. A tree can hide a valid test target.

### Check construction dates and frame both roofs

Compare the imagery dates with the part revisions. Document an unfinished
site as construction if the registered data still says so. A pale work
board, an exterior hoist and a fence can distinguish a construction site
from the completed building next door. Keep the board blank and record
where the evidence ends. Leave upper finishes marked as estimates.

At the new Hospital del Niño, the first street view lost the 16-storey
roof. Back the camera away until both the high and low rooflines fit,
then use a separate close view for the open work level. Verify that the
old hospital still selects its own footprint.


### Raised shopping galleries and sloping roads

- Follow the same glazed bay around its corner. Compare the thickness of the
  surrounding solid frame, grille and opaque return in two successive frames.
  A thin exposed truss can lose a substantial perimeter frame at middle range.
- Check a gallery's minimum height against the highest sample under that
  section. Subtract its footprint from the lower volume, then cast rays
  from below the soffit at all three detail distances.
- Check the street camera against adjacent roofs and elevated lanes. Show
  the actual turn in an oblique overview if a neighboring property blocks
  a pedestrian view. Keep signs and displays on their own parcels.

### Working harbors and waterfront markets

- Show a boat broadside and bow-on at water level. Check the freeboard,
  cabin glass, rail thickness and spacing against more than one photo.
  Vary the hull sections, roof steps and fittings within measured clearances.
- Check an open pier from underneath. Look for gaps between its piles,
  diagonal braces, a gap under the canopy and a credible flight to the water.
  Bound the static tide separately from the land surface. Label invented
  traffic and moorings as illustrative, including in the contributor map.
- For a market with conflicting roof evidence, compare the end wall, an
  interior ridge and the side silhouette. Preserve the mapped level count,
  document the discrepancy and show the entrance from an unobstructed
  pedestrian angle. Keep the full height of the ground floor in frame.

### Promenades and park crossings

- Trace both pedestrian and cycling axes through each boundary. Sample the
  exported top faces at every distance. Check clear headroom at the end of
  each rail and include uphill service lanes when sizing bridge approaches.
- Compare one frame from a path, one from its landing and one from above.
  A narrow strip of curb or a rail can sever a walk even when the aerial
  view looks continuous. Keep walkways open through mapped water features.
- Check the road surface and actual tagged lane counts in the aerial view.
  Reserve both parking aisles and sight lines before adding estimated cars,
  lamp posts, layered planting and groups of palms. Document the estimates.

### Storefronts under a skyline

Confirm the order of the parcels from the direction of travel, camera positions,
cross streets, footprint returns and a second angle. A canopy ahead of the camera
cannot justify placing it on a shop the camera has passed. Label pictures of
other buildings as context and record the exact sites under `appliesTo`.

Check the street view for opaque panels, buried doors, repeated frames and
cameras under highways. Give a recessed shop jambs, a lintel, a real threshold
fitted to the slope and a closed underside to each projecting slab. Vary window
spacing only where the references or geometry warrant it. Keep a dark louvre
separate from transparent glazing. If the lane strip crosses a door, test the
mapped road axis and the actual wall before adjusting an inferred width. Check
for other buildings above the roof as well as at street level. Keep one owner
for every overlapping volume. See the [Marbella example](../../../../STREETS.md).

### Adjacent towers with similar balcony grids

Use the direction of travel, the order in which openings become visible and at least two stable neighboring roofs to assign each silhouette to its parcel. Verify the order with an oblique or overhead view. Document ambiguity. If the podium is obscured, call the entrance provisional.

Check the court width in structural bays, jamb color, exposed bracing, underside, staggered returns and crown steps separately. Where there is evidence for an opening, test rays through the space and through both side walls at each detail level. Keep the opening clear of hidden floor plates. Compare both buildings side by side with the sequence at street and roof height. See [Bayfront and Grandbay](../../../../models/skyline/bayfront.md).

### Colonnades and curved returns

Check an oblique approach and the next view past the corner. Compare how much of the window each column hides as the camera moves. Match the shadow behind the columns, the capital and the offset of the glazing before adding individual panes. Carry a visible curve into the eaves. Verify the arch is open below its soffit with a solid pier on each side. In the street tile shader, palette slot zero draws automatic window bands. Give a plain end wall or a modeled opening its own material. See [Edificio La Abeja](../../../../STREETS.md#edificio-la-abeja).

### Rounded corners at a junction

Locate the radius against the turning vertices in the footprint. Compare the door widths, solids between them and canopy shadow in two different views. Count window rows independently from the mapped level count. A clerestory or upper screen may conceal a level. Carry the eave around the return and check the base against both road edges. Date older views and say which present-day details are unresolved. See [the bank on Avenida Central](../../../../STREETS.md#banco-nacional-on-avenida-central).

### Attached commercial rows

- Check both ends of each shared wall against the next parent. A 6 m storefront can be the exposed end of a 35 m lot. Start glazing above the adjoining roof on a shared side. Keep inner courts open and respect lower roof inserts.
- If a tiny gap between two OSM parts makes the generator reject a whole façade, inspect the projected seam. Constrain any repair to that site, document the tolerance and test the roof on both sides. A clear camera can still face a blank mesh.
- Compare the whole block from the road before adding ornament. Keep jambs aligned vertically. Vary bay groups, opaque ends and sill depths between adjoining buildings. Bring shade over recessed entrances without occupying the public path. Check the ground line for hovering or buried doors.
- Use `context` in the photo register for area-only comparisons. Label the model quick, describe the uncertainty and show **Area photos** in its record. Never claim those views establish an exact tenant, façade or color. Require identifiable views before promotion.
- Include the true street, detail and overhead renders and the licensed originals in group review. Check the path from the street camera to the façade against closed neighboring rings, then inspect actual pixels for obstructions. Recheck the group after changes.

### Sloping frontages and foreground buildings

Compare the top level with the parent before adding any podium levels. A 13-storey volume over a two-storey part can have 13 levels in total. Trace the roof step at both ends. Check that no thin strip of the upper roof remains behind the lower wing.

At a long storefront, sample the same adjusted terrain the viewer uses. Check the curb and each entrance from the low end, middle and high end. Keep the walk inside the mapped frontage. If a mapped stall hides the base, preserve it. Include a second view through an actual gap so the reviewer can inspect the threshold. Compare that view with the exported mesh and retest the camera after moving it.

### Towers beside elevated roads

Trace a continuous stack of exposed slab edges in more than one frame. Separate the podium, repeating intervals and rooftop enclosures before counting. Use a route-aligned view to compare the outer silhouette, then check the wall-to-opening ratio and the last window at the crown in a closer frame. Large uninterrupted walls can be real. Omit temporary advertisements and do not fill a blank plant enclosure with guessed windows.

Where the route crosses another road, place the comparison eye relative to the mapped deck. Check both the exported pose and the viewer’s actual tilt limits. Keep a second, genuine ground-level entrance view and test the profile in near, medium and distant exports.

### Pitched roofs over multiple wings

Check roof tags on the parent and each part. Compare the eave, color and peak at the ends of each wing. Look straight down to catch caps that bridge a court. For a hip roof, use the mapped outline and fit the ridge inside it. Preserve the roof step where a narrow wing meets the main volume. Test for sloping faces and the recorded total height. If the ridge has no measured height, identify it as an estimate.

From eye height, pick out the entrance before accepting the model. Where a return clips the frame, increase the jamb width and retest that elevation for glazing. A different wall can contain openings even when the one facing the camera is blank. Keep a continuous sunshade aligned between its supports. Frame both sides of an entrance court in the street view before moving in for a detail.

### Commercial buildings with an annex

When a lower roof lies inside the parent ring, check each height with a vertical ray in the shipped 3D viewer geometry. Probe both wings and the core separately. In a top view, a roof covering a recessed area can resemble correct geometry even if its height is wrong. Check the exposed elevations from the street as well.

Inspect the corners at maximum zoom. If a thin face rises above the end of the annex, check for a coordinate that doubles back along the parent edge after rounding. Project only the nearby junctions onto the same boundary and subtract the low wing from the upper footprint. Test the maximum vertex height at the exposed corner as well as the center. Show both returns from a second direction, and leave any shared wall unglazed.

### Buildings on named grounds

Check both the building outline and the surrounding grounds in the permitted OSM extract. A site name can locate a group of buildings without confirming which entrance belongs to which structure. Record the specific building as the owner. Do not infer symbols, inscriptions, towers or a roof profile from a nearby place name. Keep an unconfirmed elevation in the quick category and identify the photo needed to improve it.

Use one street view for the whole elevation and one oblique view for the returns. Follow each shade to its ends. Stop it at a jamb and omit it where the bay is solid. A large hall needs a recognizable threshold and a single clear public entrance, even if the upper floors use repeating fins.

### Closely spaced apartments

Keep separate buildings as separate owners, even on a narrow block. Check the distance to the next wall before adding a side entrance. Test the view to both outer corners of the frontage as well as the center. A center ray alone can miss a nearby corner that blocks an entire wing. Preserve gaps and shared edges as surveyed. A partial party wall can have windows above the adjoining roof. Test the lowest glazing vertex against that roof on both sides. In a narrow passage use a shorter camera distance and check the rendered frame after orbit limits apply. At balcony bays, run each sliding door down to the deck. A solid sill behind the rail leaves no way out.

### Low buildings in front of a skyline

From a bay panorama, the floor bands of a tower can appear to belong to a lower block in front of it. Check individual footprints and sight lines before attributing a roof or façade to a specific model. Preserve separately mapped lower volumes. Use distant photos as neighborhood context unless the subject is clearly identifiable. Follow the actual waterfront perimeter. Even a short, angled return needs a finish. Test both ends of the railing, the depth at the inside corner and the view back toward the entrance from the bay.

### Buildings at a shoreline or tile seam

Keep one owner for a building that extends into a second tile. Test the farthest vertices in world coordinates after loading the neighboring tile. Verify that no roof is cut at the boundary and no duplicate slab appears. Check the land edge and the street view. A photo of another apartment on the same island can support an estimate but cannot verify a specific floor count. Look down each roof edge in the aerial view. Cap the short returns and the longer façade as one continuous rim. Keep trim below that rim so it cannot overlap the roof. Check the deck and rim on both sides of a tile seam.

## Shared street walls and changes of use

Check where the street changes character. Trace the panels, changes of use, party walls, piers and roofs as separate shapes. Compare a view along the street with a wider bay view that shows the relative heights of adjoining wings. A straight-on view can conceal a missing return or a support ending below its beam. Model an angled support as a solid tied into its pier and beam. Follow each brace to the member it carries and inspect the same corner from the other side.

The first BICSA pass made the gold and blue panels easy to spot but lost the dark edge beside the gold and the change to horizontal parking courses. Keep a dedicated oblique camera showing both façades. If palms or cars hide an entrance, mark the threshold, finishes and planting as estimates. Inset planters and check the outermost leaf against the lot at each detail level.

Compare the [BICSA references](../../../../models/skyline/bicsa68.sources.json) with the [bank and hotel](../../../../models/skyline/bicsa68.md). Check the actual mesh from the same approach at near, middle and far distances. Measure depths in the triangles when color alone could hide a flat wall.

## When a street model covers only the entrance

Use the [Hilton podium](../../../../models/frontages/hilton.json) as an example. The open photographs establish the lower façade, while the hotel point identifies a location. Neither gives an authoritative floor count. Leave the parent in **Unknown floors** and link its existing credit under **Quick · Partial frontage**. Include the original block change in history. Avoid placing a second building on the lot.

Compare the thickness of bright slab edges, dark panels and metal bands from across the street. Then check the return and depth of the shaded canopy at a walking angle. Inspect the final material in the viewer. Procedural windows can change a baked panel’s color. Verify the roofline in a wider shot and keep entrances hidden by palms or vehicles labeled as estimates. Test the 3D pick, its contributor record, photographs, survey link and original PR on the published build.

## Hotels with glazed links across a street

Check the [Decapolis example](../../../../models/skyline/decapolis.md). A panorama directly over a hotel can come from inside a garage. Compare the same approach from two outdoor camera positions. Look for the wall behind the glass, the gap between a service spine and a shorter corner bay, the roof edge and the width of the bridge braces. Model a curved louvered frontage only when several views support the return. Mark uncertain ownership and planting separately.

Check whether a mapped building is a crossing. Preserve the OSM parent ID and replace the solid ground extrusion. Probe the underside at several points, verify the open drive and trace the landing into the next detailed mesh at all three distances. Select the street camera from actual pavement and check for a viaduct overhead.

## Curved walls with a diagonal edge

On [Golden Tower](../../../../models/skyline/goldentower.md), the dark panel wraps farther around the rounded nose at the top than at the base. Compare a low approach with a wide view. Trace the line at multiple heights and end each slit against its own jamb. A straight color stripe on the glass loses the shadow. Give the skin a real underside above the lobby columns. Check the canopy from below.

Build a continuous strip where courses meet to avoid coincident caps. Probe a bright band and the slot below it at several positions around the corner on all three meshes. For a street view near a viaduct, check both the crown and the entrance in the production frame.

## Count stacks from more than one approach

At [Plaza Paitilla](../../../../models/skyline/plazapaitilla.md), two projecting wall ends on one block can look like separate towers. Follow the slabs around the corner, locate the other stack and compare the rooflines. Leave the dark returns visible between the wall ends. Confirm that a raised approach, railings and the dark plinth remain continuous across a change in the footprint. Check at least one view along the ramp and one across it.

For a [garage under glass](../../../../models/skyline/paitillanorte.md), trace the incline beside the gate. Match the number of ventilation courses and separate the sheltered columns from the glazing behind. Probe each recess in the exported scene, including the far version. Use a second street angle if a viaduct, ramp or terrain face hides the entrance. Preserve unknown floor counts even when the visual estimate is convincing.

## Buildings behind a second roof

Look at the [Santa Ana pair](../../../../STREETS.md#las-gemelas-1-and-costa-sur). Match the long slabs of Las Gemelas 1 to their end wall before deciding whether the roof in front belongs to the same parent. A view under the market shelter can confirm podium screens. Use clearer oblique views to judge upper openings. If a wet lens hides a return, record the uncertainty. Keep adjacent canopies and towers in their own footprints.

Use the elevated approach for Costa Sur's projecting fins. Check them again across the end windows from the sidewalk. Look down at the roof for coplanar trim. Stop fins just below a closed cap unless imagery supports a parapet. For a shared street block, scope each capture with `appliesTo`. A view can support more than one building only if its observation identifies both.

## Changing shopfronts and street markets

Use the [Avenida Central group](../../../../STREETS.md#commercial-rows-in-santa-ana) as a worked example. Compare the capture dates before choosing a finish. A newer painted wall may still have the same deep balcony or arch visible in an older photograph. Check a view looking back at the corner for rail returns, supporting brackets and the actual end of the slab. Move the camera across the sidewalk so a straight rail cannot pass for a curved one.

Trace the permanent wall behind street stalls. An umbrella or cart can hide a shutter. Give the sloping surround a return and check which way its lower edge runs. Keep unseen doors approximate. When multiple capture IDs resolve to identical reviewed image bytes, count that view once. Leave a building quick when the only evidence belongs to the district or its neighbor. Use the credit form’s `only` list to keep shared evidence updates separate from detailed geometry changes.

## Corners, stairs and opposite frontages

Compare the [west end of Calle 50](../../../../STREETS.md#western-calle-50) from both directions. Match a corner, driveway or roof step to the outline before placing a screen or canopy. A panorama may show two buildings on opposite sides of a junction. Verify which wall the feature belongs to. Follow it in a second view and check the order of openings from the sidewalk.

A mapped level count can describe a local peak. If a stair or a round corner rises over a lower roof, model the change in height and identify the estimate. Inspect the silhouette from above and the landing or arch from the road. Check that a nearby tower does not hide the target in the public camera.

## Side entrances and projecting screens

At [central Calle 50](../../../../STREETS.md#central-calle-50), compare the main approach with a view down each cross street. Use the turn of a roof edge, the change in window depth and the shared wall to locate each feature. Look above an awning for a small vent before extending it into a full gable. Compare both ends of a long ridge.

Give a projecting screen a shaded underside, side returns and real gaps between fins. Use an oblique street view and check the exported mesh through a gap and against a slat. For a diagonal panel or round canopy, test at multiple heights. A flat rectangle should fail those checks.

## What a side street can confirm

The [buildings east of Obarrio](../../../../STREETS.md#east-of-obarrio) show how to use a side view. A shop screen can end at a plain corner and start again on the next wall. Check both directions before wrapping it. Follow each short turn of a glazed office to keep a narrow return from becoming a solid pier.

When trees block an entrance, follow the side street and compare the railings, canopy supports and roof steps against the footprint. Model the parts you can identify and describe the limits on the source record. A nearby place name alone is insufficient to name an unnamed building.

## Twisted towers and corner projections

Use a [low view and a distant profile](../../../../models/skyline/ffbella.md#photographs) together. Follow a corner upward to check the direction of rotation. Count the narrow sections visible above the straight base. Match bearings before inferring a turn per floor. Record that turn and the split between shaft and podium as estimates unless tagged or measured.

When the underside of a corner forms a triangle above the previous floor, model the projection and its underside on each plate. Check that the steps survive the far export. Inspect a separate entrance view for where ledges stop, where glazing continues and how far back the doors sit. Keep sign locations distinct from any protected lettering. Preserve old tour links when changing the scene owner and check the new cameras in both engines.

## An open drive around a glass corner

[MultiBank 50](../../../../STREETS.md#edificio-multibank-50) has two walls that look different at the same height. A red beam frames an open front and turns into a broad side wall with a slot. Trace the whole turn on at least two views. Check below the canopy for daylight, columns and parking bays before filling the ground floor with glass.

Terminate perpendicular backing planes at their intersection. A hidden wall can otherwise cross the neighboring recess, filling a slot or leaving a tall dark line through the glass. Measure the side slot, the wall beside it and the opening below with separate ray probes. Check the facing street and the side drive from their own cameras.

### Check the underside and the uphill entry

At Edificio Medallón (w1311883203), divide the space below the eaves into the tagged floors before adding the hip. Walk around both visible corners in clay. A continuous slab should keep its underside through the turn. At the green Calidonia corner (w384109499), leave a deep shadow beneath the canopy without adding another level. Check the uphill storefront against the actual grade, and test the clearance of any raised passage. For diagonal walls, clear the snap precision before applying a tolerance smaller than the source grid. Count actual inset faces after baking. A successful export alone can hide lost recesses.

## Paitilla, San Francisco and Boca la Caja

Use a similar eye height, sidewalk distance and bearing before revising a height. A panorama beside a lot edge can put the virtual camera under a canopy. Mark that angle unusable and pick a comparable view across the road. A correct building outline can include the forecourt.

* **Check joints in clay.** Compare the two halves of a façade. On Alamar the sunroom projects ahead of the entrance wing. Deepen the return inside the surveyed lot and keep a warm neighboring block visually separate. At Saboga and El Emperador check a diagonal view for projecting balcony noses, deep soffits, narrow windows and uninterrupted stucco. Avoid a repeated glass grid on a solid tower.
* **Treat the shopping center as a landmark.** Test the corner silhouette, width of the glazed entry, vertical extent of the screen and roof ownership separately. Pacific Center needs a rounded upper return as well as its tagged dome. The upper slats at Multiplaza span most of the light wall above a recessed dark strip. Preserve the four mapped levels.
* **Verify scale at the curb.** A house can have an opening as wide as a shop in plan. On the Boca la Caja sample, make the doors narrow and separate raised-sill windows with solid jambs. Compare several neighboring houses, including an angled view. Preserve actual common walls and avoid extending details into the street.

Retain the matched before-and-after camera coordinates in the project. Keep working copies of those photos and renders out of Git. Identify the sample and unobserved areas in the contributor record.

## Compare the entrance before repeating the façade

For a detailed revision of an existing district ID, keep its current owner.
Use a paired camera register like `evidence/studies/cocomar.json`. Check
two or more credited captures per site, including an approach and a close
street view. Compare camera heading, pitch, year and neighbouring rooflines
before adjusting dimensions. Keep the observed sign separate from the mapped
name when they disagree. Flag an unanchored tower for follow-up.

1. Trace the silhouette of the shaded drive first. Compare the width of the
   clear opening, angled return and dark underside from a pedestrian view.
   Leave continuous drives open beneath suspended screens.
2. Build projecting blades, bowed slabs, screen seams, setback windows and
   planting only where the references support them. Check bright edges and
   deep shadows in an untextured view. Avoid the same glazed lobby under
   every tower.
3. Mark inferred heights explicitly. Check that the entire mesh stays on its
   own footprint and that tagged levels, upper parts and garage roofs survive.
   Copy the exact baked mesh into the editable study and verify its GLB.
4. Show the reviewer photos with paired renders. Correct the visible issues,
   repeat the same cameras, update the source register and credit the review.
   Count revisions separately from newly covered outlines.

### Confirm the entrance before assigning the tower

On a dense avenue, follow the road in both directions. Record an ordered
sequence through at least the previous and next entrances. Match the sign,
driveway edge, projecting floor and roof across several dated frames.
Street names, camera heading, the nearest OSM centroid and a similar
building name are weak evidence in isolation. A long lens can compress
two frontages into one. Check at pedestrian height and from above.

- Treat buildings under construction as dated observations. Store planned
  levels and height separately. Show only supported work, such as a low
  pavilion, a gate, open decks or temporary shelter.
- If only a point, parcel or road is available, give the estimate its own
  record. Label the actual OSM reference type, check adjacent outlines for
  overlap and exclude it from the building-footprint completion count.
- Look at the same camera angle before changing geometry. A screen must
  preserve the visible depth, gaps and light behind individual fins. Inspect
  a front view and a return. On a sloped sidewalk, verify shelter, headroom
  and curb at the uphill and downhill ends.
- Give the independent reviewer the credited reference and both views.
  Reframe cameras blocked by a neighbour. Do not move the neighbour to
  make a better picture. Record unresolved construction progress explicitly.
  See the [Cincuentenario drive](../../../../zones/panama-centro/C2/CINCUENTENARIO.md).

### Check the camera before changing the silhouette

1. Place the street camera on the approach shown in the capture. Use the road
   line and width to check its location. Intersect the eye with building and
   water polygons. A green strip alone cannot identify a shoreline.
2. Check the same front from an oblique angle and from above. If another
   building or a vehicle ramp blocks it, move the camera along the road.
   Preserve the obstruction. Keep the neighboring podium visible in one view.
3. Compare the dark and light areas before adjusting colors. Look for deep
   returns behind piers, balcony undersides, narrow vents beneath fascia,
   and projecting frames across several levels. Give an open portal a true
   soffit. Verify the lowest vertex on the raised part itself.
4. A stepped center can have very different walls on opposite streets.
   Identify the section being photographed. Inspect seam faces after snapping,
   especially where two returns meet or a roof ridge meets the eave. Keep the
   height source and mark uncertain vertical splits in the notes.
5. Compare the reference and render again at street level. Check that the
   gap under an overhang remains visible and that open belfries show sky.
   Use a matched group of original photos and paired renders for review.
   Record both the changes and anything that remains obscured.

### Check small public buildings at walking height

- Use a corner view and a second approach at pedestrian height. Match
  bearing, field of view and ground level before inferring height or width.
  If a nearby roof hides the subject, change the camera and inspect again.
- Compare roof steps, the top of each opening and the visible band of wall
  above it. Preserve tagged levels. At the Calidonia museum the round stair
  volume needs a projecting lip and a shadow above its lower wings. At El
  Costo the upper wall must remain visible above the red stripe.
- Check the underside and returns of a marquee. A colored strip on the
  wall cannot cast a shadow over an entrance. Use an oblique camera and a
  clay view to confirm the projection in front of piers or railings.
- Test an entrance canopy at head height across its entire length. Record
  clearance in the model, without claiming surveyed accessibility. Split
  the screen, roof, rail and access route. Keep station stairs and tunnels
  provisional unless documented.
- Compare capture dates before combining details. An older yard, a newer
  shop and a screened doorway imply different levels of confidence. Note
  the obstructed view and avoid guessing current tenants or lettering.

For a circular rail or medallion, triangulate each end cap explicitly.
The street mesh reader handles only triangles and quads. Check both the
Blender face count and the streamed triangle count in the local viewer.

### Check the pavement before changing the facade

- In Bella Vista the curb can be over two metres below the fitted centre
  of a single shopping block. Inspect a corner from both directions and
  compare the **ground at the door** to the model datum. A continuous light
  strip under the glass can be a foundation error. Carry the rear glass
  down to grade, separate pier bases and check that the shaded walk stays
  open. Check platform returns and the midpoint of each station opening.
- On a courtyard roof, put the ridge on the occupied wings. A single
  straight ridge through an inner void can lower the highest point. Test
  the exported peak, the clear hole and the roof colour.
- When the mapped lot has two levels but the photos show a much taller
  glass volume, check the adjacent lots and use multiple camera bearings.
  Keep the tagged base. If the upper mass can be placed, record a separate
  visual estimate with its own peak, no inferred floor count and the same
  owner. Keep uncertain associations visible in the register and in the PR.
- Compare a front and a diagonal image for crown projection, glass folds,
  deep side recesses, canopy returns and small pointed parapet caps. Send
  the matching street renders with the evidence to review. After revisions
  repeat the original angles. A map-valid camera can still be hidden behind
  a taller neighbor.

### Check for repeated captures before review

Compare the image digests as well as the platform IDs before counting
independent views. Two different image IDs can resolve to the same bytes.
Retain just one verified record if the camera and creator agree. When
creator credits conflict, exclude both from the release pending source
confirmation. Check that every individual study still has at least two
distinct photos, then rerun the contributor map tests.

### Follow a pedestrian through the whole junction

- At an elevated crossing, read the deck, stairs, side branches, canopy and receiving doorway as one route. Mark the branch points on the plan before fitting a roof. Leave an opening in the parapet and omit curled ribs at the stair mouths.
- Preserve the rhythm of the visible supports. Use two curved metal edges with open gaps for a grille. A flat dark stripe hides the opening from a sidewalk camera. Check the arch from a second oblique view.
- Clip each round landing to the first riser. Keep the supporting pier and fascia thin enough to see the underside. Read the shadow of a raised tree bed from the curb and match the visible soil before adding shrubs.
- Probe the exported near, middle and distant triangles along the walk and across the roadway. Check both sides of polygons for protruding beams. A distance mesh can close a stair even when the full model is open. Label heights and clearances as model estimates.

### Walk the park at eye level

- Match the camera distance before changing proportions. Pair the wide park photo with a second image of the same entrance at eye level. Compare the thickness of the arch, where the roof projects beyond the supports, and where the paving reaches the doors.
- Keep individually mapped trees separate from estimated planting. Compare coverage above a path and the gaps in the street fence. Group branches and crowns unevenly. Preserve open lawns and crossing points. A park-wide photo can guide equipment style without locating a specific playground.
- Trace connecting paths through landings, gates and court fences. Probe both sides of the triangles at every viewing distance. A continuous floor can still have a railing across its center. Check that the slim tree or lamp defining the skyline survives the distant model.
- Record dated evidence for active water, court type and signage. Keep sculptures, access restrictions and uncertain equipment explicit. [Parque Omar](../../../../models/skyline/omar.md) has examples and reproducible tests.

### Compare both levels of an interchange

- Pair an upper view in each direction with lower views from every through road. Check the solid barrier beneath the mesh, the water horizon, spacing of divider posts and the point where each fork opens. Leave advertising panels unlettered.
- Fit the support rows to the actual crossing angle. Trace the edges of each road below and preserve room on both sides. Compare the cap, shafts and underside beams in a view looking across the crossing. A single row of aligned columns can look like a wall when viewed along its axis.
- Test several lines of travel through each approach, including shoulders and joins. Use the same terrain cuts as the running application. Sample the actual three distance meshes for pitch changes, projecting rails, or a gap under a beam. [Atlapa](../../../../models/skyline/atlapa.md) includes the measurements and tests.

### Calibrate a large hall and its approach

- Match two camera positions and straighten panoramic views before judging a span. A curved edge in a panorama may be straight in both perspective views. Compare the exposed upper wall to repeated known-width bays. Preserve the tagged storeys and document any visual height estimate separately.
- Check the actual web material in daylight. Material slot zero adds synthetic glazing to walls in district batches. Use a separate opaque slot on painted concrete, blank upper walls, fins and soffits. Verify a street and aerial view with the shader enabled.
- Probe the exported polygons at the middle and both sides of each vehicle passage. Sample terrain separately for each island, and keep the gaps between separate roofs visible. In a second pass inspect the underside of the truss, continuous contact with the ground and the open approaches.

### Review a paired bridge and its sidewalks

- Trace the road and sidewalk axes separately through both landings. Check for an intermediate path arriving from the shore. Leave a real opening through the balustrade at that junction. Run surface probes at the center and on both sides of every travel line, including every branch and the outer lanes. Check near, medium and far meshes.
- Match a forward view and a perpendicular view when setting railing heights. Verify the concrete plinth, repeated openings, grouped piers and the outer cap from the sidewalk. The central barriers must remain visible from the lane center. Preserve the gap between separate decks.
- Check planting against several views and retain the mapped trees. Keep prominent palm silhouettes in the distant mesh. Use hedges where the photos show continuous low beds. Compare the park approach and the skyline on both sides. Reject frames displaced along the road when using them to locate details.

### Check relief on the finished tile

- Verify both full heights and the podium from the actual street, including the adjacent massing. Walk laterally when a closer tower hides the building. Confirm the camera still sees the top and base in the aerial view.
- A count of balcony faces can pass when the core extrusion covers every balcony. Section the center at a typical floor, set the solid wall behind the glass and look for visible slab returns and shadow depth in an oblique view. Repeat at the level where an adjoining wing stops.
- Match the photo position and vertical field of view before changing the geometry. Use two corners to check shadow gaps between projecting entry blades, the return of a screen and the open depth behind driveway piers.

### Distinguish a guardrail from a parapet

- Check that a recess remains visible through an open guard against the light. Use thin rails with upright posts where the photo supports them. Give the projecting slab a readable underside and avoid coincident caps between adjacent levels.
- On a low shopping row, separate the roof material from the shutter paint. Check one level street view and an oblique view. Review the color of the closed doors, the shadow below the lip and the rhythm of the piers before adding sign detail.

### Check the wall on each side of a setback

- When an interchange hides the lower levels, compare the building from the height of the reference camera and from the sidewalk. Keep the mapped levels unless newer approved measurements correct them.
- Follow every visible turn of a shopping gallery. Separate the deck from recessed glazing and give the projection a visible underside. A bow needs an oblique camera. A front view alone can hide the curve.
- On sloping ground, sample the storefront and the road separately. Keep the resulting landscape strip clear of the road, other buildings and pedestrian access. Label inferred slopes in the photo record.

### Rebuild a mall whose old study is on hold

- Start with current OSM outlines and new, individually licensed photos. Keep the held sources and geometry quarantined. Count only active releases as existing owners. Verify the actual renderer and the credit ledger use the same rule.
- Trace every wing. Count levels independently on each volume and leave the wall between adjacent wings free of entrances. Check for a parking deck at street level before adding windows. Review the main entrance, an end view and a wider view across the wings.
- Check a street camera below the steepest edge of a pad. Sample terrain with the released site list. Historical records available to an authoring tool may contain a platform that is absent from the viewer. Check the bottom of every building on the affected slope and test the JSON terrain output in isolation.

### Read an apartment frontage from the roof down

- Count bays across the approach view. Check the upper edge from one side to distinguish a curved parapet from a vaulted roof. Keep parapet relief within the measured height and interrupt the roofline only where the photo supports it.
- Keep broad wall returns visible beside an inset balcony stack. For grouped dark bays, check the number of light piers and the width of the dark area from across the street. Separate open guards from solid aprons.
- Compare the width of the solid side walls with the central gallery. If the side openings look like more balcony bays, narrow the windows first. Check the shadow line below the roof before changing its height.

### Check the church from below the hill

- Test a vault from the street as well as from above. If a dark end disappears and only thin mullions remain, inspect the winding of the curved rim, end screen and underside independently. Verify the projected face area from the approach using single-sided materials.
- Separate the height of a porch from its tower. Match the entrance shadow, canopy thickness and column spacing before refining the upper opening.
- Estimate the ratio of opaque wall to opening on a school facade. A narrow row of high windows across a white wall should still read as a mostly white wall in the distant view. Verify both corners at pedestrian height.

### Check long shared edges before adding high-rise detail

- Count shafts and decks by their distinct part IDs. Measure any remaining roof attributed to the parent. A centimetre-wide gap can run the length of a block and become a full-height wall if the outline inherits the maximum level count.
- Compare approach views with the upper part of the panorama. Keep the solid-to-open ratio of parking levels, not just their floor count. Follow the band across chamfered corners and check for heavy posts that break it.
- Trace the line of sight before assigning a curved balcony to a specific tower. Where a neighboring wing hides the subject, record a group estimate and leave individual verification open. Keep the height and plan from the map.

### Check the depth behind screens

- Use both approaches to distinguish a perforated wall from its solid ends. Look for daylight between parking slabs and rails. Set the shaded wall back from the outer edge before adding uprights.
- Compare adjacent panels from a grazing angle. A flat checkerboard needs small joints and little depth change. Reserve deep shadow for the opening below it. Match porch eaves against the height of the upper windows.
- Keep the origin of the wall fixed when dividing a facade into bays. Check the final mesh extents against the mapped plan, including caps, not only the first row of vertices. A stray face can obscure the sky in a street view.

### Check a station as a route

- Overlay the local road and rail lines before placing piers. Check free space from both track centerlines to the inner wall. A station with an open ground floor can still close a rail line with an end wall.
- Render along the track and across the street. Check for daylight between the station screen and roof. Use the road below as a second reference for the height and thickness of the platform.
- For a detached pair of stores, match each entrance to its own outer ring. Verify one feature ID and one contribution, even when the same relation occurs twice in a source tile. A long shadow below a bright screen is often a parking level, not a second glazed storefront.

### Check curves in plan and at the guard rail

- Find the surveyed valley between adjacent bows first. Smooth each side from inside the mapped edge, then repeat the same curve on the slab and railing. Keep the vertical service screens distinct from the glazing.
- Compare the depth of the parking aisle against the open space behind each column. If a retaining wall is separate from the building, preserve its setback for a separate street feature.
- Read the order of painted shop bays looking toward the wall. Exterior polygon winding can reverse that order on the render. A corner color should continue onto its own return, not restart the entire sequence.

### Keep the entrance and the upper storey distinct

- Follow the visible edge of an awning through every opening. On a two-level facade, a dark line painted across the glazing can leave the false impression of a full-height arch. Recess the lower openings under a real canopy and give its underside a contrasting material.
- Keep repeated shop eaves inside the measured outline. Check them from an oblique viewpoint and separate adjoining trim sections to prevent duplicate end faces.
- Use a corner view to separate a parish gate, a courtyard and the sanctuary roof. Record the limits of the photograph when the gate hides the wall behind it.

### Keep a tower separate from the short parts at its base

- A podium may be the only part with a recorded level count. Inspect the upper shaft in at least two views. Preserve the low part and its tags, and label a separate shaft height as estimated if no measurement exists. Test both heights after baking.
- Check the depth and color order of a service entrance under its canopy in an oblique view. Use a second shot to distinguish a dark door from the shadow of the eave.
- At a small bell tower, check whether sky shows through the openings before adding glazing. Build the inner returns and verify the silhouette from opposite sides.

### Check a street from the eye height of a pedestrian

- Align the camera with the photographed approach. At a divided road, verify traffic direction before inferring a missing center line. Do not put a yellow separator on a one-way carriageway to match an adjacent street.
- Check both ends of a crossing on sloped ground. A ramp should meet the running surface without a ledge. Inspect the pavement and painted lines at oblique angles and turn ninety degrees to check spacing under bridges.
- Verify the seat projects beyond the shelter back. Use several crowns and scale them to the clear width along the verge. Preserve space through a driveway and across a junction. Keep surveyed fixtures separate from estimated planting.

### Check an elevated crossing beyond the bridge tag

- Follow the centerline onto both approach roads. An OpenStreetMap bridge tag often ends before the rise is complete. Measure changes in the rise relative to the neighboring ground. Match both mouths before judging the midspan.
- In a separate oblique view, check the underside, piers, walking routes, and the height of connecting landings. Keep a bus shelter, a train station, a road deck and a pedestrian deck separate. Flag estimated gradients and never claim a surveyed clearance.
- For the San Miguelito interchange, apply the local approach profiles in `src/miguelito.js` to the street layer. The raw source tags remain unchanged. Recheck the profile regression and inspect the shared nodes when changing the extract.

### Walk a covered bridge in both directions

- Inspect more than one approach in dated street imagery. Identify whether the access is a single stair or two ramps that double back through an intermediate landing. Follow the entire mapped path and distribute the rise over its legs. Check that both halves meet and that the canopy turns with them.
- Walk around the end of a retaining wall. Check the direction of the ground slope, the height of the parking apron, and the driveway cut. A rail must end before the access.
- Draw all layers sharing the tile against the same uneven test ground. If the total exceeds the budget, measure the pavement in both axes. Preserve the fixture positions and the existing triangle cap. Refresh every affected credit record after changing the shared renderer.

### Inspect the far side of a raised approach

- A grassy shoulder or the top of a rail can hide the deck. Check a second route below the crossing and a side view. Look for the fascia, number of distinct decks, open space and retaining walls. Do not use a tree canopy to estimate road height.
- Check gradients on the complete adjoining centerline. At the point where one streamed tile ends and another begins, load both orders. Verify the road top at each joint, the toe on the original terrain, marking heights, and clearance at the crossing. Compare with the raw terrain profile and record remaining estimates.
- In the western layer use the regression in `scripts/north_streets.test.js` and the views in C3. Keep the source bridge tags intact when the approach continues on an adjacent way.

### S1 · Amelia Denis de Icaza

Pair a low corner photograph with a second approach before choosing which way a gallery turns. Frame the ground, curb and building base together in the render. A white warehouse with a couple of doors needs large solid walls. A continuous glass ribbon would suggest a different use. Check sloped crossings in absolute elevation. Trace each return and landing separately. From below, make sure the station has an underside and its posts meet the slab. Compare every contact sheet with a second reviewer and record the changes before publishing.
