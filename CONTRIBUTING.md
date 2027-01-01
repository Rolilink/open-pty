# Contribute a piece of Panamá

[Pick a zone](zones/) · [Find a barrio issue](research/) · [Mapping skill and source rules](.agents/skills/map-open-pty/SKILL.md)

Read the [modeling strategy](STRATEGY.md) or [la estrategia en español](docs/estrategia.md). Each [area guide](zones/) has a starting route. You can contribute a single verified entrance, sidewalk or patch of planting along that route.

## Your first contribution

1. Choose a [corregimiento](research/), then open the barrio or locality under **Sub-issues**. Check its comments, linked PRs and the
   [work queue](QUEUE.md). Pick a single item or a smaller part of one.
2. Comment with the street limits, feature IDs if known and your intended
   result. For example, “I’ll check the sidewalk between the two crossings
   at the west end of this block and report missing curb ramps.” Leave the
   rest available. Update the thread if you pause or hand off.
3. Choose the path below. A source report can be useful on its own.

Start with the [research atlas](research/atlas/) and the [corregimiento plans](research/field/). Match the issue to its census row and check the source date. For a crossing, compare the ends, shared nodes and elevations. A same-name place or a nearby camera is a lead. Confirm the actual location before changing geometry. [Download the offline kit](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip) for full feature records and block briefs.

### Check a feature without Blender

Use [inspections.json](inspections.json) to find your package's sample
coordinates, two sample road IDs and nearby tiles. Compare the feature
in the included map or a linked model note with its dated
[OpenStreetMap](https://www.openstreetmap.org/copyright) revision. For
example, compare the [Bay View note](models/skyline/bayview.md) with
[one mapped wing](https://www.openstreetmap.org/way/1310777929/history/2).
Follow the issue's own IDs for sites beyond the sample. A hold on an older
model permits independent evidence checks. Leave held files untouched.
Report the exact object link, version, date, tags, visible discrepancy
and remaining uncertainty in the issue. Distinguish a missing tag from
a missing physical feature. Use the [evidence form](.agents/skills/map-open-pty/SKILL.md#3-write-a-reproducible-evidence-report)
for other sources. No API key or installation is required for a source check.

To inspect the included map, use Node 24 and a WebGL 2 browser.
From the root of a checkout of your fork, run

```sh
npm ci
npm run dev -- --port 5178 --strictPort
```

Open [C1 from above](http://127.0.0.1:5178/#C1) and the
[first](http://127.0.0.1:5178/#C1-1) and
[second](http://127.0.0.1:5178/#C1-2) street views. Substitute the
package code from your issue. Find the actual feature before reporting
a problem. The samples cover only part of each zone.

### Build or improve a scene

Read [AGENTS.md](AGENTS.md), [SOURCES.md](SOURCES.md) and the
[mapping skill](.agents/skills/map-open-pty/SKILL.md). The skill works
as a guide for humans. In compatible agents invoke `$map-open-pty` with
the issue URL and your chosen feature. Follow the [Bay View example](models/skyline/bayview.md)
for editable Blender geometry, source records, GLB and levels of detail.
Use a separate branch or worktree for each area. Contributors can submit PRs
from their forks. Maintainers run the shared production checkout.

**Use verified open inputs, including for visual reference.** Prefer the
pinned OSM data, documented public domain, CC0 or CC BY. Check the licence
of every file and any share-alike obligations. Google, Street View, unknown
rights, NC, ND and proprietary assets are excluded. A Mapillary point
alone cannot verify an image. Keep reference media and credentials private.
The [decision table](.agents/skills/map-open-pty/SKILL.md#2-clear-each-input-before-using-it)
explains attribution, holds and what the checker supports.

### How discovery works

Run [automatic discovery](MAPILLARY.md#automatic-discovery) once per block
or point. Only the harness searches for new references. It uses exactly
three sources. A person or agent checks the returned records and their
original terms. Leave unsupported claims on hold. Do not ask someone to
search manually or try another provider.

```mermaid
flowchart TD
    A["Block audit or coordinates"] --> B["Run discover once"]
    B --> C["OpenStreetMap · pinned geometry"]
    B --> D["Wikimedia Commons · file records"]
    B --> E["Mapillary · camera locations"]
    C --> F["One brief per site"]
    D --> F
    E --> F
    F --> G{"Claim supported and rights cleared?"}
    G -- No --> H["Hold that claim and record the gap"]
    G -- Yes --> I["Build in Blender and export GLB"]
    I --> J["Independent visual review"]
    J -- Revise --> I
    J -- Pass --> K["Run checks and attach views to PR"]
```

The harness stops after producing the brief. The coordinator assigns
review and modeling separately. Existing approved elevation and land
cover layers remain pinned inputs.

## Use your own AI budget

You can contribute work produced with your own local model, ChatGPT, Codex or another coding tool. There is no token pool. You control the spending and review the result before you submit it. A source check or a review of an existing PR is a good small first contribution.

1. Pick a [barrio task](research/) and find the [nearest views](zones/). Work in a fork or a local branch. Give your tool a time limit, a spending limit or both.
2. Use the prompt below with one issue and one named feature. Tools that support repository skills can load [map-open-pty](.agents/skills/map-open-pty/SKILL.md).
3. Check the actual sources, licence and result yourself. Share the evidence or a reviewed patch in the issue or PR. Keep keys, cookies, accounts, raw reference photos and transcripts private.

> Read AGENTS.md and the mapping skill. For issue #183, check one building entrance in Coco del Mar against the existing model. Use only the project's approved sources. Return the feature ID, exact source revisions, licences, what you observed, what remains uncertain and one recommended change. Stop after ten minutes or my smaller spending limit. Do not post, push or start other workers.

[Agent instructions](AGENTS.md) and [worker examples](.agents/skills/map-open-pty/references/workers.md) cover bigger tasks, optional tools and independent review.

### Your own work

When submitting your own work, you agree to the [terms for that part of the project](LICENSING.md) unless you explicitly specify another compatible open grant. Identify the author, files and license in your PR and in the relevant source record. You keep your copyright.

- General code uses [MIT](LICENSE). Python scripts that call the Blender API use [GPL-3.0-or-later](LICENSES/GPL-3.0-or-later.txt).
- Original models and documentation use [CC BY 4.0](LICENSES/CC-BY-4.0.txt). You can dedicate your own original material under [CC0](LICENSES/CC0-1.0.txt).
- Preserve all existing grants, source credits and notices. Submit OpenStreetMap derivatives under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Attribute each reference independently.

Describe any exception or share-alike requirement in the PR. Only grant rights you control. Keep unresolved material on hold. A source check is a useful contribution in its own right.

## Credit every map edit

Use the [contributor map](https://rolilink.github.io/open-pty/contributors/) to find existing work. Follow [the recording guide](credits/README.md) when you change a released model, generated building or survey tile. Record your public name, the issue, the quick or detailed pass, each agent's task and actual model, and its open-weight status. Use an empty list for human work. Include the verified picture records and check the gallery links.

Run `npm run credits -- status`, add the corresponding change file in the same PR and run `npm run credits`. The record is checked by the test suite and the Pages build. Documentation-only changes do not need an artificial entry.

## Handoff for an unfinished block

Use the locality issue as the parent. Name the two ends of your walk, the object IDs, what you verified and which parts you approximated. Link the evidence and list the next camera angles or measurements to check. For a provisional pass, open a linked follow-up and keep the locality open. When your agent lacks permission to post, ask it to draft the issue for you.

For a change to geometry or loading, rerun the [same route](STRATEGY.md#keep-the-journey-smooth) and include any missing tiles, visible changes in detail or stalls.

## Send a small PR

- Put the package code and location in the title. In the body write
  `Refs #183` for Coco del Mar, using the actual number for your barrio.
  Reference both issues if a seam crosses packages. A partial PR leaves
  the neighborhood open. Maintainers close a package after the [completion checks](NEIGHBORHOODS.md#completion-rule-for-every-package).
- Record your contribution terms, feature IDs, terrain assumptions, tagged and estimated heights,
  evidence, checks and unresolved gaps. For model changes run
  `node scripts/check_sources.mjs`, the relevant [Blender and camera checks](.agents/skills/map-open-pty/SKILL.md#4-build-the-smallest-affected-area),
  `npm test` and `npm run build`. Report skipped checks honestly.
- Attach credited renders or a short playable video to the PR showing
  the area from above, two pedestrian views and the landmark up close.
  Check signed-out playback. Keep media, test output, backups and secrets
  out of Git. A documentation or evidence-only change can explain why
  no new scene is shown.
