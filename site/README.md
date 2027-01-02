# Publish the Open PTY atlas

[Public atlas](https://rolilink.github.io/open-pty/) · [Zone index](../zones/) · [3D technical guide](../GUIDE.md)

The landing page has six featured views. It opens on Plaza de Francia in Casco Antiguo. The hero and **City film** open the same five-chapter film on demand. The player also links to the 40-second Plaza de Francia short. The other views keep their short neighborhood tours. Opening a 3D link starts the same Three.js viewer as the local project. Its overview meshes, ground tiles and individual buildings load as the camera moves. The map works under the `/open-pty/map/` subdirectory.

## Update a neighborhood

Edit [areas.json](../zones/areas.json). Match the package ID and corregimientos to [the plan](../NEIGHBORHOODS.md) and the [epic directory](../research/areas.json). Choose an existing camera and a task that one contributor can finish. The public gallery shows locations with a reviewed detailed model. Keep unfinished locations in the issue directory. A zone without selected views has no preview film.

Run `npm run zones` and review the generated Markdown diff. The generator checks all 24 packages and their linked corregimientos and uses [the inspection anchors](../inspections.json) for two local street checks per package. The [scene guide](../zones/FILM.md) follows [city-film.json](city-film.json). Each timestamp links to a nearby place on the 3D map.

## City film

[Panamá en movimiento](https://rolilink.github.io/open-pty/#film) starts in Costa del Este and follows the waterfront to the Canal. Use the chapter buttons to jump to each location. [Plaza de Francia](https://rolilink.github.io/open-pty/#plaza-film) keeps the full scene based on [cababa’s model](https://github.com/Rolilink/open-pty/pull/104) as a separate short. **Explore in 3D** opens the mapped geometry. The cart, passing taxi and characters appear only in the films. The [asset list](city-film.json) identifies four CC0 vessels. See the [scene guide](../zones/FILM.md#model-and-film-credits) for model licenses, terrain credits and film changes.

Keep four files together in the release media directory when updating the site.

| File | Use |
| --- | --- |
| `open-pty.mp4` | Full film at 1920 × 1080, 24 fps with stereo audio |
| `plaza-de-francia.mp4` | Standalone 40-second short at 1920 × 1080, 24 fps with stereo audio |
| `H3.jpg` | Hero and featured view, with room for the live title at the lower left |
| `film-cover.jpg` | Film player, social preview and scene guide |

To change the feature, update the ID, both titles and durations, the short’s start and camera, the alt text and scene times in [city-film.json](city-film.json). Mark the first scene of each chapter with a `chapter` label. Match the short’s title and camera in [areas.json](../zones/areas.json). Update credits in [the zone generator](../scripts/zone_docs.mjs), then run `npm run zones`. Confirm the cover works on a phone and that the tour buttons still open each neighborhood.

## Render media on a workstation

Use Node 24, Chrome, FFmpeg and ffprobe. Run commands from the repository root after `npm ci`. These commands stay local.

```sh
node scripts/balboa_cover.mjs
node scripts/balboa_cover.mjs --bridge
node scripts/gallery.mjs posters
node scripts/gallery.mjs tours
node scripts/gallery.mjs draft
```

The cover script renders a clean 2550 × 1010 view from the bay. Keep the attribution with the image in the README. The gallery renderer skips the featured poster so that regenerating the other views leaves the Blender image intact.

For one zone, append its slug to `posters` and `tours`, for example `node scripts/gallery.mjs tours panama-centro`. Check each view visually. Reject blocked sightlines, unloaded details, duplicate buildings or an incorrect address. Verify the start and end frames as well as the middle. The cameras operate on the 3D scene directly.

Short tours have on-screen labels and no soundtrack. For a map-only release, reuse the approved `media/` directory from the previous Pages release. Point `PTY_MEDIA_DIR` to it or put its contents in `.cache/share/media/`. Keep audio sources, photographs, drafts, tests and credentials out of Git.

The [archived 36-second launch montage](film.json) has a separate renderer. With access to its original OpenAI Sound score, set `PTY_SCORE` to the private WAV and run `node scripts/gallery.mjs launch`. This writes `open-pty-launch.mp4` and `launch-cover.jpg` locally. The Pages build excludes both files.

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
