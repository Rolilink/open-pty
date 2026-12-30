# Contribute a piece of Panamá

[Pick a zone](NEIGHBORHOODS.md) · [Browse open packages](https://github.com/Rolilink/open-pty/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22help%20wanted%22) · [Mapping skill and source rules](.agents/skills/map-open-pty/SKILL.md)

## Your first contribution

1. Open a package's issue. Check its comments, linked PRs and the
   [work queue](QUEUE.md). Pick a single item or a smaller part of one.
2. Comment with the street limits, feature IDs if known and your intended
   result. For example, “I’ll check the sidewalk between the two crossings
   at the west end of this block and report missing curb ramps.” Leave the
   rest available. Update the thread if you pause or hand off.
3. Choose the path below. A source report can be useful on its own.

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

### Choose tools by task

You can work alone, use a coding assistant such as Claude Code or Codex,
or divide the work among people and short-lived agents. The
[block harness](MAPILLARY.md#keep-one-block-in-scope) runs without a
model account or a GPU. Blender and the viewer have their own requirements.
Automatic discovery uses the [reference tools](MAPILLARY.md#setup).
Only Mapillary needs a client token.

| Task | Suggested capability | Return |
| --- | --- | --- |
| Coordinate one area | One person or one continuing session | Issue, worktree, owners and accepted changes |
| Discover references | Run the harness once | OSM IDs, Commons file records, Mapillary camera IDs and gaps |
| Review evidence independently | Midrange reasoning or a source reviewer | Creator, exact licence, obligations and a supported fact or hold for each claim |
| Build repeatable features | Midrange coding or an experienced contributor | Small edits to approved generators for roads, trees and ordinary buildings |
| Model a landmark or plan renders | Strong visual and coding ability, high effort | Editable scene, generator, GLB and camera choices. Blender renders the views |
| Review geometry independently | Strong visual judgment, high effort | Check scale, terrain contact, skyline, street views and engine parity |
| Run checks and build | Scripts | Focused results during edits, then a full check and build on the final tree |

For example, Sonnet, Sol, Luna or Terra can handle evidence review.
Prefer Astra or Opus for difficult 3D work, render direction and visual
review when available. Equivalent tools or a qualified person can fill
the same roles. Local inference is optional. A single computer can run
one job at a time.

Only the coordinator needs continuity. Hand each worker a small task,
its inputs, allowed files and a stopping point. Keep evidence and visual
reviews separate from authoring. If you need an independent reviewer,
flag that in the PR and leave the review open.

Try one existing block without an agent, network access or optional
Python packages. Run from the repository root with Python 3.12.

```sh
python3 scripts/map_harness.py brief --block perejil
python3 scripts/map_harness.py brief --block perejil --only bellavista
```

The first command lists the block's matched sites and unmatched footprints.
The second returns just the P.H. Bella Vista target. To test the offline
handoff, run `python3 scripts/test_map_harness_cli.py`.
After installing Node
dependencies, run `python3 scripts/map_harness.py quick perejil`.
See the [mapping skill](.agents/skills/map-open-pty/SKILL.md#split-the-work-once)
for the final checks.

### Keep modeling briefs small

For a routine edit, list the available functions and select one.

```sh
python3 scripts/map_harness.py focus --block basilica --only central34
python3 scripts/map_harness.py focus --block basilica --only central34 --part roof
```

The second command prints the function, its source location, footprint
IDs, height basis and a block check. It reads the registered generator
without running it. It rejects held scenes and briefs over 6 KiB. Give
the worker that output, the change and its verified constraints. If a
helper matters, send just that helper. Keep cross-cutting changes with
a reviewer who can inspect the full scene.

#### Optional Codex workers

Use scripts for arithmetic, discovery, rendering and checks. For small
judgment calls, `scripts/map_worker.py` previews the route and prompt
size offline. Add `--run` only when a separate worker is useful. This
path uses a ChatGPT sign-in with the Codex CLI. Other setups can use
`focus` directly.

| Job | Model and effort | Scope |
| --- | --- | --- |
| `evidence` | Luna 6, low | Up to five comma-separated site IDs in one block |
| `model` | Sol 6.2, low | A proposed diff to one named generator function |
| `fix` | Sol 6.2, medium | One correction for a specific failed check |
| `visual` | Terra 6.1, low | One to three project renders under `.cache/`, up to 2 MB each |
| `trial` | Sol 6.2, low | The fixed roof exercise below |

```sh
python3 scripts/map_worker.py evidence --block basilica --only central34,granja,saloon \
  --task 'Which claims in these records need stronger evidence?'
python3 scripts/map_worker.py model --block basilica --only central34 --part roof \
  --task 'Keep the dimensions and isolate the condenser spacing as a named constant.'
```

Send only cleared notes and your own renders. A run requests one
ephemeral read-only turn in a temporary folder. It skips user config,
disables shell access, web search, plugins and subagents, and requests
no automatic fallback. It returns a candidate and Codex usage in JSON.
Review the answer before applying a patch. Run the normal checks before
accepting the result. The coordinator handles landmark decisions and final review.

Identical requests can reuse an answer for six hours from a bounded
local cache. A hit shows `calls: 0`. Changing the prompt, model, effort
or image bytes invalidates the match. Recheck evidence even on a hit.
If a job fails, inspect the cause before making another request. A
changed task starts a new job. Limit corrections to one per edit.

#### Try a new modeling worker

Run `python3 scripts/roof_trial.py` and send just its output to a fresh
worker with no tools or repository access. Use the same instructions
for each trial. Save the numeric reply locally in `.cache/roof-reply.json`.

```sh
python3 scripts/roof_trial.py --check < .cache/roof-reply.json
.venv-blender/bin/python -B scripts/roof_trial.py --rebuild < .cache/roof-reply.json
```

Record the first score, input and output tokens, time and any retry. If
needed, ask once for only the failed values and insert them in the
original array. Stop if the second score is below 9/9. The rebuild uses
the project's Blender environment and a temporary copy of Edificio
Central. It checks the native scene and compares the GLB byte for byte
with the registered file. Investigate Blender version differences if
an export changes. Delete the local reply after the trial.

This exercise tests dimension recovery on one roof. Before assigning a
new worker routine 3D work, also review a representative modeling edit
from the street and above. Keep the source, terrain, engine and final
review checks for each contribution.

### Your own work

In the PR and the relevant site notes or source file, identify the author,
files and open terms you grant for **your own additions**. Include the
licence version, terms link and required notices. Examples for independent
work include [MIT](https://opensource.org/license/mit) for new code and
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) or
[CC0](https://creativecommons.org/publicdomain/zero/1.0/) for original
geometry. Check compatibility before combining sources. Keep third-party
notices, share-alike obligations and database terms separate.

The [project notice](README.md) leaves the licence for existing original
code and models undecided. Do not offer a grant over existing material.
Flag dependencies for maintainer review and hold anything with unresolved
rights. You can always contribute an independent source check.

## Send a small PR

- Put the package code and location in the title. In the body write
  `Refs #18` for C1, using the actual GitHub number for your zone.
  Reference both issues if a seam crosses packages. A partial PR leaves
  the package open. Maintainers close it after the [completion checks](NEIGHBORHOODS.md#completion-rule-for-every-package).
- Record your contribution terms, feature IDs, terrain assumptions, tagged and estimated heights,
  evidence, checks and unresolved gaps. For model changes run
  `node scripts/check_sources.mjs`, the relevant [Blender and camera checks](.agents/skills/map-open-pty/SKILL.md#4-build-the-smallest-affected-area),
  `npm test` and `npm run build`. Report skipped checks honestly.
- Attach credited renders or a short playable video to the PR showing
  the area from above, two pedestrian views and the landmark up close.
  Check signed-out playback. Keep media, test output, backups and secrets
  out of Git. A documentation or evidence-only change can explain why
  no new scene is shown.
