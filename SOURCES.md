# Open sources and release gate

Apply [AGENTS.md](AGENTS.md) to every contribution. Default to hold.
Public visibility and a working download do not establish rights.

## Cleared geographic inputs

The following checks apply to these versions and transformations only.
Checksums are SHA-256 over the downloaded bytes, rechecked 2026-12-28.
The public credit and liability notices in [README](README.md) travel
with the data. Do not remove them from redistributions.

* © OpenStreetMap contributors, [copyright and attribution](https://www.openstreetmap.org/copyright),
  [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), [Geofabrik Panama
  2026-12-26](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf).
  Projected, selected, simplified, tiled and annotated. Some elevations
  and heights are estimates. Keep attribution on produced works. Keep
  adapted databases available under ODbL with source or qualifying changes.
  This permission covers the database, not external media linked in tags.
  Hash `1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55`.
* Copernicus WorldDEM-30, DLR e.V. 2010–2014 and Airbus Defence and Space
  GmbH 2014–2018, EU and ESA, [COP-DEM-GLO-30-F terms](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf).
  [N08 W080](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N08_00_W080_00_DEM/Copernicus_DSM_COG_10_N08_00_W080_00_DEM.tif)
  `a6de73ee056d78eb1697358f34a17cbd89edcd66318743b2d60e63266a33fd6c`
  and [N09 W080](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N09_00_W080_00_DEM/Copernicus_DSM_COG_10_N09_00_W080_00_DEM.tif)
  `3f680f7b6fdf15f10182c5d869024e74a2eeb3bb4981f50a792f59f884283215`.
  Resampled, smoothed and locally adjusted. Retain the modified-product
  attribution, licence information and disclaimer. No share-alike term
  for the model. Do not extend this clearance to higher resolutions.
* Zanaga et al., ESA WorldCover consortium, [2021 v200](https://doi.org/10.5281/zenodo.7254221)
  [N09W081](https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N09W081_Map.tif)
  `5499be8460bd54605192bd75adc122c243b76c0abfec3d04e0acf0ba51149e59`.
  [ESA terms](https://esa-worldcover.org/en/data-access) and
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Sampled and filtered for cover. Credit the dataset and indicate
  modifications. No share-alike term.

## Evidence held out of new work

The audit baseline is `013fadab0b5d4f3f6c0257f60883d534b2157fde`.
**Hold every earlier external reference except the exact cleared inputs
above.** This includes all pre-register landmark references, unlinked
observations, analogues, unpinned text, photographs and supplemental
satellite samples. Existing geometry and historical credits remain for
continuity. They carry unresolved evidence gaps. Do not reuse them as
verified inputs or treat this inventory as clearance of existing models
for redistribution. Recheck sources individually or replace their
contribution using cleared evidence before further modelling from them.
Code dependencies retain their own notices and licences.

The inventory below locates earlier links by host in model and viewer
source, model metadata and project notes. It excludes the OSM and
Geofabrik hosts, licence hosts, loopback, tests and generated data.
Some links are documentation only. A host listing never approves or
rejects a file by itself. Check the credited original and exact version.

| Host | Historical locations |
| --- | --- |
| commons.wikimedia.org | `TRANSIT.md`, `models/amador/README.md`, `models/amador/index.js`, `models/arraijan/README.md`, `models/arraijan/index.js`, `models/casco/README.md`, `models/casco/azucar.md`, `models/casco/beisbol.js`, `models/casco/beisbol.md`, `models/casco/bridge.js`, `models/casco/donbosco.md`, `models/casco/dorado.md`, `models/casco/index.js`, `models/casco/lucre.md`, `models/casco/station.js`, `models/casco/station.md`, `models/locks/README.md`, `models/locks/index.js`, `models/native.json`, `models/pacifico/README.md`, `models/pacifico/index.js`, `models/skyline/README.md`, `models/skyline/andes.md`, `models/skyline/bridge.js`, `models/skyline/estadio.js`, `models/skyline/estadio.md`, `models/skyline/index.js`, `models/skyline/megapolis.md`, `models/skyline/station.js`, `models/skyline/station.md`, `models/skyline/t1.md`, `models/skyline/yacht.md`, `models/tocumen/README.md`, `models/tocumen/index.js`, `models/viejo/README.md`, `models/viejo/index.js` |
| copernicus-dem-30m.s3.amazonaws.com | `README.md` |
| dataspace.copernicus.eu | `README.md` |
| de.wikipedia.org | `models/casco/bridge.js` |
| doi.org | `NORTH.md`, `PACORA.md`, `README.md`, `models/skyline/bridge.js` |
| dpu.mupa.gob.pa | `NEIGHBORHOODS.md` |
| earth-search.aws.element84.com | `models/casco/dorado.md` |
| en.wikipedia.org | `models/casco/beisbol.js`, `models/casco/beisbol.md`, `models/casco/bridge.js`, `models/native.json`, `models/skyline/README.md`, `models/skyline/bridge.js`, `models/skyline/index.js`, `models/skyline/yacht.md` |
| es.wikipedia.org | `models/casco/README.md`, `models/casco/donbosco.md`, `models/casco/index.js`, `models/casco/lucre.md`, `models/casco/station.js`, `models/casco/station.md`, `models/native.json`, `models/skyline/README.md`, `models/skyline/estadio.js`, `models/skyline/estadio.md`, `models/skyline/yacht.md` |
| files.sicultura.gob.pa | `models/arraijan/README.md`, `models/arraijan/index.js` |
| github.com | `EAST.md`, `QUEUE.md` |
| help.mapillary.com | `models/casco/dorado.md`, `models/casco/lucre.md` |
| manglar.uninorte.edu.co | `models/viejo/README.md`, `models/viejo/index.js` |
| pancanal.com | `NEIGHBORHOODS.md`, `models/locks/README.md`, `models/locks/index.js` |
| registry.opendata.aws | `models/casco/dorado.md`, `models/locks/README.md`, `src/main.js` |
| worldcover2021.esa.int | `NORTH.md` |
| www.bomberos.gob.pa | `models/arraijan/README.md`, `models/arraijan/index.js` |
| www.dvidshub.net | `models/pacifico/README.md`, `models/pacifico/index.js` |
| www.gacetaoficial.gob.pa | `models/arraijan/README.md`, `models/arraijan/index.js` |
| www.govinfo.gov | `models/skyline/bridge.js` |
| www.grupoaluman.com | `models/tocumen/README.md`, `models/tocumen/index.js` |
| www.mapillary.com | `AVENIDAS.md`, `CENTENARIO.md`, `CORREDORES.md`, `EAST.md`, `MAPILLARY.md`, `NORTH.md`, `PACORA.md`, `QUEUE.md`, `TRANSIT.md`, `WEST.md`, `models/casco/azucar.md`, `models/casco/dorado.md`, `models/casco/lucre.md`, `models/casco/senora.md`, `models/casco/transistmica.md`, `models/diciembre/README.md`, `models/native.json`, `models/skyline/andes.md`, `models/skyline/bridge.js`, `models/skyline/centenario.md`, `models/skyline/chagres.md`, `models/skyline/megapolis.md`, `models/skyline/pacora.md`, `models/skyline/station.md`, `models/skyline/t1.md`, `models/skyline/yacht.md` |
| www.minsa.gob.pa | `NEIGHBORHOODS.md` |
| www.patronatopanamaviejo.org | `models/viejo/README.md`, `models/viejo/index.js` |
| www.post-tensioning.org | `models/tocumen/README.md`, `models/tocumen/index.js` |
| www.prensa.com | `models/tocumen/README.md` |
| www.tvn-2.com | `models/arraijan/README.md`, `models/arraijan/index.js` |
| zeta.com.pa | `models/tocumen/README.md`, `models/tocumen/index.js` |

## New evidence

Run `node scripts/check_sources.mjs` before review. Each new native
source must have a sibling register. Include dates, immutable revision or
file fingerprint, source and terms links, creator, required credit,
modifications, share-alike obligations and an explicit verification.
Read the original file page and the actual licence. Metadata validation
cannot verify authority, accuracy, compatibility or the content viewed.
Add new source families only after documenting the exact check.

[Mapillary's May 12, 2025 notice](https://help.mapillary.com/hc/en-us/articles/115001770409-CC-BY-SA-license-for-open-data)
links [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
Keep earlier observations on hold. For each new capture independently
check the viewer ID, actual subject, contributor, capture date, applicable
terms and intended use. Credit the creator, link the image and terms,
identify changes and preserve share-alike for adaptations. Discovery
records alone cannot establish these. Never store imagery, tokens or
private data. Treat aggregate observations, measurements and artistic
estimates separately. Do not inherit a photograph's licence for unrelated
code or assume rights to objects depicted.

## Checkpoint 14

The four [site registers](SKYLINE.md) document the individual sources.
The part table uses the pinned ODbL database only. [Held fingerprints](models/held.json)
cover the inherited Blender, GLB, model generators and procedural model
code. The gate rejects silent changes to those assets and additional JS
model files. For an upgrade, re-establish the evidence, document any
replacement and have the hold change reviewed. Keep older credits.
The hold is about evidence. It is not a finding of infringement.
The checks do not police all external URLs or establish an overall
licence for original project code.

## Checkpoint 17

[P.H. Rivage](models/skyline/rivage.sources.json) and
[White Tower](models/casco/white.sources.json) have separate evidence
registers. Only the two Guillaume Baviere views contributed photographic
observations to Rivage. The ProtoplasmaKid view was inconclusive.
The White Tower photo record is metadata only. Its file licence and
digest do not verify an architectural detail. The [model notes](SKYLINE.md#17--balboa-and-nearby-blocks)
separate the source records, mapped tags and interpretations.
The 50 additional generic sites use the cleared Panama PBF only.
No change to the earlier evidence holds or to the elevation dataset.

## Checkpoint 18

[San Francisco de Asís](models/casco/francisco.sources.json) uses the
pinned OSM extract alone. The church ornament is interpretive.
[Pedro Miguel](models/skyline/pedro.sources.json) uses OSM geometry and
a [2013 control-house reference by Carlos J. Ramirez](https://commons.wikimedia.org/w/index.php?title=File:Canal_de_Panama_-_Esclusas_de_Pedro_Miguel_-_CJRD.JPG&oldid=1224451224)
under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
No imagery was embedded. Retain credit and link the source and terms,
identify changes and share adaptations of the photo under the same or
compatible terms. Host banks and grade transitions are estimated using
the same mapped features and previously cleared elevation grid.

## Checkpoint 19

The [tower ledger](models/casco/viejotorre.sources.json) records the
individual file versions, Flickr sources, digests and attribution for
[Panamá Viejo](https://commons.wikimedia.org/?curid=199077669),
[Panamá Viejo – 55395250383](https://commons.wikimedia.org/?curid=199077690)
and [Panamá Viejo – 55395119921](https://commons.wikimedia.org/?curid=199077694)
by xiquinhosilva, 26 January 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
All three originals matched the recorded byte sizes and SHA-1 hashes.
Their Commons revisions 1306786725, 1306786684 and 1306786679 respectively
record the Flickr licence reviews. Aggregate tones and repeated dark
spans informed original geometry. No photographs or textures are
distributed. Retain attribution and indicate changes on reuse. The
historic JS tower is excluded from the scene. Its old credits and the
holds on neighbouring work remain in place.

The level-count layer uses [Geofabrik Panama](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf),
26 December 2026, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Attribute
produced works and share publicly used derivative databases or
qualifying changes under ODbL. The compiler joins the tags to existing
projected surfaces. The six source versions are
[w960755372 v2](https://www.openstreetmap.org/way/960755372/history/2),
[r13200452 v1](https://www.openstreetmap.org/relation/13200452/history/1)
with [outer w960755371 v2](https://www.openstreetmap.org/way/960755371/history/2),
[w894389291 v3](https://www.openstreetmap.org/way/894389291/history/3),
[w894389294 v3](https://www.openstreetmap.org/way/894389294/history/3),
[w1363457686 v1](https://www.openstreetmap.org/way/1363457686/history/1)
and [w1568321467 v1](https://www.openstreetmap.org/way/1568321467/history/1).

## Checkpoint 20

[Lago Miraflores r2314152 v12](https://www.openstreetmap.org/relation/2314152/history/12),
[w388289618 v2](https://www.openstreetmap.org/way/388289618/history/2)
and [n1538872772 v10](https://www.openstreetmap.org/node/1538872772/history/10)
come from the pinned [26 December 2026 Geofabrik Panama extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf),
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Projected the bank rings and islands into project metres and derived
`models/lake.json` interpolation weights via `scripts/lake.py`.
Keep credit visible and make the derivative database or qualifying
changes available under ODbL. The static 16.82 m surface is a visual
estimate tied to the two modeled sills. No OSM point elevations were used.

The [visitor centre register](models/casco/mirador.sources.json)
records exact versions, dates, authors, checksums and rights. Both
originals matched SHA-1 and SHA-256. Verified Salvador.C's
[26 June 2010 photograph](https://commons.wikimedia.org/w/index.php?title=File:08-130Centro_de_Visitantes_-_Flickr_-_Salvador.C.jpg&oldid=1216013512)
under [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) via
the Flickr review and MusikAnimal's
[9 February 2013 photograph](https://commons.wikimedia.org/w/index.php?title=File:Miraflores_Visitors_Center_at_the_Panama_Canal.JPG&oldid=1225450384)
as own work under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
Only aggregate tones informed the original materials. No photographs
or derived textures are distributed. Retain authors, source and licence
links, notices and change descriptions on reuse. Distribute adaptations
of MusikAnimal's photograph under the same or a compatible licence.
Old procedural credits remain archived and confer no new clearance.

## Checkpoint 21

[The Point register](models/skyline/point.sources.json) records the
individual evidence for the new Blender scene. The name PH The Point,
266 m height, 67 levels and projected outline come from
[w336197255 v3](https://www.openstreetmap.org/way/336197255/history/3)
in the [26 December 2026 Panama extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf),
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Credit
produced works and offer publicly used derivative databases or qualifying
changes under ODbL.

[Panama 08 2013 The Point 7030.jpg](https://commons.wikimedia.org/w/index.php?title=File:Panama_08_2013_The_Point_7030.jpg&oldid=1322041659)
by Mariordo (Mario Roberto Durán Ortiz), 20 August 2013, own work,
[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
The original file was independently rechecked against its revision,
author and grant. It informed an original architectural interpretation.
No photographic pixels are distributed. Keep attribution, notices and
licence links, identify changes and share any adaptations of the photo
under the same or compatible terms. Earlier procedural credits stay
archived. This clearance covers only the specified evidence.

The two pavement ends use the same extract,
[Calle Roberto Lewis w180575162 v4](https://www.openstreetmap.org/way/180575162/history/4)
and [Calle Alberto Boyd w550788058 v5](https://www.openstreetmap.org/way/550788058/history/5).
The centerlines and terminal nodes are mapped. The width, curb and
angled pavement edges are rendering estimates. The same ODbL attribution
and database obligations apply.

## Checkpoint 22

The [Ocean Two register](models/skyline/ocean.sources.json) pins the
[26 December 2026 extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
and three OSM versions for the [parent](https://www.openstreetmap.org/way/386075633/history/7),
[shaft](https://www.openstreetmap.org/way/1317933093/history/2) and
[podium](https://www.openstreetmap.org/way/1317933096/history/1).
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Attribute
produced works and offer publicly used derivative databases or qualifying
changes under ODbL. Plans were projected, rotated and simplified.

[Ocean two.jpg](https://commons.wikimedia.org/w/index.php?title=File:Ocean_two.jpg&oldid=1088705238)
by 123Hollic, own work dated 5 November 2009. We chose the
[CC BY-SA 4.0 International](https://creativecommons.org/licenses/by-sa/4.0/)
grant. The original matched the supplied SHA-256. The design uses
observations during construction. No photograph, tracing or texture
is included. Credit the creator and source, retain notices, link the
licence, mark changes and share any adaptations of the photo under
the same or compatible terms. This review excludes other legacy images.

## Checkpoint 23

Bella Vista uses the same 26 December 2026 Panama extract,
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Retain attribution on produced works and offer publicly used derivative
databases or qualifying changes under ODbL. The [park plan](models/skyline/urraca.plan.json)
publishes the source coordinates in project metres. The registers for
[Urracá](models/skyline/urraca.sources.json) and
[Miramar](models/skyline/miramar.sources.json) include the source hashes
and object versions. The base elevation grid is unchanged. The viewer
estimates a 5.25 m EGM2008 foundation along the Miramar lot and blends
to the existing surface. Keep the Copernicus notices above.

- [Parque Urraca - Ciudad de Panamá 2025.jpg](https://commons.wikimedia.org/w/index.php?title=File:Parque_Urraca_-_Ciudad_de_Panam%C3%A1_2025.jpg&oldid=1203679001)
  by National507, own work, 17 November 2025, Wikimedia Commons,
  [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
  The lawn, tree form, path and bench colours informed the park palette.
- [Torres Miramar.jpg](https://commons.wikimedia.org/w/index.php?title=File:Torres_Miramar.jpg&oldid=969730064)
  by 123Hollic, own work, uploaded 16 December 2008, Wikimedia Commons,
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
  The photograph shows twin shafts, blue glass, pale vertical fins,
  rounded balconies and a striped podium. Retain attribution and notices,
  link the licence, mark changes and share photo adaptations under the
  same or compatible terms. Both photographs were used for observation.
  No tracing, embedded imagery or external textures.

The lane painting uses the three-lane tags on Avenida Balboa ways
w697805214 v13, w1124504382 v4, w1227045733 v5, w1262198713 v4,
w1318180629 v4, w1327549851 v2 and w1329449551 v1, and the two-lane
link w146688137 v4. Widths and paint spacing are illustrative.

## Checkpoint 24

Calidonia uses the same verified Geofabrik Panama extract of 26 December
2026. The [archive register](models/skyline/archivo.sources.json) and
[Lotería register](models/skyline/loteria.sources.json) identify the
individual OSM versions and original photograph hashes. © OpenStreetMap
contributors, [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Avenida Perú w1587007436 v1 has two one-way asphalt lanes. Calle 31 Este
w380227012 v15 and Calle 32 Este w28878221 v22 are one-way asphalt streets.
Widths, paint, verges and shopfronts are illustrative.

The following Wikimedia Commons photographers declare their own work.
The models use original geometry based on visual observations. No
photograph, tracing or external texture is embedded.

- Pierre Garrido, [Vista del edificio de los Archivos Nacionales de Panamá](https://commons.wikimedia.org/w/index.php?title=File:Vista_del_edificio_de_los_Archivos_Nacionales_de_Panam%C3%A1.jpg&oldid=1249001830), 2016.
  The central portico, fence, palm rows and an earlier crossing near the
  gate are visible. Its current location and condition are unconfirmed.
- Randy Navarro B., [Archivo Nacional de Panamá 02](https://commons.wikimedia.org/w/index.php?title=File:Archivo_Nacional_de_Panam%C3%A1_02.jpg&oldid=815749818)
  and [Archivo Nacional de Panamá 01](https://commons.wikimedia.org/w/index.php?title=File:Archivo_Nacional_de_Panam%C3%A1_01.jpg&oldid=815749824), 2017.
  The end wall, column relief and wing proportions informed the model.
  These three archive views use [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- Ayaita, [EdificioLoteriaPanama.JPG](https://commons.wikimedia.org/w/index.php?title=File:EdificioLoteriaPanama.JPG&oldid=1223640548),
  and ADelBarrioB, [Edificio la Loteria Panamá 2.jpg](https://commons.wikimedia.org/w/index.php?title=File:Edificio_la_Loteria_Panam%C3%A1_2.jpg&oldid=1282761714),
  2012. [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
  The views show the blue crown, recessed ribbons of glazing, projecting
  pale shades and a blue podium with shop awnings.

Retain author credit and notices, link the license and identify changes on
reuse. Share adaptations of the photographs under their respective license
or a compatible one. Historical holds remain unchanged.
