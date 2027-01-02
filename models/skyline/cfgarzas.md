# Casco Antiguo · Palacio de las Garzas

[Issue #1598](https://github.com/Rolilink/open-pty/issues/1598) · [Editable Blender scene](cfgarzas.blend) · [GLB](cfgarzas.glb) · [Generator](cfgarzas.py) · [Plan](cfgarzas.plan.json) · [Sources](cfgarzas.sources.json)

Two white corner towers with curved gables, urn finials and twisted-column loggias flank a deep tiled eave over a balustraded balcony. Below, a black iron balcony turns both corners in a curve above a triple arcade and a portico on two square columns. The west loggia alone has a varnished wood door, and a row of oval windows runs along Calle 6ta.

The photos used date from 2009 to 2015 and no newer close view was found. Heights were solved from photos and are estimates. The south end of both streets beyond about 30 m, the whole south wall, the court and the east roof are inferred. The mapped terrain climbs about 4.5 m along the side streets where photos show a rise of only about 0.4 m in the first 24 m. The real first-floor balcony runs on to the south end a full storey up. Here it ends about 24 m south of the front on Calle 5a and 26 m on Calle 6ta, where the slab still clears the sidewalk by more than 2.2 m. South of that a string course and shallow guards in front of the French doors replace it, and the last ground-floor grilles are smaller than in reality. The relief over the portico is abstract. Parts marked as inferred follow the materials, rhythm and roofs of the surrounding blocks. They are not observations. Vehicles seen in the photos are left out. Signs are blank panels. Report corrections in [#1598](https://github.com/Rolilink/open-pty/issues/1598).

| Feature | Name | Observed in photos | Inferred |
| --- | --- | --- | --- |
| w301268776 | Palacio de las Garzas | North front complete; east wall up to about 10 m clearly and to 30 m obliquely; west wall up to 11 m clearly and its upper storey to about 30 m; west roof, glazed court and cross-wing gable from a distance | Early end of the first-floor balcony, its railed returns, the string course and the shallow door guards south of it, all caused by the mapped slope; smaller grilles on the climbing street; south ends of both side walls repeat the observed bays, with a plain service door at sidewalk level on each street; a few balcony brackets on Calle 6ta step aside from the arched grilles that the mapped slope pushes up; blind south party wall; east ridge, court roofs, roof room, tank and condensers follow the observed roofs; hall depth and joinery behind the gates are estimates |

## Evidence and placement

The [register](cfgarzas.sources.json) lists 1 OpenStreetMap features, 0 Mapillary photos and 15 Wikimedia Commons photos with dates, creators, links, terms and what each one shows. The photos informed original geometry. The export contains no source photos.

Local origin is -1590 m east, 1790 m south in project coordinates. Its vertical offset is 3.465 m. The highest vertex is 22.33 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#H1-cfgarzas), [the street view](https://rolilink.github.io/open-pty/map/#street-centro-cfgarzas) and [the detail](https://rolilink.github.io/open-pty/map/#street-centro-cfgarzas-detail).

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for the plan step.

```sh
python3 -B scripts/area_plan.py --write --only cfgarzas
.venv-blender/bin/python -B models/skyline/cfgarzas.py
.venv-blender/bin/python -B scripts/check_blender.py cfgarzas
.venv-blender/bin/python -B scripts/native_lod.py --only cfgarzas
node scripts/check_sources.mjs
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
