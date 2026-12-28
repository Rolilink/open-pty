# Open PTY · Metropolitan mapping plan

Six production buckets, 24 work packages. Names mix corregimientos, neighborhoods and recognizable reference points. These are work assignments, not legal boundaries. Use mapped boundaries and feature IDs to deduplicate shared edges. The western extension is part of the Canal Zone workstream. Casco Antiguo owns the historic core and checks its neighboring streets separately.

## Starting point

At checkpoint 02, 75 tiles passed geometry checks and 13 custom landmarks were integrated. Eight camera views were tested on desktop and emulated mobile. Terrain was flat. The 168-tile metro candidate still needed review. The [coverage ledger](QUEUE.md) tracks subsequent builds. A tile count alone does not establish neighborhood completion.

## 1 · Panama North

| ID | Neighborhoods and sectors | First inspection |
| --- | --- | --- |
| N1 | Las Cumbres, Villa Zaita, El Lago | Metro terminus, lake edge, Transístmica |
| N2 | Ernesto Córdoba Campos, Villa María, Gonzalillo | Housing blocks, valley roads and connections to San Miguelito |
| N3 | Alcalde Díaz, La Cabima, Chilibre, San Vicente | Slopes, Parque Norte, Transístmica to the Colón boundary |
| N4 | Caimitillo, Chilibre reservoir edge and surrounding communities | Lake Alajuela shoreline, rural roads, forest limits |

## 2 · Panama East

| ID | Neighborhoods and sectors | First inspection |
| --- | --- | --- |
| E1 | Costa del Este, Santa María, Juan Díaz, Costa Sur | Skyline, tidal channels, stadium district, Corredor Sur |
| E2 | Don Bosco, Versalles, Pedregal, Las Mañanitas | Metro Line 2, connections between both Corredores |
| E3 | Tocumen, airport, 24 de Diciembre, Nuevo Tocumen | Both terminals, airport branch, Pan-American Highway |
| E4 | Pacora, Las Garzas, San Martín, Cerro Azul and Altos de Cerro Azul | River crossings, foothill roads, terrain and vegetation |

## 3 · Panama Center

| ID | Neighborhoods and sectors | First inspection |
| --- | --- | --- |
| C1 | Calidonia, La Exposición, Bella Vista, La Cresta, Marbella, Avenida Balboa | Cinta Costera promenade and bay silhouette |
| C2 | El Cangrejo, Obarrio, Campo Alegre, El Carmen, San Francisco, Punta Paitilla, Punta Pacífica | Tower heights, podiums, Parque Omar and waterfront |
| C3 | Curundú, Betania, El Dorado, La Alameda, Los Ángeles, La Locería, Pueblo Nuevo, Hato Pintado | Vía España, Transístmica and Corredor Norte access |
| C4 | Río Abajo, Parque Lefevre, Chanis, Panamá Viejo, Coco del Mar, Boca la Caja | Ruins, coast, river and eastward road continuity |

## 4 · San Miguelito

| ID | Corregimientos and local reference areas | First inspection |
| --- | --- | --- |
| S1 | Amelia Denis de Icaza, Victoriano Lorenzo, Mateo Iturralde | San Miguelito interchange, Pan de Azúcar and hillside access |
| S2 | Belisario Porras, Belisario Frías | Torrijos Carter, Samaria, stairs and grade changes |
| S3 | Arnulfo Arias, Omar Torrijos | Mano de Piedra, Los Andes, Corredor Norte and Metro Line 1 |
| S4 | José Domingo Espinar, Rufina Alfaro | Villa Lucre, El Crisol, Brisas del Golf and Metro Line 2 |

## 5 · Panama Canal Zone and western extension

| ID | Neighborhoods and sectors | First inspection |
| --- | --- | --- |
| Z1 | Ancón, Cerro Ancón, Balboa, La Boca, Albrook, Amador, Naos, Perico, Flamenco | Port, causeway, Biomuseo, airport and hills |
| Z2 | Puente de las Américas, Farfán, Veracruz access, Panamá Pacífico (Howard), Arraiján Centro | Steel arch and truss, both approaches, airport and continuous Interamericana to the town center |
| Z3 | Corozal, Clayton, Ciudad del Saber, Miraflores, Pedro Miguel, Paraíso, Cocolí | Locks, channel, shorelines, railway and elevation changes |
| Z4 | Puente Centenario, both Vía Centenario approaches, Summit, Gamboa | Cable-stayed span, western route to Arraiján and separate Gamboa road |

Each bridge needs a dedicated model, verified deck profile and bank connections. Inspect from both banks, deck and channel. Test road continuity across the water and avoid duplicate flat road decks. Keep terrain-dependent checks pending until elevation data exists. Verify both western routes without assuming private roads are open.

## 6 · Casco Antiguo and adjoining streets

| ID | Neighborhoods and sectors | First inspection |
| --- | --- | --- |
| H1 | San Felipe, Plaza Mayor, Catedral and surrounding blocks | Church towers, civic façades, narrow street widths |
| H2 | Plaza Bolívar, Teatro Nacional, San Francisco de Asís, Palacio de las Garzas | Rooflines, courtyards and street elevations |
| H3 | Plaza de Francia, Las Bóvedas, Paseo Esteban Huertas, waterfront | Sea wall, paths and peninsula outline |
| H4 | Santa Ana, Avenida Central, Salsipuedes, El Chorrillo, Plaza 5 de Mayo | Historic-core transitions and connection to Cinta Costera III |

## Delivery order

1. **Audit existing work.** Match tile and model IDs to C1–C2, H1–H4 and E1. Record missing blocks and rerender only affected views. Inspect the unverified west edge. Validate the metro candidate before promoting it.
2. **Connect both banks.** Prioritize Z1–Z4. Establish terrain and water levels, then model both bridges in parallel. Check Panamá Pacífico and Arraiján Centro from each approach.
3. **Close the urban gaps.** Complete C3–C4, E1–E3 and S1–S4. Follow Metro lines and both Corredores through tile boundaries.
4. **Finish outer coverage.** Complete N1–N4 and E4, including the Colón boundary and Cerro Azul. Review steep grades, rural density and shorelines. Recheck the entire metropolitan network.

## Completion rule for every package

- Record source date, actual footprint or tile IDs, roads, building counts, landmark IDs, measured versus inferred heights, and missing data. Reuse features across borders.
- Compare at least one overview and two street viewpoints per package with available open references. Record viewpoint coordinates and source links. Identify unobserved streets and uncertain geometry explicitly. Keep credentials, raw reference imagery and temporary captures out of Git.
- Test desktop and phone-size views, navigation, seams, scale, asset size and geometry. Record physical-device testing separately.
- Opus reviews location, provenance and attribution. Fable reviews shape, silhouette and rendering. Fix issues and repeat affected checks. Mark stages separately as planned, generated, modeled, reviewed and published, with commit and outstanding limitations.
- Keep Open PTY independent. Prepare any OpenCities export separately.

## Geographic references

[Municipal district plan](https://dpu.mupa.gob.pa/wp-content/uploads/2025/08/2-ANEXO-1-TOMO-1-PED-marzo-2021.pdf#page=35) · [San Miguelito district profile](https://www.minsa.gob.pa/sites/default/files/publicacion-general/analisis_de_situacion_de_salud_sm_region_de_salud_de_san_miguelito_2024_6.pdf#page=6) · [Panama Canal Authority corridor description](https://pancanal.com/se-inaugura-corredor-logistico-del-canal/).


## Landmark authoring from checkpoint 07

Build each new landmark in local headless Blender with a reproducible
`bpy` generator. Keep the editable `.blend`, named parts, collections,
materials and the optimized viewer export together. Work in metres
with X east, Y north, Z up and the origin at the ground anchor. Export
Y up so Three.js receives X east, Y up, Z south. Preserve source IDs,
credits, estimated dimensions and the public access distinctions.

Reopen the saved native scene and compare its geometry to the export
and the integrated viewer. Reviewers check authorship, rights, placement,
visual fit and cost. The 40 landmarks through checkpoint 06 remain
legacy procedural models pending gradual rework. Record format-only
conversions separately from Blender-authored additions and upgrades.
