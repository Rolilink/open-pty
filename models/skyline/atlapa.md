# Enlace de Atlapa

[Blender](atlapa.blend) · [GLB](atlapa.glb) · [Plan](atlapa.plan.json) · [Evidence](atlapa.sources.json) · [Camera links](../../zones/panama-centro/C4/README.md#enlace-de-atlapa)

Two opposing links run side by side over Avenida Cincuentenario, two lanes of Corredor Sur in each direction and the local return loop. The eastbound road curves away toward the bay. The short exit to the north crosses two local roads. A separate low opening continues the southern road along the shore.

The scene replaces 14 base-map ways. The length below counts each directed way separately, so a shared bridge contributes both traces.

| Part | Ways | Length |
| --- | ---: | ---: |
| Bridge ways, including the paired crossing | 4 | 810.60 m |
| Approaches, including the return loop | 8 | 1,662.47 m |
| Ground-level roads below the crossings | 2 | 751.25 m |
| Total | 14 | 3,224.32 m |

## Evidence and limits

The [inventory](../../scripts/atlapa_plan.py) reads 28 OpenStreetMap features from the pinned 26 December 2026 extract. Each simplified tile line must be an ordered subset of the full source line with the same endpoints. The detailed model uses all mapped bends. The two existing Corredor Sur carriageways remain in the [corridor project](../../CORREDORES.md).

Thirty [Mapillary photographs](atlapa.sources.json) by kaart_1, kaart_2, kaart5 and Factoz from 2024 and 2026 show the upper deck and the roads below. Compare the [underside](https://www.mapillary.com/app/?pKey=391532390089492), [median markers](https://www.mapillary.com/app/?pKey=1173492737431738), [waterfront split](https://www.mapillary.com/app/?pKey=863222058898992) and [north approach](https://www.mapillary.com/app/?pKey=461810976418993). The photo register includes the precise capture, author, date, license and use. All photos are [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The model uses original geometry and unlettered panels.

The positions of individual piers, structural sections, widths, profiles, light poles, 41 palms and 11 other trees are estimates. The seven grass parcels are mapped. Their terrain follows the processed elevation grid. The visible clearances are useful for checking this model only. Do not use the scene to plan vehicle clearance or legal turns. The nearby buildings have separate owners.

## Rebuild

Use the [project environment](../../BLOCKS.md). The plan command defaults to the ignored cache for comparison. Use `--write` only to replace the checked-in inventory. The modeling commands require the project Blender 5.3.1 Python environment.

```sh
python scripts/atlapa_plan.py --pbf .cache/panama-latest.osm.pbf
python models/skyline/atlapa.py
python scripts/native_lod.py --only atlapa
python scripts/check_blender.py atlapa
node --test scripts/atlapa.test.js scripts/east.test.js
```

Compare the printed placement against [models/native.json](../native.json). Verify the eight joins, screen coverage and sightlines from the upper and lower roads together. The tests sample each span and ramp at the center and one metre to each side. Five longitudinal lines beneath the bridges check the modeled openings. The same checks run against the GLB and both distance meshes.

Plan © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. See [source notices](../../SOURCES.md#atlapa-interchange) for imagery and Copernicus terrain credits.
