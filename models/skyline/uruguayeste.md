# Bella Vista · Calles 47, 48 y 49

[Issue #655](https://github.com/Rolilink/open-pty/issues/655) · [C2 walk](../../zones/panama-centro/C2/) · [Editable Blender scene](uruguayeste.blend) · [GLB](uruguayeste.glb) · [Generator](uruguayeste.py) · [Plan](uruguayeste.plan.json) · [Sources](uruguayeste.sources.json)

Walk Calles 47, 48 and 49 Este past 22 more plots. Look for the black metal canopy lined with timber over the corner café, the pavilion behind brown slats, the white block with open galleries and a wavy fin, the club with a glass terrace, the painted gateway, the white hoods of the parking podium and the finned corner stair of the 23-storey tower.

Seventeen fronts are well covered by photos. Most sides, backs and roofs are estimates. The shaft above the podium w146804086, the rear of w382328032 and most of w108848617 are estimates because the photos do not show them. The mapped houses w383665946, w383665947 and w383665948 are gone in the photos, so a gateway and two open lots stand there. The eave of w146803723 measures about 7 m against a 6 m tag. The fence and driveway gap in front of w383654384 and the guard booth beside w146803171 were placed from fitted photo cameras, good to about 1 m. Ground between the sidewalk and some set-back plots is not modeled. Vehicles seen in the photos are left out. Signs are blank panels. Report corrections in [#655](https://github.com/Rolilink/open-pty/issues/655).

## Evidence and placement

The [register](uruguayeste.sources.json) lists 22 OpenStreetMap features and 35 Mapillary photos with dates, creators, links, terms and what each one shows. Most photo positions were 2 to 15 m off and were fitted to mapped corners. Plan positions read from them are good to about 0.5 m and heights to about 10%. The photos informed original geometry. The export contains no source photos.

Local origin is -600 m east, -850 m south in project coordinates. Its vertical offset is 5.999 m. The highest vertex is 77.05 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#C2-uruguayeste), [the black canopy](https://rolilink.github.io/open-pty/map/#street-centro-uruguayeste), [the slatted pavilion](https://rolilink.github.io/open-pty/map/#street-centro-uruguayeste-detail), [the club on Calle 48](https://rolilink.github.io/open-pty/map/#street-centro-uruguayestecuarentayocho), [the hooded podium on Calle 47](https://rolilink.github.io/open-pty/map/#street-centro-uruguayestecuarentaysiete).

The scene is built with [street_kit.py](../../scripts/street_kit.py) and [street_fronts.py](../../scripts/street_fronts.py). From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/centro_calles_plan.py --write
.venv-blender/bin/python -B models/skyline/uruguayeste.py
.venv-blender/bin/python -B scripts/check_blender.py uruguayeste
.venv-blender/bin/python -B scripts/native_lod.py --only uruguayeste
node scripts/check_sources.mjs
node --test scripts/blocks.test.js scripts/east.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
