# Puente Centenario · Torres y tirantes

[Issue #1582](https://github.com/Rolilink/open-pty/issues/1582) · [Z4 walk](../../zones/canal-y-oeste/Z4/) · [Editable Blender scene](centenariotorres.blend) · [GLB](centenariotorres.glb) · [Generator](centenariotorres.py) · [Sources](centenariotorres.sources.json)

Four fans of 32 stays meet two tapered concrete towers in this model. Compare the [west fan](https://rolilink.github.io/open-pty/map/#Z4-centenarioabanico) and the [east fan](https://rolilink.github.io/open-pty/map/#Z4-centenariocable) against the water. At the [median](https://rolilink.github.io/open-pty/map/#street-puentes-centenariotorres-detail), follow the conical sleeves, rail and recessed entrance. From [below](https://rolilink.github.io/open-pty/map/#street-puentes-centenarioperfil), look for the spine, inclined webs and ribs between the overhangs.

## Deck and approach

The two shared carriageways carry six lanes. OSM w147612784 and w147612785 provide the axes in the road layer. The Blender model contributes structure, sockets, lamps and barriers. Engine tile `-7_-4` owns both complete ways. Cable count, profile, sockets, material weathering, support embedment, wire pitch and maintenance openings are modeling estimates. A clear opening in the model gives no assurance of access.

## Estimated woodland

The [approach view](https://rolilink.github.io/open-pty/map/#Z4-centenariobosque) shows a separate [provisional layer](../../public/riberas/-7_-4.json). The generator samples trees inside mapped woodland or ESA WorldCover class 10. It excludes the road corridor, Canal, power lines, existing trees, building footprints and unsuitable grades. The 561 positions are estimates, not a count of observed trees. The [six photographs](../../evidence/riberas.json) show how the road leaves the forest. Verify each bank in [#1588](https://github.com/Rolilink/open-pty/issues/1588).

Use the existing [terrain workflow](../../TERRAIN.md) and pinned Panama extract. Tree generation also requires the ESA WorldCover 2021 v200 N09W081 raster. © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [source and changes](../../SOURCES.md).

## Evidence and placement

The [register](centenariotorres.sources.json) names the OpenStreetMap features and credits 11 Mapillary frames and 2 Wikimedia Commons photographs. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -12632 m east, -6788 m south in project coordinates. Its vertical offset is 31.6 m. The highest vertex is 212.66 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z4-centenariotorres), [the approach](https://rolilink.github.io/open-pty/map/#street-puentes-centenariotorres) and [the detail](https://rolilink.github.io/open-pty/map/#street-puentes-centenariotorres-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 -B scripts/centenario_riberas.py
python3 -B scripts/test_centenario_riberas.py
.venv-blender/bin/python -B models/skyline/centenariotorres.py
.venv-blender/bin/python -B scripts/check_blender.py centenariotorres
.venv-blender/bin/python -B scripts/native_lod.py --only centenariotorres
node scripts/check_sources.mjs
node --test scripts/centenariotorres.test.js scripts/canal_decks.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
