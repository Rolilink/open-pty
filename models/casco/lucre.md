# Villa Lucre · Metro de Panamá · Línea 2

[Editable Blender scene](lucre.blend) · [Generator](lucre.py) · [Viewer GLB](lucre.glb) · [Tests](lucre.test.js)

The centre at **9.03714035, −79.481395725** is the mean of the four end
corners of the station roof. It projects to city X **4245.20**, Z **−7425.79**
in tile `2_-4`. The scene uses metres from local grade, X east, Y north and
Z up. The GLB uses X east, Y up and Z south. The long axis points 31.47065°
north of east. Apply only translation in the viewer.

## Plan and evidence

Plan data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0, from the local 26 December 2026
[Geofabrik Panamá extract](https://download.geofabrik.de/central-america/panama.html).
The generator uses rounded metric offsets from the source ways. It preserves
the skewed end faces and wider shoulders of the 98.7 m station.

| Host action | Mapped features |
| --- | --- |
| Replace these four buildings | [w684868252 station](https://www.openstreetmap.org/way/684868252), [w1324872922 bridge](https://www.openstreetmap.org/way/1324872922), [w1324872923 NW entrance](https://www.openstreetmap.org/way/1324872923), [w1324872924 SE entrance](https://www.openstreetmap.org/way/1324872924) |
| Suppress only these pedestrian segments | [1324872925 steps](https://www.openstreetmap.org/way/1324872925), [1324872927 crossing](https://www.openstreetmap.org/way/1324872927), [1324872928 steps](https://www.openstreetmap.org/way/1324872928) |
| Retain ground connections and separate bridge | [1324872926](https://www.openstreetmap.org/way/1324872926), [1324872929](https://www.openstreetmap.org/way/1324872929), [1262271864](https://www.openstreetmap.org/way/1262271864) |
| Keep both host tracks | [w684868237](https://www.openstreetmap.org/way/684868237), [w618627370](https://www.openstreetmap.org/way/618627370) |
| Platform alignment references | [w684887081](https://www.openstreetmap.org/way/684887081), [w684887082](https://www.openstreetmap.org/way/684887082) |

The [Villa Lucre station article](https://es.wikipedia.org/wiki/Villa_Lucre_%28estaci%C3%B3n%29)
by Wikipedia contributors records the 25 April 2019 opening, two tracks and
two platforms above Avenida Domingo Díaz.

Pty-lead supplied visual observations from two public Mapillary views.
[kaart_1, 7 January 2024](https://www.mapillary.com/app/?pKey=1908406926288894)
informed the pale pavement, open rails and shallow red cover alongside
the steps. [kaart_2, 5 January 2024](https://www.mapillary.com/app/?pKey=733491965407450)
informed the paired round median columns and reddish access roof.
[Mapillary image licence, CC BY-SA 4.0](https://help.mapillary.com/hc/en-us/articles/115001770409-CC-BY-SA-license-for-open-data).
For the barrel vault, teal roof lights, screens and platform markings the
analogue is José Chuito’s [24 de Diciembre Line 2 platforms, 19 February 2026](https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_24_de_Diciembre_L2_-_2026_%28Andenes%29.jpg)
([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). That station
provides a design reference only. All geometry and finishes were authored
here. No photographs, textures or logos are embedded.

## Heights and access

**23.20 m is a model estimate.** The station way has no surveyed height.
The host supplies level terrain at 12.94 m with pad radii 145/235 m,
a 58 m pier exclusion and two 3.35 m wide, 1.60 m deep slabs topped at
+12 m above grade. The station includes bearings at +10.40 m. Both
platform edges follow the mapped bends with a 1.88 m offset from track
centrelines. Estimated platform level is +13.04 m. The canopy springs
at +17.94 m and rises 5.26 m to the crown.

The layer 1 pedestrian link passes below both layer 2 tracks. Its estimated
walking surface is +6.65 m, underside +6.03 m and cover top +9.88 m.
NW steps run directly to the sidewalk. SE access turns on a short apron.
The NW entrance narrows toward grade to clear the rendered road.
The two internal flights, inclined lanes, pier spacing, bracing, colours,
step counts and roof sections are illustrative. No accessibility or
engineering specification is implied.

## Reproduce and check

From the project root, with Python 3.13 and Blender Foundation bpy 5.3.1
in background mode, run the following. Regeneration replaces both assets.

```sh
.venv-blender/bin/python -B models/casco/lucre.py
node --test models/casco/lucre.test.js
```

The native file has five collections, 80 named mesh objects and 16 finishes
with matching diffuse and Principled colours. The generator reopens the
saved scene, checks closed edges and metric bounds, then batches a copy by
paint, glass, concrete and metal with vertex colours. It reimports the GLB
and compares all world triangles to 0.1 mm, surface area, bounds and palette.
Both files pass path checks. No backup file is generated.

| Level | Native selection | Triangles | Crown |
| --- | --- | ---: | ---: |
| Far | Omit `Near ` and `Mid ` | 980 | 23.20 m |
| Mid | Omit `Near ` | 4,356 | 23.20 m |
| Near | All parts | 15,252 | 23.20 m |

Projected triangle unions at 2 mm precision gave 97.2% intersection over
union against the four footprints and 99.5% far versus near. Far retained
99.98% of the near projection above 17 m. Three.js tests check all eight
roof corners, stair thresholds, 156 treads, the crossing, bearings and
two clear 3.35 m rail corridors from +10.41 to +18 m. Local viewer checks
found 20 rail samples at +12 m, the closest host pier at 71.89 m and
0.34 m minimum sampled clearance from low station vertices to mapped
carriageways at least 4 m wide. Inspected the integrated views
`#S4-lucre`, `#S4-entry` and `#S4-avenue`, then both refined entrances and
the east crossing in the exported GLB. No inspection stills were retained.
