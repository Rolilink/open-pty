# Contributor records

[Explore the map](https://rolilink.github.io/open-pty/contributors/) · [Browse changes](changes/) · [Choose a neighborhood](../zones/)

A map entry answers four questions. Who made this version? Which agents helped? Was it a quick pass or a detailed model? Which open photos informed the work?

Each marker links to the underlying records and, for models, the 3D viewer. The map lists released work. Assets on evidence hold stay out of the register. A 2 km survey tile represents the base data. It does not count as a completed neighborhood.

## Include the record in the same PR

1. Finish the geometry and source registers first. Run `npm run credits -- status` from the repository root. It lists changed feature IDs. Use `scene/<id>` for a Blender scene, `district/<OSM id>` for a generated building and `tile/<x>_<z>` for a survey cell.
2. Save a short description in `.cache/entry.json`. Use your public contributor name, the actual date and the appropriate [barrio issue](../research/). The fictional example below uses a historical issue. For new work, use the number on the barrio or locality task. Use `agents: []` if you used no agents. Keep personal emails, keys, account IDs, chat logs, local paths and private prompts out of the record.

```json
{
  "key": "balboa-west-arcade",
  "day": "2026-12-30",
  "by": "example-mapper",
  "issue": 18,
  "summary": "Modeled the shaded passage and repaired the curb at the west entrance.",
  "detail": "detailed",
  "agents": [
    {
      "role": "modeling",
      "agent": "Example tool",
      "model": "Example model",
      "openWeights": "yes",
      "scope": "Arcade roof and supports"
    }
  ],
  "only": ["scene/princesa"]
}
```

3. Use `quick` for a generated pass or a rough model. Use `detailed` when you have modeled and checked site-specific geometry. Include every participating agent, including research and review. Roles are `modeling`, `research`, `rendering`, `coordination` and `review`. Record the tool, actual model, and `openWeights` as `yes`, `no` or `unknown` for each role. Local hosting, cost and open-source software alone do not establish the availability of model weights. Use the optional `scope` for a part such as the trees, roof or windows. Do not guess a version.
4. Use a separate entry for each group with different credits, participants, scope or detail. The optional `only` list limits the entry to named, changed features. Omit it to include **all** remaining changes. Give entries unique keys. Run the following commands.

```sh
npm run credits -- record .cache/entry.json
npm run credits
node scripts/check_sources.mjs
npm test
```

5. Commit the generated `credits/changes/<key>.json` with the model, its source record and any new picture metadata. Include the map link `https://rolilink.github.io/open-pty/contributors/#scene/princesa` with the correct feature ID in the PR. Check the person, agents, weight status and picture credits in the preview. If the same asset changed upstream, rebase, inspect the new geometry and regenerate only your unmerged entry. Leave previous contributions in place.

## Reference photos

Use the [automatic discovery and licensing workflow](../.agents/skills/map-open-pty/SKILL.md). Register approved visual references in the scene's sibling `.sources.json` file. For a street block use the `photos` array of its registered evidence file. Record the exact Commons file page and revision, digest, title, author, date, license, terms, credit and intended use. Mark whether an image documents the site, a neighboring structure or the general setting. Never substitute an unrelated nearby image.

Run `python3 scripts/credit_pictures.py` when adding new approved Commons photos. It reads only the existing eligible source records. It verifies the version against a SHA-1 or SHA-256 digest, checks the license, and saves thumbnail URLs in [pictures.json](pictures.json). Review the links and their terms before publication. The browser requests the credited preview from Wikimedia Commons when selected. A missing or ineligible preview stays a link. Keep raw photos, downloaded thumbnails, tokens, screenshots and caches out of both Git branches.

Run `npm run pages` with the approved media directory, then `npm run check:credits`. The [site guide](../site/README.md) covers release steps. The production build resolves PR links from merged history. A draft or archive without Git metadata links directly to its change file.

### Shared photographs

Cite the source in every model it informed. The register counts a verified Commons file once when older SHA-256 and newer SHA-1 records refer to the same image. Both models keep their own source notes. The shared entry retains both digests. Check the exact file version, creator and license if the build reports conflicting credits. A similar title or nearby camera position alone cannot establish a match.

## Reading old records

[The initial import](baseline.json) records the public author of the contributing commit, using the merge's contributing parent when available. It follows individual Blender file changes, checks generated meshes separately within shared tiles and keeps the first and most recent survey revisions. The name Open PTY identifies a project commit without an individual name. Creation and later changes remain distinct.

The nine recent sites from PRs 60 through 64 have recorded modeling and independent visual review roles. For earlier versions without a model identity the maintainer suggested Astra. The label **assumed** identifies this historical default. It carries no model version or confirmed weight status. To correct a historical attribution, document the evidence in a PR and update [the correction file](corrections.json). Each item names the `feature`, the original 40-character `commit`, the supporting `pr` number, the corrected public `by` name and the `agents` array. The change applies only to that feature at that revision. New work must declare its actual tools.

The initial detail classification is based on the type of asset. A detailed scene can still contain estimated dimensions. Base tiles and generated district buildings start as quick. Later entries declare the level explicitly. Survey coverage, model attribution, photo licenses and accuracy are separate.

## Rights and reuse

Map geometry and coordinates © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Open PTY's original code and contributor declarations follow the [project terms](../GUIDE.md#coverage-and-attribution). Reference photos retain their individual terms and credits. The gallery uses unmodified Commons-hosted previews, with the author, source and license beside each image. Model weights and their licensing are separate from the licenses for the geometry, photographs, map data and code.

## Check for an existing model

Search the [street survey](https://rolilink.github.io/open-pty/contributors/survey.html) by OSM ID before creating a model. The coverage layer counts parent footprints. Multiple footprints can lead to the same model record. A site with no linked model still belongs to the base map. The site builds this layer from the versioned street inventory and the current records. Open the contributor link to inspect the agent, weight status, credits and reference photos.

## Link the three street views

For each new [street model](../models/streets.json), add its OSM key to [the camera index](../models/street_views.json). Use the public name or a descriptive label if the survey has no name. The `above` value `C2-madison` selects the roof view and links it to `street-centro-madison` and `street-centro-madison-detail`.

Keep those three positions in [the viewer](../src/main.js). Check the [Godot export](../examples/godot) and browser preview on the same revision. The contributor page reads the index at build time.

## Record a partial frontage

The [Hilton record](https://rolilink.github.io/open-pty/contributors/#district/w1221217345) covers the podium and entrance between Waters and BICSA. It shares the existing district geometry. The survey counts the single parent, whose floor count stays unknown. [The first block PR](https://github.com/Rolilink/open-pty/pull/62) remains in the history with its own agents. The next change credits the person and tools that added the Blender entrance and photo links.

When refining it, keep the same district ID. Update [the plan](../models/frontages/hilton.json), keep the licensed photographs in the [source register](../models/frontages/hilton.sources.json), run the Blender generator, and record the change with the usual credit command. A new camera link or a frontage does not establish a floor count. Check the **Street survey** link from each building’s 3D details. For ordinary base geometry, **Base survey credits** identifies the tile author without implying anyone modeled that specific property by hand.
