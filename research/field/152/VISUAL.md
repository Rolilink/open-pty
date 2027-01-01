[Veracruz](README.md) · [#152](https://github.com/Rolilink/open-pty/issues/152)

# Veracruz · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Panamerica Corporate Center · r21789689 · CANAL01

[r21789689](https://www.openstreetmap.org/relation/21789689) · 8.920883, -79.607012 · **hold**

**Observación**

OSM maps Panamerica Corporate Center as an industrial land-use relation and lists w1244959084 as a nearby service road. The sample leaves buildings, vegetation and access points unresolved.

**Contraste**

The v1 landuse=industrial relation fills the crop. Service way w1244959084 at 9.3 m from center gives no boundary or entrance evidence.

**Decisión de modelado**

Preserve relation members and road geometry. Check separate building and woodland outlines. Hold clearing, fences, warehouse shapes and entrances pending boundary views.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature r21789689
~~~

## UTP Escuela de Aviación y Logística · w832307225 · CANAL01

[w832307225](https://www.openstreetmap.org/way/832307225) · 8.936400, -79.592381 · **hold**

**Observación**

OSM identifies the UTP Escuela de Aviación y Logística site and nearby one-way service road w1261944902. The plan marks vegetation near the site edge. This sample has no matched frontage view.

**Contraste**

The v2 amenity=university outline and addr:street tag cannot locate a gate. The nearest service road is 6.5 m from the sample center.

**Decisión de modelado**

Keep site and road separate. Verify building footprints, gate nodes and pedestrian approaches before assigning massing or access. Hold airside connections.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w832307225
~~~

## Carretera Presidente Roberto Francisco Chiari Remón · w1263935205 · CANAL01

[w1263935205](https://www.openstreetmap.org/way/1263935205) · 8.956653, -79.602266 · **limited**

**Observación**

OSM v4 maps a three-lane one-way motorway bridge at layer 1. Nearby w837449523 is a two-lane reversible bridge. Frame 45 shows barriers and a distant crossing. A bus partly obscures columns against a wooded slope in 46. The older frame 47 shows a concrete structure alongside the road and a covered slope.

**Contraste**

Frame 47 was taken south of the target in June 2022. Its roadside span cannot be matched to the January 2024 works in 45–46 amid six mapped bridges.

**Decisión de modelado**

Check directed continuity with w1263935204 independently of w837449523. Preserve Río Velásquez culvert w837449521 at layer -1. Hold span identity, piers, clearance and pedestrian links.

- canal01:45 · [Mapillary 711031847682598](https://www.mapillary.com/app/?pKey=711031847682598) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.956664, -79.602438 · 19.0 m
- canal01:46 · [Mapillary 7614965198546772](https://www.mapillary.com/app/?pKey=7614965198546772) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-10 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.956589, -79.602164 · 13.2 m
- canal01:47 · [Mapillary 7641728339201900](https://www.mapillary.com/app/?pKey=7641728339201900) · [uriel13](https://www.mapillary.com/app/user/uriel13) · 2022-06-28 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.956450, -79.602273 · 22.4 m

~~~sh
python3 field.py feature w1263935205
~~~

## Panamá Pacifico · n11806852399 · CANAL01

[n11806852399](https://www.openstreetmap.org/node/11806852399) · 8.951997, -79.589357 · **limited**

**Observación**

January 2024 frames 48–49 show concrete columns, projecting reinforcement and temporary platforms. Frame 50 is largely obscured. OSM v4 marks a Línea 3 stop_position with construction=station at the alignment of layer 1 viaduct w1271397042. Same-name stop n12201365640 is 5.3 m away.

**Contraste**

A 0 m offset to w1271397042 gives plan coincidence only. Frames 48–49 cannot assign the visible works to one of the two stop positions.

**Decisión de modelado**

Retain both stop nodes and check membership against w1271397042 and w1318362661 separately. Hold station count, finished roof, platform limits, stairs and ground connections for a current profile and approach view.

- canal01:48 · [Mapillary 301642966244945](https://www.mapillary.com/app/?pKey=301642966244945) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.951860, -79.589548 · 25.9 m
- canal01:49 · [Mapillary 502400215447277](https://www.mapillary.com/app/?pKey=502400215447277) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.951704, -79.589270 · 33.7 m
- canal01:50 · [Mapillary 350772584448718](https://www.mapillary.com/app/?pKey=350772584448718) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.952166, -79.589645 · 36.8 m

~~~sh
python3 field.py feature n11806852399
~~~

## Avenida Poinciana · w1261939237 · CURB01

[w1261939237](https://www.openstreetmap.org/way/1261939237) · 8.938036, -79.590754 · **hold**

**Observación**

CURB01 frame 132 shows the planted main-road edge in profile and CURB01 frame 133 shows the main-road alignment and markings. The Poinciana arm's verge, surface and corner detail remain unresolved.

**Contraste**

CURB01 frame 132 (2024-01-06) shows a side view across pavement to palms and a grass edge from south of the junction. CURB01 frame 133 (2024-01-06) looks along a marked road with broad grass from north of it. The map places both cameras on the north-south corridor near Avenida Panamá Pacífico, while the selected OSM v1 residential arm runs east. Haze obscures the corner and the station cannot be located in either view.

**Decisión de modelado**

Retain Poinciana's mapped alignment and residential class with unspecified surface. Get a view east from the junction and a westward view from the arm that shows both curb returns and the pedestrian edge.

- curb01:132 · [Mapillary 1854079065092261](https://www.mapillary.com/app/?pKey=1854079065092261) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.937927, -79.590918 · 21.7 m
- curb01:133 · [Mapillary 1519738478943420](https://www.mapillary.com/app/?pKey=1519738478943420) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.938278, -79.590923 · 32.6 m

~~~sh
python3 field.py feature w1261939237
~~~

## Avenida Hendrikson · w30904785 · CURB01

[w30904785](https://www.openstreetmap.org/way/30904785) · 8.918715, -79.593190 · **limited**

**Observación**

CURB01 frame 134 supports open grass with scattered palms at the visible reach. CURB01 frame 135 shows a different curb and apron in the adjoining context. Neither verifies current markings, ditch openings or a crossing at the station.

**Contraste**

CURB01 frame 134 (2020-10-22) aligns broadly northeast from near the diagonal target. It shows a paved, centre-marked road through open grass with scattered palms and a narrow defined edge on the right. CURB01 frame 135 (2024-01-06) looks across a canopy forecourt from well east of the road, near a mapped service approach. OSM v20 tags Hendrikson as unclassified. The mapped walk w1282607434, ditch w1282607436 and nearby cycle-crossing examples are separate evidence.

**Decisión de modelado**

Use a grass verge and scattered planting only along the visible open reach. Retain mapped walk, ditch and crossing topology at their own locations. Recheck both road edges from the southwest and northeast, with a close view of any points where the path or ditch meets an access.

- curb01:134 · [Mapillary 153562096738278](https://www.mapillary.com/app/?pKey=153562096738278) · [gondola](https://www.mapillary.com/app/user/gondola) · 2020-10-22 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.918573, -79.593245 · 16.8 m
- curb01:135 · [Mapillary 1120930745796554](https://www.mapillary.com/app/?pKey=1120930745796554) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.918567, -79.592264 · 103.1 m

~~~sh
python3 field.py feature w30904785
~~~

## Calle Farfán · w179081743 · CURB01

[w179081743](https://www.openstreetmap.org/way/179081743) · 8.938101, -79.574171 · **limited**

**Observación**

CURB01 frame 136 supports dense roadside vegetation in profile. CURB01 frame 137 shows that character beside the visible pavement. The photos leave side-specific curb, footpath, retaining and drainage details unresolved.

**Contraste**

CURB01 frame 136 (2024-01-07) is plotted just south of the station and looks sideways into close woody growth. CURB01 frame 137 (2024-01-06) is plotted just north on the same OSM v5 tertiary line and looks along pavement beside dense vegetation and overhead utilities. The target rays oppose one another, but only the second view exposes the road axis. Glare and growth obscure the far edge. OSM places the waterside track w1260687704 on a separate line.

**Decisión de modelado**

Keep the mapped tertiary road and track separate. Scope the wooded edge to the sampled reach and preserve mapped vegetation and water boundaries. Check both roadway edges in clear light and view the track from its approach before adding any connection or edge treatment.

- curb01:136 · [Mapillary 405207055506880](https://www.mapillary.com/app/?pKey=405207055506880) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.937980, -79.574149 · 13.6 m
- curb01:137 · [Mapillary 2152118075126734](https://www.mapillary.com/app/?pKey=2152118075126734) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.938306, -79.574207 · 23.0 m

~~~sh
python3 field.py feature w179081743
~~~

## UTP Escuela de Aviación y Logística · w832307225 · EDGE01

[w832307225](https://www.openstreetmap.org/way/832307225) · 8.936169, -79.591175 · **hold**

**Observación**

OSM v2 identifies the UTP university grounds west of Avenida Panamá Pacífico w623106708. On 2024-01-06, EDGE01 47 shows grass rising toward trees, EDGE01 48 shows a partly obscured roadway and EDGE01 49 shows a paved edge beside a grassy depression and utility poles. These surface views identify no campus building or entrance.

**Contraste**

CANAL01 places one-way service road w1261944902 near the interior sample. EDGE01 47 and EDGE01 49 support nearby vegetation. Trees and lens blur obscure the background, especially in EDGE01 48. No view links the service road to a gate.

**Decisión de modelado**

Keep the site, vegetation and mapped roads separate. Seek a clear signed frontage and a second view along the service approach to match buildings, gate and sidewalk endpoints. Hold public and airside connections.

- edge01:47 · [Mapillary 335948715939243](https://www.mapillary.com/app/?pKey=335948715939243) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.936172, -79.590899 · 30.4 m
- edge01:48 · [Mapillary 1230868434567261](https://www.mapillary.com/app/?pKey=1230868434567261) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.935838, -79.590898 · 47.6 m
- edge01:49 · [Mapillary 1482485626002031](https://www.mapillary.com/app/?pKey=1482485626002031) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.936506, -79.590902 · 47.8 m

~~~sh
python3 field.py feature w832307225
~~~

## Panamerica Corporate Center · r21789689 · EDGE01

[r21789689](https://www.openstreetmap.org/relation/21789689) · 8.917414, -79.604767 · **hold**

**Observación**

OSM v1 maps Panamerica Corporate Center as industrial land. On 2024-01-06, EDGE01 50 shows a long pale wall behind a grass strip, EDGE01 51 shows a building corner beside the road and EDGE01 52 shows several low rooflines across a paved surface. The views cannot place individual buildings inside the industrial boundary.

**Contraste**

CANAL01 lists w1244959084 near the interior sample. The eastern edge is nearer service way w1241148542. EDGE01 50 and EDGE01 52 show buildings, but blur in EDGE01 51 and at left in EDGE01 52 interrupts the frontage. Neither road proves public access.

**Decisión de modelado**

Preserve relation members, roads and woodland separately. Hold warehouse shapes, fences, clearing and through routes. Match an unobstructed oblique view to building corners and the tree line, then verify the gate, path crossings and access tags.

- edge01:50 · [Mapillary 2131964487181196](https://www.mapillary.com/app/?pKey=2131964487181196) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.917581, -79.604619 · 24.7 m
- edge01:51 · [Mapillary 783194976958609](https://www.mapillary.com/app/?pKey=783194976958609) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.917193, -79.604618 · 29.5 m
- edge01:52 · [Mapillary 314798038334094](https://www.mapillary.com/app/?pKey=314798038334094) · [kaart_4](https://www.mapillary.com/app/user/kaart_4) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.917379, -79.604499 · 29.7 m

~~~sh
python3 field.py feature r21789689
~~~

## Avenida Panamá Pacífico · w623106708 · LOCAL01

[w623106708](https://www.openstreetmap.org/way/623106708) · 8.924425, -79.591942 · **limited**

**Observación**

LOCAL01 361 shows a yellow center marking, white edge lines, an open grass strip to the west and a wooded edge to the east. LOCAL01 360 leaves the verge and drainage details unresolved.

**Contraste**

LOCAL01 361 looks north along the straight v13 secondary way and shows pavement consistent with two-way operation. South-facing LOCAL01 360 is obscured by windshield haze and only weakly supports the corridor match.

**Decisión de modelado**

Model the visible edge stripes and grass-to-woodland transition within the clear reach. Check a clear southbound view for shoulder treatment, a possible drainage channel and any walking or cycling separation before extending the section.

- local01:360 · [Mapillary 1637316800402065](https://www.mapillary.com/app/?pKey=1637316800402065) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.924606, -79.591937 · 20.0 m
- local01:361 · [Mapillary 1062489468312554](https://www.mapillary.com/app/?pKey=1062489468312554) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 8.924208, -79.591950 · 24.1 m

~~~sh
python3 field.py feature w623106708
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
