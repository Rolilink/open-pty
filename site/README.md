# Publish the Open PTY atlas

[Public atlas](https://rolilink.github.io/open-pty/) · [Zone index](../zones/) · [3D technical guide](../GUIDE.md)

The landing page uses five rendered building views. It requests a film only when someone selects a tour. Opening a 3D link starts the same Three.js viewer as the local project. Its overview meshes, ground tiles and individual buildings load as the camera moves. The map works under the `/open-pty/map/` subdirectory.

## Update a neighborhood

Edit [areas.json](../zones/areas.json). Match the package ID and corregimientos to [the plan](../NEIGHBORHOODS.md) and the [epic directory](../research/areas.json). Choose an existing camera and a task that one contributor can finish. The public gallery shows locations with a reviewed detailed model. Keep unfinished locations in the issue directory. A zone without selected views has no preview film.

Run `npm run zones` and review the generated Markdown diff. The generator checks all 24 packages and their linked corregimientos and uses [the inspection anchors](../inspections.json) for two local street checks per package. The film transcript follows [film.json](film.json).

## Render media on a workstation

Use Node 24, Chrome, FFmpeg and ffprobe. Run commands from the repository root after `npm ci`. These commands stay local.

```sh
node scripts/balboa_cover.mjs
node scripts/balboa_cover.mjs --bridge
node scripts/gallery.mjs posters
node scripts/gallery.mjs tours
node scripts/gallery.mjs draft
```

The cover script renders a clean 2550 × 1010 view from the bay. Keep the attribution with the image in the README. The launch film has its own poster on Pages.

For one zone, append its slug to `posters` and `tours`, for example `node scripts/gallery.mjs tours panama-centro`. Check each view visually. Reject blocked sightlines, unloaded details, duplicate buildings or an incorrect address. Verify the start and end frames as well as the middle. The cameras operate on the 3D scene directly.

The 36-second launch film uses an original instrumental made for Open PTY with OpenAI Sound. It has no dialogue. Short tours have on-screen labels and no soundtrack. For an authorized film rebuild, supply the original private WAV using `PTY_SCORE` and run `node scripts/gallery.mjs launch`. Keep the score, source photographs, drafts, test media and credentials out of Git. A map-only release can reuse the approved media directory from the previous Pages release. Use `PTY_MEDIA_DIR` to select it, or place the published files in `.cache/share/media/`.

## Community film

[Puente de las Américas](https://rolilink.github.io/open-pty/#bridge-film) uses the same player. Gilberto Ramos (cpu-16) shared [the film and its credits in PR #532](https://github.com/Rolilink/open-pty/pull/532#issuecomment-8272757715). The site streams his GitHub attachment when a visitor opens the film. Keep the original source link and film credits together. The model's license does not establish the terms for the separate film.

The `--bridge` option renders `americas-bridge.jpg` from the full Open PTY bridge model at 1280 × 720. Keep that poster in the release media directory. The site and README use the same still. Do not add the film, a signed redirect URL or any film frames to the build.

## Contributor map

The [map](https://rolilink.github.io/open-pty/contributors/) is built separately under `contributors/`. It loads its own geographic index on demand and requests the selected photo from Wikimedia Commons. The gallery and 3D viewer do not download the index on startup. Run `npm run credits` before release and `npm run check:credits` after building. For a published release run `npm run check:credits -- --public` too. The [versioned register](../credits/README.md) explains source verification and historical corrections.

## Test and publish

```sh
npm test
npm run pages
npm run check:pages
```

The build uses relative asset URLs, validates the film streams and copies only named files and the Vite release to `.cache/pages/`. It includes the detailed [credits](../GUIDE.md#coverage-and-attribution) and the [scene register](https://rolilink.github.io/open-pty/map/scenes/credits.json). The preview check opens an isolated local server under the same project path. It checks mobile and desktop navigation, each issue, film playback, the 3D map and additional tile requests after a camera change.

For a reviewed release, the maintainer publishes the contents of `.cache/pages/` at the root of the separate `gh-pages` branch. Leave `.nojekyll` in place. Keep the release commit tied to the corresponding source revision on `main`. Never publish the entire project or cache. The website branch contains the distribution only. After GitHub Pages reports success, run `npm run check:pages -- --public` and compare the media digests in [release.json](https://rolilink.github.io/open-pty/release.json).
