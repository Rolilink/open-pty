# Run the build and review loop

[Mapping skill](../SKILL.md) · [Façade review](facade-review.md) · [Worker guide](workers.md)

One group of buildings or streets goes through this loop: evidence, build,
coordinator check, fresh review, corrections. The coordinator owns the loop,
the shared registries and every acceptance.

## 1. Collect evidence for every side

Search OpenStreetMap, Mapillary and Wikimedia Commons for each area, even
where street coverage is dense. In western Bella Vista, one Commons photo
from a hotel showed a whole tower whose base was behind trees in the street
photos.

For each building, look for a near and a far photo from eight compass
directions. Near photos settle the podium and entrance. Far ones settle the
crown, the height and the back.

**Done when** every side of every building has a photo ID or the word
`unseen`. An unseen side stays plain in the model.

## 2. Brief the builder

Give the builder the scene ID and plan, the photo list, the neighboring
scenes it must meet, the triangle and file limits, and the files it may
change. Ask for a short report with:

- each requested change as done, changed or rejected, with the photo that
  decided it
- height estimates with their error
- sides left plain and why
- departures from the map
- paths to the sheets that pair each photo with its render

A builder may reject a correction if a photo contradicts it. That answer is
useful. Silence about a point is a gap to chase.

## 3. Check it yourself

Open the paired sheets before accepting a report. Counts, exact exports and
"all points done" say nothing about likeness. Look for a side that repeats
another side, windows on an unseen base, a flat panel where the photo shows
a deep driveway, and parts that stick out past a corner.

Register the scene and run the [join check](#join-check) in the full map.
A scene rendered alone hides its worst faults.

**Done when** you have opened a pair for every building or street and run
the join check on the whole boundary.

## 4. Send it to a fresh reviewer

Use a strong visual model or person who built none of it, as described in
the [group review](facade-review.md#group-review). The contributor
[picks the model](workers.md#pick-your-models). Start a new reviewer for each
round, so that nobody defends an earlier verdict.

Give the reviewer the scene, the rules, the photo list and the command that
pairs a photo with a render. Ask open questions neutrally: give both
candidate heights and ask which one the photos support. If a past round
found faults, name the places and ask for a judgment of the current state.

Set a minimum number of photos and at least two sides per building. Ask for:

- findings ranked by severity, each with the photo ID, the sheet and row,
  confidence and one testable correction
- doubts about camera position in a separate list
- a verdict per building: accept, accept after named fixes, or reject

## 5. Correct and repeat

Compare the main findings with their photos, then forward the ones that hold
with their evidence. Apply a fault found in one scene to every scene that
could share it, with a script when geometry can prove it.

Send a rejected scene to another fresh reviewer after the fixes. The streets
around Soho passed the coordinator's check twice and failed review twice.
The first round found a sidewalk twice its real width. The second found a
sidewalk built across the mall's driveway.

**Done when** no reject stands, each named fix is checked against its photo,
and open doubts are in the scene notes. Credit each reviewer with the model
that did that round.

## Join check

Most faults that survive a paired photo sit where two things meet. In the
full map, look straight down on every street mouth, driveway and boundary
between scenes, then walk them at eye level.

- **Widths.** A mapped centre line is not a kerb. Measure the sidewalk from
  the building wall in two photos, and move the carriageway if they disagree
  with the map.
- **Driveways.** Follow each one from the door to the road. The kerb and
  sidewalk should open where the photo shows an opening.
- **Old roads showing through.** The base map draws an ordinary road as flat
  panels up to 12 m long, slightly past each end. Between panel corners they
  ignore the terrain, so they can rise through a new street as pale patches.
  Suppress a road that the scene fully replaces. Elsewhere keep the new
  surface clearly above the panels until the planned joint.
- **Parts outside an outline.** Check hedges, porches and canopies against
  the next scene's sidewalk. Give a shared corner to one scene and leave that
  shape free in the other.
- **Plain neighbors.** List grey boxes beside the finished group. Model them
  or record them as open.

## Run several workers on one computer

- Put every Blender and browser job behind one shared lock. Editing and photo
  reading can run in parallel.
- Give each scene one owner. Only the coordinator edits the model registry,
  cameras, credits and plan scripts.
- Give each worker its own prefix for output names. Reused names leave stale
  sheets that look current.
- Check free memory and the usage limit before starting another worker.
- Write decisions, limits and open points to a local log, so the work
  survives a lost context.
- Delete temporary renders after a group is accepted. Keep them out of Git.
