# Pedro Miguel · Paradas de la avenida

[Issue #1584](https://github.com/Rolilink/open-pty/issues/1584) · [Z3 walk](../../zones/canal-y-oeste/Z3/) · [Editable Blender scene](pedroparadas.blend) · [GLB](pedroparadas.glb) · [Generator](pedroparadas.py) · [Sources](pedroparadas.sources.json)

The four stop pairs are Esclusas, Mirador, Bomberos and Calle Manzanillo. Eight mapped stops have seats, poles and pads. Only Esclusas-R and Bomberos-R have a roof in this interpretation. The sign faces carry no route information. One Manzanillo pad shifts along the verge to leave the junction clear.

Check the [marked crossing](https://rolilink.github.io/open-pty/map/#street-canal-pedrollegada) on w1256119013 and the [transverse view](https://rolilink.github.io/open-pty/map/#street-canal-pedrosenda). Compare [the shade at Bomberos](https://rolilink.github.io/open-pty/map/#street-canal-pedrobomberos) with [the open view at Mirador](https://rolilink.github.io/open-pty/map/#street-canal-pedroparadasmirador). The avenue retains its original surface and grade. The markings follow the displayed triangles. Confirm the exact extent of paint, curb transitions, vegetation and shelter positions in [#1589](https://github.com/Rolilink/open-pty/issues/1589).

## Evidence and placement

The [register](pedroparadas.sources.json) names the OpenStreetMap features and credits 6 Mapillary frames and 1 Wikimedia Commons photograph. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -10173 m east, -5178 m south in project coordinates. Its vertical offset is 20.13932 m. The highest vertex is 36.53 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z3-pedroparadas), [the approach](https://rolilink.github.io/open-pty/map/#street-canal-pedroparadas) and [the detail](https://rolilink.github.io/open-pty/map/#street-canal-pedroparadas-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
python3 -B scripts/pedromiguel_plan.py --write
.venv-blender/bin/python -B models/skyline/pedroparadas.py
.venv-blender/bin/python -B scripts/check_blender.py pedroparadas
.venv-blender/bin/python -B scripts/native_lod.py --only pedroparadas
node scripts/check_sources.mjs
node --test scripts/pedromiguel_approach.test.js scripts/pedromiguel_display.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
