---
name: map-open-pty
description: Map or review a Panamá neighborhood, street, landmark, terrain feature or evidence report in Rolilink/open-pty. Use when taking a barrio issue, checking open data or imagery, building a Blender scene, correcting flat façades and balcony relief, or preparing a linked mapping PR with source records and visual checks.
---

# Map a piece of Open PTY

Start at the repository root. Read [AGENTS.md](../../../AGENTS.md),
[CONTRIBUTING.md](../../../CONTRIBUTING.md) and the relevant entries in
[SOURCES.md](../../../SOURCES.md) and [QUEUE.md](../../../QUEUE.md).
Respect pause markers, worktree ownership, open-licence requirements and the
existing review process. Only publish or post a claim with authorization.

Read [the project strategy](../../../STRATEGY.md) and the task in the [area guide](../../../zones/). Use [priorities.json](../../../zones/priorities.json) to select a starting route by package ID. `full` calls for individual buildings, `mixed` follows the priority boundary described in the guide and `local` uses verified neighborhood patterns for ordinary buildings. These are goals. Check the actual pass in the contributor register.

## Read the neighborhood research

Use [the location list](../../../research/field/locations.csv) and the [district plans](../../../research/field/) to find the issue and the source IDs. Open the district's visual review, affected objects, neighboring blocks, crossing checks and height profiles. Keep unlocated rows unplaced. A second spelling or a nearby camera is a request for review. Check image dates, attribution, clearance and independent viewpoints before making a geometry claim. Review the [evidence workflow](../../../research/field/WORKFLOW.md). Distinguish street-level findings, map tags, estimates and unknown details in the handoff.

## Choose the amount of detail

**Canal first.** The Panama Canal, both approaches to Puente de las Américas
and Puente Centenario, Ciudad del Saber and Amador (Calzada de Amador,
Causeway or Cosway) have the highest priority. Apply the same building-by-building
standard to Panamá Centro, Casco Antiguo, San Francisco, Coco del Mar,
Costa del Este, Santa María, Paitilla and Calidonia. The priority follows the
physical place across administrative lines. Check both sides at a seam.
These are targets for new work. An existing quick pass still counts as quick.

- **Account for every structure.** Match each footprint and part to a model or
  a specific unresolved question. Check for missing roofs against independent
  evidence. Include work sites, kiosks, offices, workshops, service buildings,
  parking, annexes and homes. Resolve the silhouette, podium, shared walls,
  recesses, roof equipment, shading and street-facing entrances individually.
  Check the threshold, setback, lobby or storefront, canopy, garage, ramp,
  steps, handrails, service access and the uninterrupted path past the door.
- **Walk both sides of each block.** Check street and sidewalk materials,
  curbs, drainage, crossings, signs, bus stops, lane edges and pedestrian
  signals. Keep the pedestrian sections of Avenida Central (La Peatonal)
  walkable. Use the mapped access rules, retain storefronts, service windows
  and intersections, and keep through traffic off pedestrian-only segments.
  Check parks and waterfronts for grass edges, planted beds, tree form,
  furniture, lighting, path materials, slopes and edges against water.
- **Read water and terrain separately.** Use public geometry to trace channels,
  islands, causeways, lock walls, gate outlines, bridge decks and public edges.
  Keep each water reach separate from the bank, road and deck. Use the local
  height profile to find discontinuities. A sampled surface cannot establish
  the water level, pier depth, headroom or exact foundation height.
- **For other areas**, identify the local landmarks and model them individually.
  Characterize each ordinary building group with several dated views from
  different blocks. Record recurring setbacks, proportions, shade, drainage,
  fencing, materials, vegetation and roof types. Build a small interchangeable
  set per area, with stable variation and a check for repeated neighbors.
  Keep malls, high-rises, distinctive public spaces and infrastructure individual.
- **Every Metro entrance is a detailed task** anywhere in the city.
  Follow [the Metro epic](https://github.com/Rolilink/open-pty/issues/1575).
  Preserve a stable entrance ID through the sidewalk, crossing, stairs,
  step-free route, concourse and platform. Keep uncertain gaps open.
- **If the remaining budget cannot cover an area**, use its observed local
  patterns for a provisional pass. Respect all holds. Mark approximate
  assets quick, separate visual estimates from evidence and file a linked
  follow-up with block and feature IDs, missing views and acceptance checks.
  Do not mark an entire locality complete after a partial pass.

### Test a continuous route

Keep a lightweight distant silhouette while the closer mesh loads. Stream
bounded cells around the camera, prefetch upcoming cells and give a loaded
cell time to remain visible when the camera turns. Keep shared materials
and instances reusable. Preserve detailed geometry at walking distance.
Check exports in the target viewer. Measure the same route before and after
a change, including a cold start, an uphill walk, a rapid turn, a return trip
and a bridge or waterfront crossing. Report median and slow-frame times,
peak retained memory, load stalls, missing tiles, sudden detail changes
and visible seams. Document hardware and settings. A speedup that hides
landmarks, drops the ground or removes entrances fails the visual check.

## Choose a handoff

Use the [zone folders](../../../zones/) for the current images, film,
camera and issue. Confirm the source revision before opening any images.
For a small budget, take one evidence check, one camera comparison or
one test. A modeling task requires a separate source review. Follow
[worker guidance](references/workers.md) for budgets, optional model
selection, dry runs and compact briefs. Return the issue number, exact
feature IDs, evidence, changes, checks and gaps. Remove local proof images
after the PR attachment is verified. Published galleries belong in the
[Pages output](../../../site/README.md), outside the source branch.

Include **every mapped building** in a coverage pass, including one-storey
shops, houses, outbuildings, open roofs and footprints without floor counts.
Compare against distinct city anchors. Explain aliases, parts, held evidence,
existing models and omissions. Store missing counts as null. Label any
estimated height and separate asset coverage from visual fidelity.

### Choose a treatment before generating geometry

1. Treat **shopping malls as landmarks**. Give each mall, other landmark and
   high-rise its own footprint, profile, reference notes and editable geometry.
   Preserve earlier authored work. Keep an individual review item open if the
   evidence is insufficient. Check the street arrival and a second side, roof
   parts, garage screens, podium contacts and adjacent towers. A plaza roof,
   supermarket annex and office shaft can have different owners.
2. Use procedural variation only on ordinary buildings. First compare several
   cleared street photos from different positions in the same area. Record
   what recurs, what varies and what the photos cannot show. Mix compatible
   roof forms, colors, window depth, shade and entrances within that sample.
   Keep a deterministic seed per footprint. Respect tags and party walls.
   Never copy imagery into a texture or assign a nearby photo to an unobserved
   house. Check for repetitive neighbors and open courtyards from above.
3. Trace **elevated roads and crossings** through the approach, ramp, deck and
   exit. Check the way IDs, layers, barriers, openings, pier locations and
   clearance from a side view and from the road below. Keep underpasses open.
   Distinguish elevated pavement, roof parts, footbridges and terrain grade.
   Mark estimated clearances as illustrative.
4. Audit **parks and public spaces** as places with entrances, paths, planting,
   shade, seating, play or sports areas and connections across roads. Match
   paths to the terrain and preserve water edges. Only add a fountain where a
   cleared source establishes one. A drinking-water tap is a different feature.
   Use original or separately cleared surfaces for grass, pavement and details.
5. Check a street-level view and an aerial view for each treatment. Compare the
   difficult cases with the exact source views, obtain the independent group
   review and add the resulting lesson to the guide. Record quick and detailed
   passes separately on the contributor map.

## 1. Pick a small, verifiable change

- Start in the [city directory](../../../research/). Follow zone → corregimiento → barrio or locality. Under Juan Díaz, choose a locality before a barrio. Keep the survey key and exact issue number. Check the package views in the [plan](../../../NEIGHBORHOODS.md).
  Read its comments and linked PRs. Claim one building, one path between
  named endpoints or one evidence check. Mention adjacent packages at seams.
- Check the physical feature against the pinned boundary. Confirm independent evidence for a barrio name before assigning it. Record an unlocated name as unresolved. Use one record per shared feature across the seam.
- Inspect `inspections.json` for the starting coordinates, tiles, ways and
  height counts. Open `/#C1`, `/#C1-1` and `/#C1-2` in the local viewer,
  replacing C1 with the selected ID. These are samples. Navigate to the
  actual feature and record its coordinates and viewing direction.
- Match node, way or relation IDs and versions against the pinned extract,
  tile data, `models/native.json`, `models/held.json` and the release
  catalogue. Reuse a shared edge once. A hold blocks reuse of the affected
  geometry or reference until independently resolved.
- For an evidence-only task, use the report below. Stop there if the issue
  only asks for research. Never fill an evidence gap with invented detail.

Run [automatic discovery](../../../MAPILLARY.md#automatic-discovery) once
per block or point. Only the harness searches OpenStreetMap, Wikimedia
Commons and Mapillary. Give workers the resulting site brief. Review
the returned records directly. If evidence is missing, hold the claim.
Never start a manual search or add a different provider.

## 2. Clear each input before using it

Apply these rules to visual research as well as tracing, textures, imports
and distribution. Inspect the original terms and rights holder for the
exact file or dataset version. Record the grant before inspecting imagery.
Public access, a nearby capture or a search result is insufficient.

| Input | Decision and obligations |
| --- | --- |
| OSM features and the pinned Panama PBF | Use the dated [source register](../../../SOURCES.md) and verify the digest. Credit [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) on outputs. Keep public derivative databases under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) with the database or qualifying changes available. Check linked photos separately. |
| Public domain or [CC0](https://creativecommons.org/publicdomain/zero/1.0/) | Prefer these where documented. Preserve evidence of the dedication or public-domain basis, creator and version. Never label public domain as CC0 without that grant. |
| [CC BY](https://creativecommons.org/licenses/by/4.0/) and [CC BY-SA](https://creativecommons.org/licenses/by-sa/4.0/) | Verify the actual version. Credit the author, title, original URL, licence and changes. Preserve required notices. Check compatibility and apply the required share-alike terms when sharing adaptations. Record facts separately from adapted material. |
| Wikimedia Commons | Open the individual file record and its provenance. Check authorship and any third-party review. Pin the page revision **and** file version or digest. A category or article licence cannot clear a photo. |
| Mapillary | Follow the [coverage guide](../../../MAPILLARY.md) and [image terms](https://help.mapillary.com/hc/en-us/articles/115001770409-CC-BY-SA-license-for-open-data). Verify the exact frame, contributor, link, date, applicable terms and use. Then confirm the subject and angle. Coverage points and API failures leave visibility unknown. For scene evidence prefer a separately verified Commons copy with its own grant and attribution. |
| Elevation and land cover | Use only the cleared [Copernicus GLO-30 tiles and ESA WorldCover 2021 v200](../../../SOURCES.md). Keep dataset notices, resolution, datum and processing history with outputs. Recheck other releases separately. |
| Earlier scene or source on hold | You can still check a fresh OSM revision. Do not use the held file or its unresolved references. Coordinate a clean replacement with maintainers, retaining the old credits and regression checks. See the [Yacht Club replacement](../../../SOURCES.md#replacing-the-held-tower). |
| Unknown, incompatible, proprietary, noncommercial (NC) or no-derivatives (ND) terms | Exclude from research and production. This includes Google Maps, Earth and Street View, unlicensed photos, screenshots from commercial maps and assets without a verified open grant. |

If the uploader's rights, licence, version, compatibility or attribution are
unresolved, record the gap and look for another input. Keep credentials,
reference images, API payloads, caches and test captures out of commits. Never upload
reference media as PR proof. Follow the [contribution terms](../../../CONTRIBUTING.md#your-own-work) for your
original work. Record its open licence and scope separately.
Use the [project license table](../../../LICENSING.md) to select the default for each layer.
Preserve existing grants, including CC0 dedications. Keep held material out of releases.

## 3. Write a reproducible evidence report

Use this format in an issue comment or model notes. Omit private data.

```text
Package / street endpoints / tile / OSM IDs and versions
Source title / creator / permanent URL / capture or data date / revision or digest
Licence and version / terms URL / attribution / changes / share-alike obligations
Observed features / viewing coordinates and direction / evidence for each claim
Tagged or published dimensions / estimates and method / missing views / uncertainty
Suggested change / existing scene or hold / checks performed
```

Example from [Bay View](../../../models/skyline/bayview.md) in C1. The
[OSM wing](https://www.openstreetmap.org/way/1310777929/history/2)
records 24 levels. At an assumed 3.2 m per level, 76.8 m is an estimate.
The oval roof's extra relief is a separate visual estimate. Keep the
tagged levels, conversion and uncertainty visible in the notes.

For a scene, follow the [working register](../../../models/skyline/bayview.sources.json).
Use a JSON array with one entry per distinct URL. Supply `title`, `creator`,
`url`, `date` (YYYY-MM-DD), `license`, `licenseUrl`, `attribution`,
`modifications`, `shareAlike` and `verified`. Set `verified` true only
after manual review. Pin each OSM feature with `/history/<version>`. For
Commons use the page's `oldid` and record the exact file version or digest.
Check these pins yourself. The validator also accepts some unpinned URLs.
Register every site source and each replaced footprint.

[The checker](../../../scripts/check_sources.mjs) accepts specific OSM and
Geofabrik URLs, Commons records and pinned Wikipedia text revisions under
its supported terms. A direct Mapillary URL, a general public-domain claim
or another provider needs a separate rule and terms review before it can
enter a scene register. Keep that input out of the model pending review.
A successful check validates structure only.

## 4. Build the smallest affected area

For a tower or landmark, read the [façade review](references/facade-review.md)
before choosing the geometry. Keep the observed silhouette, podium steps
and changes in depth in the brief. For generated district coverage, follow
[the site ledger](../../../CENTRO.md) and clearly label the scope of review.

1. Work from a clean branch or worktree. Follow the nearest approved site's
   generator and [rebuild example](../../../models/skyline/maranon.md).
   Use metres and the [project grid](../../../GUIDE.md#rebuild-the-geography).
   Preserve footprints, holes and shared tile boundaries.
2. Sample existing terrain. Record estimated ground, water levels, roadway
   grades, bridge deck elevations and building heights independently. Treat
   the DEM as a surface model. Check for roof returns and shoreline spikes.
3. For a landmark supply named, editable Blender geometry, its Python
   generator, a self-contained GLB, notes and a sibling `<id>.sources.json`.
   Update `models/native.json` and placement data. Remove duplicate massing
   only for replaced footprints. Preserve other sites and frozen files.
4. Rebuild only changed sites. Use an environment with Blender's Python
   module and the generator's dependencies. The example below uses the
   versions tested for Bay View. From the repository root, install the
   Node dependencies with `npm ci` if needed. For a fresh Python environment
   with [uv](https://docs.astral.sh/uv/), run

```sh
uv venv --python 3.13 .venv-blender
uv pip install --python .venv-blender/bin/python bpy==5.3.1 shapely==2.1.2
```

These commands use macOS or Linux paths. Keep the environment outside
commits. In a linked production checkout, set `OPEN_PTY_PAUSE` to the
shared pause file as well. Substitute **your** generator path and site ID.
The generator writes the scene and export. Run it only after manual source
review and before the structural check, which needs the generated files.

```sh
.venv-blender/bin/python -B models/skyline/bayview.py
node scripts/check_sources.mjs
.venv-blender/bin/python -B scripts/check_blender.py bayview
.venv-blender/bin/python -B scripts/native_lod.py --only bayview
npm test
npm run build
```

### Split the work once

[Choose tools by task](references/workers.md#choose-tools-by-task). Before
running two or more workers on one computer, set up the
[shared lock and file ownership](references/build-review-loop.md#run-several-workers-on-one-computer).
Use scripts for repeatable checks. Use a midrange reviewer for evidence
and reserve high effort for landmarks, render direction and independent
visual review. A person can fill any role. No model provider, local
accelerator or parallel workers are required for a block brief.

For a block with an existing audit, prepare a shared brief with the
[discovery command](../../../MAPILLARY.md#automatic-discovery). Use
`--near` for new sites. Review the full list of unmatched footprints.
Give each short-lived worker the issue, one target, verified references,
allowed files, a check and a stopping point. Keep one owner for shared
registries. Workers return changed paths, checks and estimates or a
specific missing fact, then exit. Only the coordinator keeps context,
reviews the combined result and requests a bounded correction if needed.

Use arithmetic or a script for a known transformation. For a localized
edit to a cleared generator, start with a [single function](references/workers.md#keep-modeling-briefs-small).
Run `python3 scripts/map_harness.py focus --block basilica --only central34 --part roof`
with the actual block, ID and function. Include the requested change and
only the relevant verified constraints. Keep full files, raw logs and
references with the coordinator. Supply a missing dependency on request.
Allow one correction limited to the failed fields. Escalate unresolved
geometry or evidence questions to the appropriate reviewer.

For [Codex workers](references/workers.md#optional-codex-workers),
preview `python3 scripts/map_worker.py` with the job and scope. Add
`--run` for a single turn. Use low effort for evidence, a routine
generator change or visual triage. Use medium effort only to fix a
specific failure. Reuse matching answers and check them independently.
Never auto-apply a candidate or delegate approval.

Run `python3 scripts/map_harness.py quick basilica` while iterating on
that block. Substitute a test prefix for your block. This runs the source
gate and matching `<block>.test.js` and `<block>_*.test.js` files. A
missing match stops the check. Run the failed command directly for full
output. On the final tree, `python3 scripts/map_harness.py release` runs
the source gate, `npm test` and `npm run build` once. Use it in place of
those three separate commands. Source audits, Blender, visual checks,
engine checks and independent reviews still apply. Recheck a changed tree.

### Credit the work before opening the PR

For work in the [street survey](https://rolilink.github.io/open-pty/contributors/survey.html), check the exact OSM parent ID and version. An unknown floor count can already have a model. Link to its existing record and improve that owner. Keep visual estimates separate from mapped levels. Check the same ID in the generated survey and credit map, then include the links and renders in the PR.

For each new street model, add the OSM key, name and overhead camera ID to [the street camera index](../../../models/street_views.json). Test the three links from its contributor record. Run `npm run godot` and verify the exported project with the same view positions. The [record guide](../../../credits/README.md#link-the-three-street-views) explains the naming convention.

- Follow the [recording guide](../../../credits/README.md). Run `npm run credits -- status`. Every changed scene, generated district mesh and survey tile needs a contribution record in the same PR.
- Distinguish a quick generated pass from detailed site work. Group only features with the same public contributor, issue, detail and agents. Preserve the author of prior work. List every agent's tool, model, role, scope and open-weight status. Do not infer a model from the name of its client or silently omit an assistant used for research or review.
- Link the actual photos used through the registered open references. Record digests, creator, credit, terms and changes. Run `python3 scripts/credit_pictures.py` for new approved Commons references and check the original links and gallery. Do not add raw evidence files.
- Run `npm run credits -- record .cache/entry.json` for each group. Then run `npm run credits`, include the change file in the PR and link the contributor map at the feature ID. For a Pages preview, check the signed-out record on desktop and phone with `npm run check:credits`.

## 5. Check the result and link it back

For a reported flat façade, compare the same oblique camera before and
after. Use the [untextured detail check](references/facade-review.md#proof-and-acceptance)
to see the slab underside, return faces or recess behind glazing. A change
in color or triangle count alone cannot close a relief complaint.
Verify each affected building and name any elevation the evidence misses.

For a new feature, add an overview and two distinct `street-` rows in
[the viewer](../../../src/main.js) using unique IDs and labels. Follow
`C1-bayview` and `street-bayview` in `avenueViews`. The row order is ID,
label, target X and Z in metres, distance, bearing, pitch in degrees and
an optional overview target elevation. Check the angle in the viewer.
Register the street IDs in `atPavement` and ensure their labels enter
`pavementViews`. The generic street height is 4 m above terrain. Measure
the camera relative to the actual pavement, particularly on bridges.
Reuse existing views if they show the change clearly.

After a build, start `npm run preview -- --port 4178 --strictPort`.
With Chrome installed, capture selected IDs from another terminal,
for example `node scripts/inspect.mjs C1-bayview street-bayview`.
Inspect the local files in `.cache/inspection/`.

- Test the changed streets, terrain seams and shared boundaries in both
  directions. Check near, middle and far silhouettes, dimensions, ground
  contact, clipping, missing geometry, duplicate decks and transfer size.
  Add a regression test tied to the feature. For engine changes run the
  [Godot parity checks](../../../GUIDE.md#threejs-and-godot).
- Capture the actual changed area on desktop and phone-size views. Distinguish
  emulation from a physical device. Include an overview, two street viewpoints
  and landmark detail. Record locations, bearings and blind spots. Attach
  credited renders or a short tour to the PR and verify signed-out access.
- Use the [PR template](../../../.github/pull_request_template.md). Reference
  the barrio or locality **issue number**, record limits and leave the issue open for
  remaining work. Report generated, modeled, reviewed and published stages
  separately. Maintainers handle final provenance and visual reviews.

## 6. Review every completed group

Run the [build and review loop](references/build-review-loop.md) for each
group of buildings or streets: evidence for every side, your own check, a
fresh reviewer, corrections, and another fresh reviewer after a reject. Run
its [join check](references/build-review-loop.md#join-check) in the full map
wherever a scene meets a street, a driveway or another scene. Use the
[paired photo and render review](references/facade-review.md#group-review)
before publication. Never substitute a screenshot of the 3D scene for a
real view. Feed the verified lesson back into this skill before starting
another group.

### Check the last metre of a walk

For a sloped street, record three separate measurements. Follow the
foundation across the terrain triangles, measure both sides of each
threshold, then check the lowest projecting canopy, shutter or lintel
along the approach. A buried foundation can still have a floating door.
Frame the full curb, both jambs and the shelter from the front and on
the diagonal. Keep a view facing a blank wall only when it explains
an actual blind return or ruin. For curved waterfront rows, inspect
both ends against the waterline as well as the street. Treat a quick
model's apparent accessibility as unverified.

Trace a route from the retained street surface through the crossing,
curb cut, path and ramp to the actual door. Probe the exported triangles
at the center and both edges at all three distances. A shared centerline
can hide a step at the edge. Where paths meet, blend their elevations on
the same patch. Clip paint and curbs to the edge of the asphalt. Check
the switchover to any paving that stays in the base tile.

Look up under the canopy and across the entrance. A solid gable can cast
a triangular shadow that looks like glass from one angle. Check the
oblique photo, model its recess, then inspect a vertical cut through
the transom and the slab above. Trace each inclined support to its
bearing and each tread to the landing. Check door clearance after export.

Exclude the whole paved area from trunk placement, including the cycle
strip, shoulders and junctions. Inspect mature crowns and low planting
against the finished ground from a pedestrian's eye height. Check the
occluded side separately. Keep it provisional if all the photos stop at
the tree line. See the [Amador checks](../../../scripts/amador_walk.test.js).

A drive can be level with one jamb and cover the opposite half of the
door. Check the full landing and the route around any parking column.
Sample the exposed slab, then measure headroom to the lowest beam.
Recheck vehicle contact at every distance. If the body stays visible,
keep a coarse tire or axle in contact with the parking surface. Trace a
roundabout ring all the way around for terrain or median intrusions.

### Follow a route across a change in level

Take a frontal and an oblique photograph into the same review as the
rendered roofline. A setback at ground level can carry a continuous
upper wall. Check a projecting glass bay from its narrow side, looking
up past the fascia, as well as straight on. Keep the footprint and the
estimated upper projection separately identifiable.

Inspect stairs from the toe, from the crest and from inside the cover.
Measure overhead clearance through the whole run. Handrails and moving
stair balustrades need smooth returns even when the mesh has individual
risers. Follow each service flight to its own landing. One can stop at
a tank while another reaches the crest. Leave step-free access unknown
until there is evidence for a continuous route.

Trace the entire crossing through both curb openings, the median and
the parking apron. Check the wearing surface beyond the last stripe
through the next junction. A retained tile road can share the right
grade while its material still cuts across new asphalt. Test both the
new triangles alone and the assembled surface at every distance. See
[the Miraflores arrival tests](../../../scripts/miraflores_arrival.test.js).

For a lock, look along the water at each pair of gate leaves. Move up
to the apron and inspect the hinge seats, guide rails and wheel contacts.
Check open arches with a ray through the full building and check blind
recesses separately. Label modeled water stages and submerged shapes
as estimates. See [the chamber checks](../../../scripts/miraflores.test.js).

For a bridge, compare the side elevation and both driving directions
separately. At wheel height count the lines and test the gaps between
them, then check the screen mesh and the contrast of the walk. Look up
from the deck and under it for open steel webs, recessed flanges, bearings
and pier contacts. Include a view down the unobstructed main span. Use
the same mapped road surface for browser and engine. Assign whole spans
to a single export tile and test adjoining cells for duplicates. See the
[deck checks](../../../scripts/canal_decks.test.js) and [clearance
checks](../../../scripts/americasarco.test.js).

For cable-stayed crossings, inspect each fan from the side against sky
and foliage. Compare the road directly under the sockets, the median
rail and the section below the slab. Check tapers, anchor contact and
clearance through [all three levels](../../../scripts/centenariotorres.test.js).
Track estimated tree groups separately from the structure. Test both
the stem exclusions and the packaged tile. An HTTP success code alone
can conceal a missing JSON file if the server returns the landing page.

### Review a lock or a large service yard

Walk from a shutter to the next usable strip of pavement. Check the
threshold, the curb on both sides, and the slope under the vehicle.
A long tiled apron can hide grass or an uninterrupted lip across each
loading bay. Compare an entrance obliquely and head on. A vent on a
side wall tells a reviewer little about a door. Check the lower podium
of a projecting control room separately from its cabin.

Use landings on opposite banks to inspect the full rail. Test each
post from kerb to rail in the exported mesh. Sample just inside an end
cap as well as on the flat span. Check the water boundary and grade
outside the last basin from above. A recognizable central channel
can still end at a square edge in the hillside.

Keep the named buildings in Blender. Group the GLB by finish and
test each ring after batching. Keep a single owner for each shared
slab. Prove the bearing of every shell on the **assembled** surface,
including the final metres beyond the terrace. See [Cocolí's measured
probes](../../../scripts/cocoli.test.js).

### Check equipment and street approaches together

At a lock or rail crossing, check a low side view and an end view of each machine. Follow both edges of the boom to the winch. Check the rail under every wheel and look back across each pavement transition. If an edge seems to vanish, measure the exported triangles and compare a second viewpoint. A camera can clip the road under your feet.

Walk uphill past both jambs, the landing and the foot of every entrance support. Follow the curb past both ends of the zebra crossing. Render the actual road colour with the paint in place. Check shade, grass and paths around the waiting area. A visible pad alone does not establish step-free access. Test each distant bus stop and isolated building with its own sampling window.

### Review a waterfront entrance from both directions

Pair the real approach with an oblique render that shows the path, the full landing and the door together. Inspect from below and from the deck. A crop at the near plane can hide a step or make a supported edge look detached. Check both jambs and sample the walking width against the retained mesh at every level of detail. Record measurements and any unresolved curb or access restriction.

Keep water, shore, gangway and adjoining buildings under separate ownership. Trace a pale strip over water to its original way before adding supports. A camera near a gate does not identify the gate. Preserve uncertainty if the photograph faces the opposite shore.

### Historic streets and shaded plazas

Check each bell tower against the sky and from a side street. A dark panel
cannot reproduce a through-opening. Keep the arch, bell, recess and trim
separate, then check how much of the recess is still legible from the
opposite sidewalk. Inspect the far side of the building as well as the
doorstep. Distinguish the two street returns from shared walls. Keep party
walls closed and use the actual exposed span for wrapping a balcony.

Use photo positions as a starting point. When a position falls in a roof
or directly behind a wall, step back to mapped pavement, verify the new
sightline and describe the result as an approximate view. Preserve the
original camera record in the evidence register. On sloping parks, keep
the highest uphill crowns and the outlines of grass and hedges through
distance changes. Never adjust a clearance or coverage threshold to hide
missing geometry.

Before closing a street review, compare the garden wall and side door
against the most recent dated pass. Cars often hide the base. Check
foundation contact along the whole return, using actual street triangles
at both jambs and the centre. Keep an older oblique as a second view.
When a survey outline gains a model, test both the new credit link and the
original survey link. Pick a different unmodeled roof for the tile test.

On pedestrian streets, compare the number of pavers across a bench seat
with a close photo. Inspect the full run from above and from both sides of
each bend at eye height. Fit the ends to the actual street triangles, leave
crossings clear and check for exposed strips of the old surface. Show both
routes around a planter in one view. Move the camera when a light pole
hides the seat. Record which furniture positions are estimates and keep
modeled widths separate from any claim about real-world access. See the
[Santa Ana example](../../../models/skyline/peatonal.md).

### Many small scenes in one old town

For a dense barrio, keep one row per block or street group in [area_scenes.json](../../../scripts/area_scenes.json). [The plan script](../../../scripts/area_plan.py) writes each outline, and [the register script](../../../scripts/area_register.py) adds the accepted scene, its cameras and its measured bounds. Compose fronts with [the old town kit](../../../scripts/casco_kit.py).

* Build kerbs only where a walk meets a road along a street. A kerb on a scene seam closes the street mouth. Test each centre line for kerb hits.
* Draw damp as one low band that follows the sidewalk, and rain marks as thin streaks. Rows of pointed patches read as bunting. Exposed brick needs courses.
* Carry openings, colour and wear around the corner. Reviewers rejected most first versions for a blank side wall, a floating door or a roof that cuts a gable.
* Keep roofs, patios and street surfaces in parts without a prefix, so the block still covers its footprint from far away.
* If an earlier landmark owns the outline, name its OSM reference in `supersedes`.
* Mapillary can serve one image under two capture IDs. Cite one of them everywhere.

### Floor materials on a street section

Settle the paving before modeling it. In a single dashcam frame,
lengthwise coloured strips can read as crosswise bands. Check the
direction of the strips and joints in a 360° capture or from two
headings, and measure the strip width against the mapped lane. Then
check position. Flat frames on Vía Argentina sat about 15 m behind their
true point, enough to invent a second median opening. Match an opening,
crossing or front to a mapped corner in two captures before adding it.
Keep kerbs close to the value of the lanes, let joints fade with
distance and keep bare soil small around ordinary trunks. Leave parked
cars out, even when every photo shows them. They hide kerbs, fill
cameras and say nothing lasting about the street. Place a fence, gate or
booth in front of a building from the fitted photo camera, then render
from that same camera. One gate on Calle 49 came out mirrored and only
that view showed it. Walk every saved camera again after the last
planting change. Keep the tallest crown in the far mesh so the avenue
stays green from above. See the
[Vía Argentina example](../../../models/skyline/argentina.md).

### Camera positions and tower heights

Mapillary gives two positions for each image: the original one and a
computed one. Neither is always right. In 702 images of central Panama
City they differed by more than 8 m for half of them, and by up to 76 m
for a few. Put both on the mapped carriageway and keep the one
that lies on it. Do this for each street before judging a model from a
matched view. Two fronts that looked wrong were correct. Only the camera
had been misplaced.

Car cameras also tilt, in some images by about ten degrees, so a height
read from a level horizon can be far off. Find a building of known height in the same
image, fit the tilt to it, and then read the new tower. Measure from
three images on different sides and record the spread. Count window rows
as a second check, because level tags can include a podium or miss one.
Keep the tag, the count and the estimate apart in the notes.

Map tags can hide a tower. A screened tower near Calle Uruguay is tagged as
a one-storey café, and a 42-storey tower on Avenida Balboa is drawn as a
block that fills its plot, with the real podium and shaft as parts.
Look for plain blocks that face a finished street, and for mapped parts
inside an outline. Leave a face that no photo shows plain: continue the
nearest wall, colour and window rhythm, and add no entrance, canopy or
rooftop equipment. Give an elevated road its full mapped length, and
check that its ends meet the ground. See the
[Calle 50 example](../../../models/skyline/cincuentaoeste.md).

### Hillside streets beside the Metro

The 30 m surface model flattens the cut slopes of San Miguelito. Settle the
levels before anyone builds: fit the rail height at the station, then the
rise of each terrace, and keep both in one shared plan so that the station,
the street and the houses agree. At Paraíso a rail 3 m too low and a terrace
2 m too low hid a church behind the viaduct. Let an edited terrace fade out
over 30 m or more, start its descent early where it passes under a deck, and
limit the floor test's extra headroom to the terrace, or a footbridge counts
as a step in the road. [The hillside kit](../../../scripts/miguelito_kit.py)
holds terraces, stairs, drains, zinc roofs and grilles, and
[the plan script](../../../scripts/miguelito_plan.py) cuts a stretch out of a
long avenue.

* Measure the along-track error of each drive against a footbridge or a
  junction. Whole sequences here sat 10 to 25 m ahead of their true point.
* Check every trunk and pole against the roofs, porches and gates of the
  neighbouring scene. Most corrections moved a tree that hid a front.
* Mapped stair lines are schematic. Fit the flights to the photo and leave
  2 m of open sidewalk between a stair foot and the bus shelter.
* Widen a narrowed carriageway back to the base road over its last 10 m.
* When a house front moves back inside its outline, clip the body and the
  roof to everything behind the new front line. Subtracting a narrow strip
  leaves wall fins and roof overhangs on irregular outlines. Leave driveways
  that are open to the sky out of the main roof.
* Check each end of a station or barrier separately. At San Isidro,
  most corrections concerned one end: a crossbeam, a platform cabin or the
  colour of one barrier nose. Do not mirror a lift tower to the other access
  unless a photo shows it there.

See the [Paraíso example](../../../models/skyline/smparaisovia.md).

### Matching Blender cameras

For native models in C1, use the three IDs `C1-<scene>`, `street-centro-<scene>` and `street-centro-<scene>-detail`. For a different street prefix, put the overview and the first street camera in the native entry’s `inspection` array. Use the same street ID with `-detail` for the close view. Confirm that `sceneViews()` in [the view index](../../../scripts/street_views.mjs) includes the scene. Check all three on the contributor map and in the Godot export. A successful mesh check alone does not confirm camera inclusion.

### Direct street imagery

Follow the [direct photo record](../../../MAPILLARY.md#direct-photographs-in-a-model-record) when a cleared frame is available only on Mapillary. A coverage tile or image key alone cannot pass this check. Link public captures and creator profiles. Keep signed addresses and source pixels private. Test the photo links alongside the survey and scene on the contributor map. Mapillary can hold one drive twice under two accounts. Equal SHA-256 values give it away, and one capture clock may be hours off. Cite the copy whose local time fits the daylight and use that ID in every scene, or the credits test stops on “Conflicting capture credits”.
