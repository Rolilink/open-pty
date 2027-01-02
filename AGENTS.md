# Open PTY agent instructions

For community issues, start with [CONTRIBUTING.md](CONTRIBUTING.md) and
[the mapping skill](.agents/skills/map-open-pty/SKILL.md). Reference the
[barrio or locality issue](research/) in each mapping PR. Claim a block or feature within it. Keep partial work open for other contributors.

## Pick a route and a level of detail

Read [the modeling strategy](STRATEGY.md) and the first check in the relevant
[area guide](zones/). Start with the Canal when the assignment is open.
Account for every structure and entrance in priority areas. Model landmarks,
high-rises, malls and Metro entrances individually everywhere. Group ordinary
buildings elsewhere only after checking references from several local streets.
Test the walk from the crossing to the door and the return across the tile edge.

Set a checkpoint and a hard stop from the contributor’s limits. At the
checkpoint, identify anything that will not fit. Label provisional work
`quick`, retain source holds and link the remaining IDs, missing details and
acceptance views in a follow-up issue or draft it if posting is outside scope.
Keep the locality open. Report usage, tests and unresolved coverage.

## Contribution register

Every PR that changes mapped assets must update the [contributor register](credits/README.md) in the same PR. Run `npm run credits -- status` and record the public contributor, barrio issue, quick or detailed pass and every agent's role, model and open-weight status. Separate modeling from review. Identify the relevant part under `scope`. Use `unknown` when weights are uncertain. The historical Astra assumption applies only to the imported baseline.

Link the exact approved photo versions and credits in the source register. Run `python3 scripts/credit_pictures.py` for new Commons photos, check the previews and commit the metadata only. Run `npm run credits`, then the normal source and test checks. Include the specific map entry and evidence in the PR.

Follow [the licensing guide](LICENSING.md) for the files you touch. Preserve
specific grants, keep data notices with their layers and exclude material on hold.

## Scope and budget

Use the contributor's own checkout, credentials and stated budget. Ask for a
specific barrio issue and feature only if neither is clear from the request.
Choose one deliverable and outline the files and checks it needs. Start with
the smallest reproducible check. Stop at the requested time or usage limit.
Never request a transfer of tokens, account access or shared login details.
Do not post, publish, merge or launch more workers without authorization.

Read [the zone's current views](zones/), then follow the
[mapping skill](.agents/skills/map-open-pty/SKILL.md). The
[worker guide](.agents/skills/map-open-pty/references/workers.md) separates
model selection and bounded execution from the human contributor guide.
The Mac mini instructions below apply to the maintainer's shared production
workflow. Contributors can use their own machines and forks.

## Evidence and handoff

Use scripts for repeatable work. For Codex delegation, start with the
[bounded worker](.agents/skills/map-open-pty/references/workers.md#optional-codex-workers) in preview mode.
Batch evidence from the same block and keep geometry edits separate.
Keep only the coordinator persistent. Reserve specialist review for
landmarks, difficult geometry and final acceptance.

Use the [automatic discovery command](MAPILLARY.md#automatic-discovery)
for new mapping references. Search only OpenStreetMap, Wikimedia Commons
and Mapillary. Do not delegate searches to workers, browse for alternatives
or fall back to another source. Review the returned items and their terms.
Record any unresolved claim as a hold. Keep approved terrain inputs pinned.

**Always use verified open licences.** This applies to research and
visual references as well as distributed material, map data, imagery,
textures, elevation and land cover, code, .blend scenes and 3D exports.
Check the individual file or exact dataset version and the terms at the
original source before use. Public access, search snippets, previews,
category pages, nearby image IDs and an uploader's name do not establish
permission. Exclude unknown, NC, ND, proprietary and incompatible terms.
Never use Google or Street View. Do not use Mapillary imagery unless
the specific capture and intended use are demonstrably open and compatible.

1. Prefer public domain, CC0 and CC BY for visual evidence. Record creator,
   title, exact source link, date, file revision or digest, licence name
   and version, terms link, required attribution, changes, and share-alike
   obligations. Check that the uploader can actually grant the licence.
   Keep open factual observations distinct from copied or adapted media.
   Apply BY-SA to adaptations as required. Keep ODbL database provenance
   and attribution separate. Never assume one licence covers every layer.
2. Read [the source register](SOURCES.md) before building. Quarantine
   unresolved inputs from new use. Preserve historical credit and flag
   affected work for evidence replacement. Do not rewrite history or
   infer clearance from an older release. Never commit reference images,
   credentials, browser data, cache files, .blend1 backups or test outputs.
3. For every new landmark, supply original named, editable Blender geometry,
   generator, optimized self-contained GLB, notes and a sibling
   `<id>.sources.json` register. Run `node scripts/check_sources.mjs`.
   Metadata checks supplement manual verification of the actual source.
   Record tagged heights, published dimensions and estimates separately.
4. For the shared production workflow, work only in the independent
   Rolilink/open-pty checkout on the Mac mini.
   Preserve pause markers, cache limits and the standing review process.
   Do not change watchers or schedules. Read QUEUE.md before choosing work.
   Publish only reviewed changes to verified main with existing authorization.

## Standing elevation requirement

Preserve complete terrain and elevation coverage alongside all modelling.
Keep OSM for feature geometry. Retain verified open height data, exact
horizontal and vertical references, sample spacing, original notices and
processing history. Never present a surface model as bare earth. Label
estimated ground, edited grades, water levels and engineered deck heights
separately. Check for roof returns lifting waterfront terrain. Do not
turn a landmark's height into a terrain or bridge elevation.

Before changing terrain, audit adjacent tile edges, coast and canal,
Gatún and Río Chagres, lock steps, Cerro Azul, Panamá Norte and San
Miguelito. Verify both banks and grade continuity at Puente de las
Américas and Puente Centenario, including separation from water and
roads below. Compare any alternative DTM against the pinned baseline
only after clearing its exact version, licence and datum. Keep external
terrain maps and films outside this repository.

## Building depth and visual review

For towers and landmarks, follow the [façade review](.agents/skills/map-open-pty/references/facade-review.md).
Give modeling and visual workers the visible geometry, evidence limits
and one testable change. Use an oblique comparison and a close-up for
reported flatness. Preserve distinct tower profiles and real recesses
through export. Treat generated context and individually reviewed models
as separate stages.

## Neighborhood pull requests

Before merging each neighborhood PR, attach views of its current models
to the PR description. Show the streets at pedestrian height, the area
from above and close views of the landmarks. Use captioned screenshots
or a short playable tour that covers those angles. Label estimates and
credit the open sources. Check the framing and verify that the images
or video load on GitHub without signing in. Use GitHub attachments
(`gh pr edit --attach`) and keep captures and films out of Git.

## Review each completed group

Send the completed group to one independent reviewer. The contributor
[picks the model](.agents/skills/map-open-pty/references/workers.md#pick-your-models)
from what they have. Supply [matched open photographs
and project renders](.agents/skills/map-open-pty/references/facade-review.md#group-review).
The agent returns feedback only. The coordinator corrects failures and
records the reusable lesson in the mapping skill before the next group.
