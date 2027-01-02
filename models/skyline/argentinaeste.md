# El Cangrejo · Más frentes de Vía Argentina

[Issue #657](https://github.com/Rolilink/open-pty/issues/657) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](argentinaeste.blend) · [GLB](argentinaeste.glb) · [Generator](argentinaeste.py) · [Plan](argentinaeste.plan.json) · [Sources](argentinaeste.sources.json)

Compare 24 more fronts from the glass hotel with its red awning to the white tower above the steps at Vía España. Look for the mustard balconies over the corner café, the blue parapets along the median, the orange fins, the perforated terrace wall and the low tile-roofed restaurants between the towers, and the banyan with hanging roots behind the chain-link fence.

Every building has a storey tag and a mapped outline. Fourteen fronts are well covered by photos, eight partly. The chalet w383860909 and the brick front w1349413090 are mostly estimates. Rear walls, roofs and the upper floors of the towers repeat what the photos show lower down. Two canopies reach about 5 m in the photos and stop at 2.5 m here to keep the sidewalk free. Two lattice masts beside w382553056 are not mapped and were added in simple form. Signs are blank panels. The fence w1349106591 follows its mapped line. The banyan stands beside it by eye, and its height and spread are estimates. Report corrections in [#657](https://github.com/Rolilink/open-pty/issues/657).

## Evidence and placement

The [register](argentinaeste.sources.json) lists 24 OpenStreetMap features and 68 Mapillary photos with dates, creators, links, terms and what each one shows. The photos are from January 2024. Some panoramas sit 10 to 14 m off along the avenue and were fitted to the façades by eye. The photos informed original geometry. The export contains no source photos.

Local origin is -600 m east, -2060 m south in project coordinates. Its vertical offset is 16.824 m. The highest vertex is 74.78 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-argentinaeste), [the blue and ochre balconies](https://rolilink.github.io/open-pty/map/#street-centro-argentinaeste), [the glass hotel](https://rolilink.github.io/open-pty/map/#street-centro-argentinaeste-detail), [the mustard balconies](https://rolilink.github.io/open-pty/map/#street-centro-argentinaestecafe), [the tower steps](https://rolilink.github.io/open-pty/map/#street-centro-argentinaestetorre), [the banyan and fence](https://rolilink.github.io/open-pty/map/#street-centro-argentinaestehigueron).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_calles_plan.py --write
.venv-blender/bin/python -B models/skyline/argentinaeste.py
.venv-blender/bin/python -B scripts/check_blender.py argentinaeste
.venv-blender/bin/python -B scripts/native_lod.py --only argentinaeste
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
