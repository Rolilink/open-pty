# Centro de Visitantes de Miraflores

[Issue #1578](https://github.com/Rolilink/open-pty/issues/1578) · [Z3 walk](../../zones/canal-y-oeste/Z3/) · [Editable Blender scene](mirador.blend) · [GLB](mirador.glb) · [Generator](mirador.py) · [Sources](mirador.sources.json)

## Approach the visitor centre

The [covered stairs](../skyline/miraloma.md) meet two doors at a modeled 20.21 m. Look up at the arch and return glazing, then walk around to the viewing galleries facing the lock. The upper gallery continues across the setback seen in plan. Its overhang, canopy, deep reveals, landing, guardrails and door arrangement are estimates. The cinema and hillside have independent editable scenes. Check the lower entrance, upper landing and water side together after any change.

Replace [w388289618 v2](https://www.openstreetmap.org/way/388289618/history/2)
only in tile `-4_-2`. The museum [n1538872772 v10](https://www.openstreetmap.org/node/1538872772/history/10)
identifies the site. The eight-corner public building polygon covers
1,661.72 m². Place the origin at its centroid, latitude 8.997135280315572,
longitude −79.59106676152072, city X −7814.998564 and Z −3001.189138 m.
The −44.507876° rotation is baked in. Blender axes are east, north, up,
and GLB axes east, up, south in metres.

The projected ground surface before the pad adjustment ranged from 6.71 to 8.39 m across the footprint. Neither height nor level count was given in the extract. The 32 m height is illustrative. The northeast bay marks the entrance in this reconstruction.

## Evidence and placement

The [register](mirador.sources.json) names the OpenStreetMap features and credits 6 Mapillary frames and 3 Wikimedia Commons photographs. Photo dates, creators, links, terms and observations are recorded per item. These views informed original geometry. The export contains no source photos.

Local origin is -7814.998564 m east, -3001.189138 m south in project coordinates. Its vertical offset is 7.86 m. The highest vertex is 39.86 m in the scene. Heights are estimates. The [elevation source and grade adjustments](../../SOURCES.md) do not imply a surveyed door or roof level.

## Earlier colour study


© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[Geofabrik Panama 2026-12-26](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Projected and
inset the plan. Credit public produced works and offer publicly used
derivative databases or qualifying changes under ODbL.

- [08-130Centro de Visitantes](https://commons.wikimedia.org/wiki/File:08-130Centro_de_Visitantes_-_Flickr_-_Salvador.C.jpg)
  by Salvador.C, 26 June 2010, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/).
  FlickreviewR confirmed the [Flickr grant](https://www.flickr.com/photos/85985753@N04/8031721158/)
  on 29 September 2012.
- [Miraflores Visitors Center at the Panama Canal](https://commons.wikimedia.org/wiki/File:Miraflores_Visitors_Center_at_the_Panama_Canal.JPG)
  by MusikAnimal, 9 February 2013, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
  Own work and grant by the original uploader.

Both original files matched Commons SHA-1 values and byte counts.
The [register](mirador.sources.json) includes revisions, SHA-256 and
licence obligations. For this first study, only aggregate colour and contrast statistics were
used for warm exterior and darker glazing choices. No image coordinates,
tracing, retained media or textures. Preserve attribution, notices and
licence links and mark changes. Distributed adaptations of MusikAnimal's
photograph require the same or a compatible licence.

## Inspect or regenerate

Open [the overview](https://rolilink.github.io/open-pty/map/#Z3-mirador), [the approach](https://rolilink.github.io/open-pty/map/#street-canal-mirador) and [the detail](https://rolilink.github.io/open-pty/map/#street-canal-mirador-detail). These camera IDs also identify the three Godot viewpoints.

From the repository root, use the [Blender environment](../../.agents/skills/map-open-pty/SKILL.md) and the OSM Python environment with the pinned extract for any survey step.

```sh
.venv-blender/bin/python -B models/casco/mirador.py
.venv-blender/bin/python -B scripts/check_blender.py mirador
.venv-blender/bin/python -B scripts/native_lod.py --only mirador
node scripts/check_sources.mjs
node --test scripts/miraflores_arrival.test.js
```

Update the [contributor record](../../credits/) if the geometry or evidence changes. Follow the [layer licenses](../../LICENSING.md) when sharing the data, script or artwork.
