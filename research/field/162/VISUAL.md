[Amelia Denis de Icaza](README.md) · [#162](https://github.com/Rolilink/open-pty/issues/162)

# Amelia Denis de Icaza · crítica visual

Cada observación se limita al encuadre y la fecha. Los números de fotograma solo son únicos dentro de su serie. Abre el original para comparar el modelo desde el mismo punto. Comprueba otra toma en dirección opuesta. Las imágenes y sus adaptaciones tienen licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Vía Santa Bárbara · w1258711535 · CURB01

[w1258711535](https://www.openstreetmap.org/way/1258711535) · 9.042063, -79.526727 · **limited**

**Observación**

Use a rounded planted return with local tree shade and a utility pole near the corner supported by CURB01 frame 0. CURB01 frame 1 adds evidence of a curb and a shaded walking strip at the junction. The views leave the surface classification, exact curb tie-in and any ramp or inlet unresolved.

**Contraste**

On 2024-01-06 CURB01 frame 0 looks toward the corner from the southwest and shows a yellow curb against grass and a utility pole. CURB01 frame 1 looks across from the east and shows a shaded, fenced edge with a paved strip behind the pale curb in the foreground. The pole and rounded planted return fit the junction on the sheet. The foreground in CURB01 frame 1 may be on the adjoining approach. OSM v4 tags an asphalt residential way and maps paths, crossings and a layered Avenida Federico Guardia bridge nearby as separate features.

**Decisión de modelado**

Retain the tagged road surface and mapped path and bridge topology. Limit curb and planting detail to the matched return. Walk the corner from the avenue side and from the spur to locate the path end, crossing landing and any gutter outlet.

- curb01:0 · [Mapillary 3203602936601107](https://www.mapillary.com/app/?pKey=3203602936601107) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.041945, -79.526767 · 13.7 m
- curb01:1 · [Mapillary 1181019986213928](https://www.mapillary.com/app/?pKey=1181019986213928) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.042021, -79.526566 · 18.4 m

~~~sh
python3 field.py feature w1258711535
~~~

## Carretera Transístmica · w1427235708 · CURB01

[w1427235708](https://www.openstreetmap.org/way/1427235708) · 9.039866, -79.508437 · **limited**

**Observación**

CURB01 frame 2 supports corridor-level separation by a curbed planted strip. CURB01 frame 3 supports a roadside bank, poles and a pedestrian waiting edge beside traffic. Both show an elevated structure with open space beneath. Their exact roadside assignment and any stop shelter or crossing connection remain unresolved.

**Contraste**

CURB01 frame 2 from 2024-01-05 is a transverse view under elevated structure across a curbed planted strip toward shops, despite the sheet's southward target ray. CURB01 frame 3 from 2025-02-19 looks along traffic with the deck on the left and an open grassy bank on the right. A northbound view from the selected way west of the rail would put the deck to the east, so heading or carriageway assignment needs checking. OSM v1 tags three lanes on a one-way primary way. The examples pin Línea 1 as a layer 2 bridge and Pan de Azúcar as a separate bus platform.

**Decisión de modelado**

Keep the tagged carriageway and mapped elevated rail, steps, crossings and stops on their own alignments. Hold curb placement and stop shade at this station. Check a longitudinal view along the selected carriageway and a cross-road view showing both sides of the median, the stop and the stair landing. Reserve the bridge and station for individual review.

- curb01:2 · [Mapillary 7066134286767917](https://www.mapillary.com/app/?pKey=7066134286767917) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.039981, -79.508452 · 12.9 m
- curb01:3 · [Mapillary 2808240609367564](https://www.mapillary.com/app/?pKey=2808240609367564) · [macarrizo05](https://www.mapillary.com/app/user/macarrizo05) · 2025-02-19 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.039700, -79.508406 · 18.6 m

~~~sh
python3 field.py feature w1427235708
~~~

## Calle Principal · w620975209 · CURB01

[w620975209](https://www.openstreetmap.org/way/620975209) · 9.039495, -79.519841 · **limited**

**Observación**

CURB01 frame 4 shows a shaded wall and narrow curbside margins opposite close gates. CURB01 frame 5 shows parking beside the long wall and a break in the opposite verge around access. Use those distinct edge conditions at the framed reach. The views leave sidewalk continuity and ramp geometry unresolved.

**Contraste**

On 2024-01-06 CURB01 frame 4 looks north-northwest with the long tall frontage on the left and low gated frontage on the right. CURB01 frame 5 looks south-southeast and the same tall frontage switches to the right, while a more open verge and vehicle access appear on the left. The reversal matches the large footprints west of the OSM v8 two-way asphalt tertiary way. The nearby mapped sidewalk example is well away from this station.

**Decisión de modelado**

Retain the two-way alignment. Limit ordinary frontage variation to the visible low gated side and its verge breaks. Keep the tall frontage for individual review. Walk each side past the parked vehicles to check the path gap, apron transitions and drainage.

- curb01:4 · [Mapillary 1411036033181711](https://www.mapillary.com/app/?pKey=1411036033181711) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.039336, -79.519792 · 18.4 m
- curb01:5 · [Mapillary 1116094199805780](https://www.mapillary.com/app/?pKey=1116094199805780) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.039686, -79.519891 · 21.9 m

~~~sh
python3 field.py feature w620975209
~~~

## Centro Comercial Los Andes N°1 · w613458435 · EDGE01

[w613458435](https://www.openstreetmap.org/way/613458435) · 9.041153, -79.508689 · **limited**

**Observación**

In EDGE01 0 and EDGE01 1, a pale commercial wall with a stepped parapet, blue band and shaded openings faces a paved forecourt on the right. The station deck crosses above surface traffic on the left. Neither view traces the shopfront around the northeast corner of Centro Comercial Los Andes N°1. SM01 3 establishes no mall entrance.

**Contraste**

SM01 3 (2025-08-27) identifies the station span and braced tower. EDGE01 0 (2024-01-05) and EDGE01 1 (2026-05-27) also show a separate shopfront. Glare, a strong color cast and parked vehicles limit identification.

**Decisión de modelado**

Keep the v3 mall outline separate from footbridge w1327078374 and metro entrances. Add no route across the forecourt. Seek a continuous public street-level photo linking the blue band and corner return to w179875552.

- edge01:0 · [Mapillary 311639018430575](https://www.mapillary.com/app/?pKey=311639018430575) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.041426, -79.508481 · 37.9 m
- edge01:1 · [Mapillary 991679280025627](https://www.mapillary.com/app/?pKey=991679280025627) · [edward](https://www.mapillary.com/app/user/edward) · 2026-05-27 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.041798, -79.508432 · 76.8 m

~~~sh
python3 field.py feature w613458435
~~~

## Calle Principal de Villas de Vizcaya · w620969871 · LOCAL01

[w620969871](https://www.openstreetmap.org/way/620969871) · 9.043484, -79.521791 · **limited**

**Observación**

LOCAL01 0 and 1 show a paved reach with a raised frontage edge interrupted by driveway aprons along the repeated gated houses.

**Contraste**

LOCAL01 0 looks southeast with repeated gated frontage on the left. In 1 the frontage is on the right looking northwest, consistent with the diagonal tertiary way. Pavement seams alone cannot confirm the asphalt tag.

**Decisión de modelado**

Break the curb at the visible gate aprons on the northeast frontage. End at the last visible entrance and verify the corner curb and pavement finish before extending.

- local01:0 · [Mapillary 364210029716937](https://www.mapillary.com/app/?pKey=364210029716937) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.043659, -79.521901 · 22.8 m
- local01:1 · [Mapillary 400146246035312](https://www.mapillary.com/app/?pKey=400146246035312) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.043346, -79.521587 · 27.2 m

~~~sh
python3 field.py feature w620969871
~~~

## Vista Magna 1 · w620969876 · LOCAL01

[w620969876](https://www.openstreetmap.org/way/620969876) · 9.041765, -79.521634 · **limited**

**Observación**

LOCAL01 10 and 11 support an entrance island with a raised curb, a small booth and paved space on either side within the visible approach.

**Contraste**

LOCAL01 10 looks northwest at a booth on a curbed island. LOCAL01 11 looks southeast toward the island and fenced corner, consistent with the short diagonal on the diagram. The paired bearings establish viewing directions while the one-way restriction comes from OSM.

**Decisión de modelado**

Keep the paved approaches open around the island and localize its raised curb to the entrance. Check which openings actually carry traffic before connecting lanes or adding gate arms or markings.

- local01:10 · [Mapillary 1785364945241358](https://www.mapillary.com/app/?pKey=1785364945241358) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.041616, -79.521487 · 23.2 m
- local01:11 · [Mapillary 1353396088620479](https://www.mapillary.com/app/?pKey=1353396088620479) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.041877, -79.521786 · 20.8 m

~~~sh
python3 field.py feature w620969876
~~~

## Bosque de los Cibeles · w1228886933 · LOCAL01

[w1228886933](https://www.openstreetmap.org/way/1228886933) · 9.042778, -79.520432 · **hold**

**Observación**

LOCAL01 12 shows a planted curb edge and stone retaining frontage near a bend. LOCAL01 13 provides only dated side context. No physical change can be established from this pair.

**Contraste**

LOCAL01 12 looks northeast toward a curbed bend, broadly consistent with the mapped residential approach. The 2015 fixed view in 13 looks mostly east at a house and curved curb. It does not show the same approach clearly enough to establish a match.

**Decisión de modelado**

Keep the mapped alignment. Hold the island, retaining wall and bend-side curb geometry until a reverse along-road view ties both curb edges and the grade break to the mapped bend.

- local01:12 · [Mapillary 1181981569404971](https://www.mapillary.com/app/?pKey=1181981569404971) · [macarrizo](https://www.mapillary.com/app/user/macarrizo) · 2022-10-30 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.042626, -79.520556 · 21.6 m
- local01:13 · [Mapillary 975141783291811](https://www.mapillary.com/app/?pKey=975141783291811) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-16 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.042789, -79.520511 · 8.8 m

~~~sh
python3 field.py feature w1228886933
~~~

##  · w620975211 · LOCAL01

[w620975211](https://www.openstreetmap.org/way/620975211) · 9.035493, -79.518012 · **limited**

**Observación**

LOCAL01 2 shows open diagonal side rails and a pavement transition at the bridge. LOCAL01 3 shows the paved street approach beside the block.

**Contraste**

LOCAL01 2 looks north from the mapped stream crossing with the white block on the right. In 3 the block is on the left looking south. The orange tertiary sample is on the approach north of the purple span.

**Decisión de modelado**

Keep the bridge deck and open rails on the mapped crossing only. Preserve the channel below and check the deck-to-road joint, clearance and pedestrian passage from a side view before detailing.

**Segunda comprobación**

At n3840098581 the untagged-level approach in #162 splits. Follow w1261935896 south to the layer 1 deck w858594358 in #143, and connect the opposing deck w1261935895 north via w1261935897. The two separate river crossings are X07042 and X01850 over Río Abajo. Frame LOCAL01 2 shows open diagonal rails near an end of the crossing. Do not copy the seasonal decoration, assign that rail to both decks, or lift the approach through the split. Verify the bridge outlines w1577091457 and w1577091458 independently of the carriageway lines.

- local01:2 · [Mapillary 1015280903353115](https://www.mapillary.com/app/?pKey=1015280903353115) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.035281, -79.517948 · 24.5 m
- local01:3 · [Mapillary 1812957535845225](https://www.mapillary.com/app/?pKey=1812957535845225) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.035744, -79.518031 · 27.9 m

~~~sh
python3 field.py feature w620975211
~~~

## Calle Segunda · w620980711 · LOCAL01

[w620980711](https://www.openstreetmap.org/way/620980711) · 9.041544, -79.506789 · **limited**

**Observación**

LOCAL01 4 shows a tree-shaded curb edge. LOCAL01 5 shows a yellow pedestrian rail beside the wall and a pedestrian warning sign. The crossing and curb-ramp connections are unresolved.

**Contraste**

LOCAL01 4 looks northwest toward a large frontage on the left and a shaded edge on the right. LOCAL01 5 looks southeast with the wall and rail on the right, consistent with the south-side frontage on the diagram. Different viewpoints and capture years leave the rail's installation date and continuity uncertain.

**Decisión de modelado**

After confirming the 2026 fixed view against the south-side building corner, place the rail only along the visible wall frontage. Stop at the last visible post and verify the crossing approaches before adding markings or ramps.

- local01:4 · [Mapillary 1059676105558049](https://www.mapillary.com/app/?pKey=1059676105558049) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.041468, -79.506597 · 22.7 m
- local01:5 · [Mapillary 1499738382324896](https://www.mapillary.com/app/?pKey=1499738382324896) · [EHtmp2033](https://www.mapillary.com/app/user/EHtmp2033) · 2026-12-23 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.041616, -79.506984 · 22.9 m

~~~sh
python3 field.py feature w620980711
~~~

## Altos de Panama I · w620967011 · LOCAL01

[w620967011](https://www.openstreetmap.org/way/620967011) · 9.042529, -79.528686 · **limited**

**Observación**

LOCAL01 6 supports a curved curb return at the visible corner. LOCAL01 7 gives street context while the curb transition and marked lane arrangement remain uncertain in the 2015 views.

**Contraste**

LOCAL01 6 looks plausibly northwest through the near junction with a rounded curb return, consistent with the nearby cross street on the diagram. LOCAL01 7 looks plausibly southeast along the residential axis, but dusk and a parked vehicle obscure the near edge.

**Decisión de modelado**

Use a rounded curb return only at the corner after matching it to the mapped junction. Keep the tagged road layout and verify the obscured side, ramp and current surface in a newer daylight view.

- local01:6 · [Mapillary 1013985109137604](https://www.mapillary.com/app/?pKey=1013985109137604) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-16 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.042395, -79.528535 · 22.3 m
- local01:7 · [Mapillary 319046533147399](https://www.mapillary.com/app/?pKey=319046533147399) · [kaartcam](https://www.mapillary.com/app/user/kaartcam) · 2015-11-16 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.042658, -79.528851 · 23.1 m

~~~sh
python3 field.py feature w620967011
~~~

## Sector C · w179875722 · LOCAL01

[w179875722](https://www.openstreetmap.org/way/179875722) · 9.044558, -79.523577 · **limited**

**Observación**

LOCAL01 9 shows a pale boundary wall set behind a thin grass strip on the east edge of the approach. LOCAL01 8 cannot establish how that strip turns at the junction.

**Contraste**

LOCAL01 8 looks obliquely west-southwest from the east-west cross street and glare conceals the mouth of the mapped residential leg. LOCAL01 9 looks north directly up that leg toward a junction, consistent with the diagram.

**Decisión de modelado**

Place the narrow verge and wall only along the east approach visible in 9. Stop before the corner and verify the curb opening from the cross street. Leave the distant tower outside this street edit.

- local01:8 · [Mapillary 1075512423720027](https://www.mapillary.com/app/?pKey=1075512423720027) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.044671, -79.523380 · 24.9 m
- local01:9 · [Mapillary 1117436522646927](https://www.mapillary.com/app/?pKey=1117436522646927) · [kaart5](https://www.mapillary.com/app/user/kaart5) · 2024-01-06 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.044375, -79.523577 · 20.3 m

~~~sh
python3 field.py feature w179875722
~~~

## Parque y Junta Comunal de Los Andes N°1 · w605377289 · SM01

[w605377289](https://www.openstreetmap.org/way/605377289) · 9.039202, -79.509785 · **hold**

**Observación**

OSM maps the named recreation ground near w1287434610 and a separate sports centre w602252948. The brief lists w1233985216 and w605377291 for sidewalk review. Their access roles remain unresolved. The 46.0–52.1 m display range covers a 150 m neighborhood sample, so the parcel slope is unknown.

**Contraste**

The sheet has no matched frame. The v6 landuse=recreation_ground tag and a sidewalk candidate 7 m from the center cannot establish a civic building or an entrance.

**Decisión de modelado**

Preserve the boundary and mapped paths. Check endpoints against the parcel edge before adding any join. Hold gates, buildings, planting, through routes and grading pending views of both sides.

Sin fotografía asignada en esta revisión. Limita las conclusiones a las referencias cartográficas.


~~~sh
python3 field.py feature w605377289
~~~

## Estación Pan De Azúcar · w581765112 · SM01

[w581765112](https://www.openstreetmap.org/way/581765112) · 9.040932, -79.508403 · **limited**

**Observación**

January 2024 frames from south (0) and north (1–2) show a curved platform canopy above projecting slabs, pier-supported track approaches, and outer roadway lanes. Frame 0 shows roadside railing, frame 1 verge vegetation, and frame 2 a covered side approach. OSM tags two levels and layer 2.

**Contraste**

The southern view in 0 and northern views in 1–2 agree on the arched canopy and open lanes beside the piers. Both Línea 1 ways carry bridge=yes, covered=yes and layer=2.

**Decisión de modelado**

Keep the station asset held. Check w1434636876 and w1434636878 against both carriageways w1327078385 and w1327078386 for pier conflicts. Trace the separate layer-1 footbridge w1327078374 to mapped landings only. Hold lift connections, public through access and measured clearances.

- sm01:0 · [Mapillary 1113227920002491](https://www.mapillary.com/app/?pKey=1113227920002491) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.040211, -79.508322 · 80.1 m
- sm01:1 · [Mapillary 455458350434346](https://www.mapillary.com/app/?pKey=455458350434346) · [kaart_1](https://www.mapillary.com/app/user/kaart_1) · 2024-01-07 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.041743, -79.508432 · 89.8 m
- sm01:2 · [Mapillary 2353974298128851](https://www.mapillary.com/app/?pKey=2353974298128851) · [kaart_2](https://www.mapillary.com/app/user/kaart_2) · 2024-01-05 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.041765, -79.508251 · 93.7 m

~~~sh
python3 field.py feature w581765112
~~~

## Centro Comercial Los Andes N°1 · w613458435 · SM01

[w613458435](https://www.openstreetmap.org/way/613458435) · 9.040851, -79.508947 · **hold**

**Observación**

OSM v3 maps Centro Comercial Los Andes N°1 west of the tracks with building=yes and shop=mall. The sole August 2025 view shows a signed overhead span, a ribbed underside above traffic and a glazed braced tower. No frontage can be confidently assigned to this footprint.

**Contraste**

The Pan de Azúcar sign in frame 3 identifies the overhead station scene. The southwest ray from the northeast camera does not identify a mall entrance behind the glazed tower.

**Decisión de modelado**

Retain the existing outline. Keep w1327078374 and subway entrance n12277176666 separate from mall access. Hold the façade, tower attribution and doors until a view along w179875552 and a second angle tie a corner to this outline.

- sm01:3 · [Mapillary 717738534600885](https://www.mapillary.com/app/?pKey=717738534600885) · [edward](https://www.mapillary.com/app/user/edward) · 2025-08-27 · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 9.041482, -79.508498 · 85.4 m

~~~sh
python3 field.py feature w613458435
~~~



---

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0

[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)
