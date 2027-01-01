[Santa Ana](README.md) · [#149](https://github.com/Rolilink/open-pty/issues/149)

# Santa Ana · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Vendela Central · r18298959 · CANAL01

[r18298959](https://www.openstreetmap.org/relation/18298959) · 8.958123, -79.540687 · **hold**

**Observación**

OSM v2 tags a commercial mall with seven levels. The plan shows an inner ring beside pedestrian Avenida Central w147099922. No matched frame is supplied.

**Contraste**

The plan shows an inner ring, and v2 records shop=mall and building:levels=7. The highway=pedestrian tag on w147099922 establishes street use only.

**Decisión de modelado**

Preserve the ring and seven tagged levels. Hold roof cover, upper setbacks, metric height and any public route from Avenida Central through the opening.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature r18298959
~~~

## Estación Central del Ferrocarril · w384048951 · CANAL01

[w384048951](https://www.openstreetmap.org/way/384048951) · 8.960958, -79.540544 · **hold**

**Observación**

OSM v7 records a recessed station footprint, two levels and height=15 m. Frame 15 shows crossing stripes and a partial pale frontage, 16 a broad dark roof edge, and 17 a pitched roof beyond a green enclosure. The station's roof and entrance remain unidentified in these views.

**Contraste**

Trees and glare hide the roof junction in 16. The elevated view in 17 from 92.3 m away cannot tie the pitched roof to the dark edge in 16.

**Decisión de modelado**

Retain the plan and tagged dimensions. Match two footprint returns before assigning the canopy or façade. Hold the crossing-to-entrance route until its endpoints are verified.

- canal01:15 · [Mapillary 1539800556605531](https://www.mapillary.com/app/?pKey=1539800556605531) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.960373, -79.540581 · 64.9 m
- canal01:16 · [Mapillary 982668592987592](https://www.mapillary.com/app/?pKey=982668592987592) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.960542, -79.540112 · 66.2 m
- canal01:17 · [Mapillary 1086599862409258](https://www.mapillary.com/app/?pKey=1086599862409258) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.961394, -79.539828 · 92.3 m

~~~sh
python3 field.py feature w384048951
~~~

## Cinta Costera · w291813505 · CANAL01

[w291813505](https://www.openstreetmap.org/way/291813505) · 8.956972, -79.533144 · **limited**

**Observación**

OSM v9 records a three-lane one-way bridge at layer=1 with foot=no and bicycle=no. Parallel w301498783 also has three lanes and one-way bridge tags. Frames 18 and 20 show divided approaches with vegetation. Frame 19 shows water beyond the left barrier and another roadway to the right.

**Contraste**

The divider is on the right in 18 and on the left in 20. With w301498783 only 13 m away, the three center bearings cannot assign all views to one carriageway.

**Decisión de modelado**

Keep the axes separate and enforce the selected way's access tags. Match barrier sides and travel directions before assigning details. Hold supports, clearances and deck elevations pending a side section. The 0 m display samples give no deck height.

- canal01:18 · [Mapillary 1842533392825269](https://www.mapillary.com/app/?pKey=1842533392825269) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.956896, -79.533049 · 13.5 m
- canal01:19 · [Mapillary 1208955520462790](https://www.mapillary.com/app/?pKey=1208955520462790) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.957012, -79.533224 · 9.8 m
- canal01:20 · [Mapillary 1026853531871413](https://www.mapillary.com/app/?pKey=1026853531871413) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.956918, -79.533360 · 24.5 m

~~~sh
python3 field.py feature w291813505
~~~

## Instituto Nacional de Panamá · w834036097 · CANAL01

[w834036097](https://www.openstreetmap.org/way/834036097) · 8.957571, -79.543157 · **limited**

**Observación**

OSM v3 maps a school site. Frame 21 shows projecting horizontal bands and barred windows beside a dark roof edge. Frame 22 shows a long wall with a high rectangular section. Frame 23 shows a balustrade above a wall, trees and a setback building.

**Contraste**

Frame 22 shows a high rectangular feature through blur, but its depth and whether it is open are unclear. The v3 amenity=school boundary spans several frontages.

**Decisión de modelado**

Keep the site polygon separate from individual buildings. Check wall returns and sidewalk grades on each side. Hold openings, gate locations, storey counts and the height difference across the wall.

- canal01:21 · [Mapillary 1380561229302906](https://www.mapillary.com/app/?pKey=1380561229302906) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.958025, -79.543635 · 72.7 m
- canal01:22 · [Mapillary 1463955344211276](https://www.mapillary.com/app/?pKey=1463955344211276) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.956973, -79.543626 · 83.8 m
- canal01:23 · [Mapillary 825394152250876](https://www.mapillary.com/app/?pKey=825394152250876) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.958037, -79.542379 · 99.9 m

~~~sh
python3 field.py feature w834036097
~~~

## Calle F · w178312151 · CURB01

[w178312151](https://www.openstreetmap.org/way/178312151) · 8.954874, -79.540468 · **hold**

**Observación**

CURB01 frames 114 and 115 distinguish an exposed frontage walk from a roofed approach. Assignment of either treatment to the selected stretch remains unresolved.

**Contraste**

CURB01 frame 114 (2026-06-10) shows an exposed curb walk against a close-set building, but the northwest camera offset may put it on the adjoining north-south leg. CURB01 frame 115 (2026-07-08) is farther east and looks west through a roofed vehicle passage with a constrained edge. There is no shared corner or roof transition to tie the two views to the short east-west station in OSM v7, tagged one-way, one-lane asphalt residential with nearby service ways.

**Decisión de modelado**

Keep the tagged asphalt, lane count and direction. Hold curb, canopy and frontage additions. Check east and west along the short OSM way from both ends and trace any covered approach to its own junction.

- curb01:114 · [Mapillary 1533912431772329](https://www.mapillary.com/app/?pKey=1533912431772329) · [edward](https://www.mapillary.com/app/user/edward) · 2026-06-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.955030, -79.540647 · 26.2 m
- curb01:115 · [Mapillary 2287288765413626](https://www.mapillary.com/app/?pKey=2287288765413626) · [edward](https://www.mapillary.com/app/user/edward) · 2026-07-08 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.954898, -79.539803 · 73.1 m

~~~sh
python3 field.py feature w178312151
~~~

## Avenida Justo Arosemena · w559557077 · CURB01

[w559557077](https://www.openstreetmap.org/way/559557077) · 8.961856, -79.540534 · **limited**

**Observación**

CURB01 frame 117 supports at-grade crossing and signal detail in the junction. CURB01 frame 116 supports a visual grade separation. The frames leave individual crossings, signal assignments and physical connections between levels unresolved.

**Contraste**

CURB01 frames 116 and 117 (both 2024-01-06) view the junction from different levels. Frame 116 looks southwest from behind an elevated parapet onto lower traffic lanes and a planted edge. Frame 117 looks east from street level and shows zebra markings and signal heads, with vehicles obscuring curb landings. OSM v8 tags four asphalt lanes, a separate left sidewalk and a right sidewalk. Nearby crossing nodes and signals are mapped, and the Avenida Balboa viaduct is separately tagged bridge at layer 1.

**Decisión de modelado**

Preserve the mapped sidewalk sides, crossing nodes and viaduct layer. Hold extra connections, curb ramps and exact marking placement. Walk both crossing landings and take a side-on view showing the deck and the lower routes together.

- curb01:116 · [Mapillary 428461150114197](https://www.mapillary.com/app/?pKey=428461150114197) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.962002, -79.540254 · 34.8 m
- curb01:117 · [Mapillary 1632406120823931](https://www.mapillary.com/app/?pKey=1632406120823931) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.961937, -79.540879 · 38.9 m

~~~sh
python3 field.py feature w559557077
~~~

## Avenida Pablo Arosemena · w337459681 · CURB01

[w337459681](https://www.openstreetmap.org/way/337459681) · 8.955188, -79.536467 · **limited**

**Observación**

CURB01 frame 118 supports the inland carriageway edge and planted divider at this station. CURB01 frame 119 corroborates the divider across the pair. Haze and vehicles obscure the sidewalk edge, and the nearby mapped cycle way and stop do not establish a connection through the divider.

**Contraste**

CURB01 frames 118 and 119 (both 2024-01-06) show the same planted divider with the park on opposite sides. Frame 118 shows lanes and a building edge to the right, consistent with the southwest-facing inland carriageway. Frame 119 shows the park to the right and a lane arrow on the opposing approach, consistent with the northeast-facing plaza-side way. OSM v9 maps the inland leg as one-way tertiary and w147110511 as the companion way.

**Decisión de modelado**

Retain both one-way alignments and a shared divider only over the confirmed overlap with issue 147. Keep plaza paths on their own mapped lines. Check the divider ends, sidewalk and crossing from clear pedestrian-side views before adding openings or extending the planting.

- curb01:118 · [Mapillary 1744462952753315](https://www.mapillary.com/app/?pKey=1744462952753315) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.955295, -79.536384 · 14.9 m
- curb01:119 · [Mapillary 1406068260096916](https://www.mapillary.com/app/?pKey=1406068260096916) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.955146, -79.536562 · 11.5 m

~~~sh
python3 field.py feature w337459681
~~~

## Vendela Central · r18298959 · EDGE01

[r18298959](https://www.openstreetmap.org/relation/18298959) · 8.957915, -79.540791 · **hold**

**Observación**

EDGE01 43 (2024-01-06) shows a projecting frontage on the right above a shaded street edge. Lens haze, a tree and stalls obscure the building boundaries and doors. OSM v2 records seven levels and an inner ring. The pedestrian street w147099922 establishes surface circulation only. No entrance, elevated walkway or public passage into the ring is verified.

**Contraste**

EDGE01 43 looks roughly north along the block toward the west edge. The sightline passes adjacent shops before reaching the selected point. No clear sign or corner ties the nearer projection to Vendela Central.

**Decisión de modelado**

Preserve the footprint, inner ring and tagged levels. Hold metric height and façade details pending a clear view across Avenida Central showing the entrance and both adjoining fronts. An overhead view is needed for roof cover and setbacks.

- edge01:43 · [Mapillary 1096954304937842](https://www.mapillary.com/app/?pKey=1096954304937842) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.957476, -79.540673 · 50.3 m

~~~sh
python3 field.py feature r18298959
~~~

## Calle 16 Este · w386983502 · LOCAL01

[w386983502](https://www.openstreetmap.org/way/386983502) · 8.956006, -79.540610 · **hold**

**Observación**

LOCAL01 202 shows a high roadside enclosure in the southward view. LOCAL01 203 shows a raised shopfront walk that curves around a corner. Hold the link between those edges at the selected junction.

**Contraste**

LOCAL01 202 looks south past a corner and a tall enclosure on the right, broadly consistent with the diagram. LOCAL01 203 looks north toward close shopfronts, but neither a shared corner nor the enclosure can be identified with confidence. Different capture years and fixed framing limit comparison with the OSM v7 asphalt reach.

**Decisión de modelado**

Use the pinned street axis and asphalt tag through the junction. Stop before placing an enclosure, curb return or ramp. Verify the same corner from both approaches in current views that show where each curb ends.

- local01:202 · [Mapillary 599581548111201](https://www.mapillary.com/app/?pKey=599581548111201) · [jorge12](https://www.mapillary.com/app/user/jorge12) · 2020-09-04 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.956206, -79.540622 · 22.2 m
- local01:203 · [Mapillary 199330535337655](https://www.mapillary.com/app/?pKey=199330535337655) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-13 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.955920, -79.540608 · 9.5 m

~~~sh
python3 field.py feature w386983502
~~~

## Calle 18 Oeste · w619826346 · LOCAL01

[w619826346](https://www.openstreetmap.org/way/619826346) · 8.953087, -79.542403 · **limited**

**Observación**

LOCAL01 204 shows a narrow raised walk beside a painted wall on the west edge of the bend. LOCAL01 205 shows the same side in reverse, with a pole and vegetation crowding the roadside edge. Both show overhead utility lines.

**Contraste**

LOCAL01 204 looks south along the mapped bend and 205 looks northwest back along it. The pale green block and turquoise frontage switch sides as expected. Both show paving consistent with the OSM v4 asphalt tag.

**Decisión de modelado**

Carry the asphalt around the bend and model the short wall-side curb and walk where visible. Keep the pole at the edge and the lines overhead. Stop at the obscured frontage and verify walk continuity, drainage and grade before extending the treatment.

- local01:204 · [Mapillary 1009391730761582](https://www.mapillary.com/app/?pKey=1009391730761582) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.953313, -79.542446 · 25.5 m
- local01:205 · [Mapillary 403449606011663](https://www.mapillary.com/app/?pKey=403449606011663) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.952941, -79.542298 · 19.8 m

~~~sh
python3 field.py feature w619826346
~~~

## Calle H · w178312163 · LOCAL01

[w178312163](https://www.openstreetmap.org/way/178312163) · 8.956737, -79.543330 · **hold**

**Observación**

LOCAL01 206 shows a pale roadside wall below tree canopy. LOCAL01 207 shows a wall beside wet pavement and temporary objects. Hold the exact wall ends, corner connection and pavement finish.

**Contraste**

LOCAL01 206 looks west-northwest toward an apparent corner and 207 looks southeast along a wall. Heavy blur in both prevents a reliable match to the mapped change in bearing or verification of the OSM v18 concrete surface.

**Decisión de modelado**

Retain the pinned alignment at the junction and hold photo-derived detail there. Verify the turn with clear opposing views that show both curb returns, any crossing or barrier, and the pavement transition before placing walls or changing grade.

- local01:206 · [Mapillary 1170147504124390](https://www.mapillary.com/app/?pKey=1170147504124390) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.956622, -79.543098 · 28.5 m
- local01:207 · [Mapillary 481783617545991](https://www.mapillary.com/app/?pKey=481783617545991) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.956837, -79.543445 · 16.9 m

~~~sh
python3 field.py feature w178312163
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
