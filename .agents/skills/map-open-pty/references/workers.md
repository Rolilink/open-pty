# Agent workflows for a neighborhood contribution

[Mapping skill](../SKILL.md) · [Contributor guide](../../../../CONTRIBUTING.md)

### Choose tools by task

You can work alone, use a coding assistant such as Claude Code or Codex,
or divide the work among people and short-lived agents. The
[block harness](../../../../MAPILLARY.md#keep-one-block-in-scope) runs without a
model account or a GPU. Blender and the viewer have their own requirements.
Automatic discovery uses the [reference tools](../../../../MAPILLARY.md#setup).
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

#### Pick your models

The contributor chooses the models from the accounts, budget and hardware
they have. Use their stated choice for every role. If they have not stated
one, use the models already available in the session and say which ones in
the PR.

Match strength to the task. Difficult 3D work, render direction and visual
review need the strongest visual model available, such as Opus or Astra.
Sonnet, Sol, Luna or Terra can handle evidence review. Equivalent tools, a
local model or a qualified person can fill any role. One model can both
build and review if the reviewer starts in a fresh session and built none
of the group. Record the model that did each job in the
[contributor register](../../../../credits/README.md).

A single computer can run one job at a time.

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
See the [mapping skill](../SKILL.md#split-the-work-once)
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
