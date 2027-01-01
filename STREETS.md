# Street buildings from three floors up

[Walk to Bay Mall](https://rolilink.github.io/open-pty/map/#street-centro-baymall) · [See the block from above](https://rolilink.github.io/open-pty/map/#C1-baymall) · [Open the contributor map and photos](https://rolilink.github.io/open-pty/contributors/#district/w385314617)

A storefront can sit under a much taller skyline. The shop entrance, the edge of the
upper floor and the wall behind it should still be readable from the sidewalk.
Our street models preserve the steps and courtyards in the mapped outlines.

## Find a building to work on

Open the [street survey map](https://rolilink.github.io/open-pty/contributors/survey.html). Choose a study area and filter by **Unknown** floors. Select **No model linked** to find sites without a separate model record. Zoom in to check the exact footprint, open the OSM version history, then follow the issue and evidence guide.

The two totals on the card cover the selected study area, including sites outside the current search results. The result count below the map follows every filter. The [JSON download](https://rolilink.github.io/open-pty/contributors/survey.json) preserves the source URL, extract digest and OSM version for each site.

## How to read the survey

The [street ledger](models/streets.json) pins an OpenStreetMap extract and records
a status for each footprint in the study. The project defines each study area
for this survey. Each corridor includes sites up to 30 m from its road and addressed
buildings up to 150 m away. Calle 50 also goes by Avenida Nicanor de Obarrio.
The study edge for Punta Paitilla and both Ocean Reef island ways are saved under
`criteria`. A footprint can belong to more than one area. Count its OSM ID once
in a city total.

The largest recorded number of levels on the building or its associated parts
sets eligibility. A floor count of three qualifies. An absent count stays
`unknown`, including on islands. A footprint with an unusual outline or a tall
height tag can still need a level survey. An estimated model can replace the base shell while its
status stays `unknown`. Statistics about known floors exclude
unknowns. Treat the estimates as a queue for further inspection.

| Status | What the visitor sees |
| --- | --- |
| individual | A separately authored scene with a native Blender file |
| centro | An existing [Centro](CENTRO.md) district mesh |
| street | A block mesh generated in Blender and checked against its street evidence |
| pending | A qualifying base footprint awaiting more work |
| below | Fewer than three recorded floors |
| unknown | Floor count unresolved |

## Marbella retail row

[Issue #18](https://github.com/Rolilink/open-pty/issues/18) · [Reference photographs and credits](evidence/streets/marbella.json)

From west to east, these are separate low-rise buildings. The tall glazed grid
and gold verticals behind them belong to other sites.

| Building | Levels | Height | Shape to check |
| --- | ---: | ---: | --- |
| [Unnamed commercial building](https://www.openstreetmap.org/relation/16653463/history/1) | 3 | 9.6 m estimated | Three offsets across the face and a wide recessed middle |
| [Innova Soft Latama](https://www.openstreetmap.org/way/385314619/history/6) | 3 | 9.6 m estimated | White horizontal ribbons around a narrow shopfront |
| [Commercial terrace](https://www.openstreetmap.org/way/386406802/history/5) | Unknown | 11.7 m estimated | Three visible tiers, a low dark fascia and tensioned awning, all estimated |
| [PH Bay Mall](https://www.openstreetmap.org/way/385314617/history/7) | 3 | 13 m mapped | Inferred arcade and a diagonal return at the east end |
| [Sky Business Center](https://www.openstreetmap.org/way/385314616/history/6) | 4 | 12.8 m estimated | Deep irregular courtyard, segmented frontage and a louvred upper screen |

Multiple street images show the contrast between white ribbons, projecting ledges
and shaded commercial recesses. Trees and vehicles obscure the lower bays.
The screen, arcade and western portals are interpretations. The dark visor in the
close western view sits farther west than Bay Mall and serves as context only. No shop lettering,
tenant identity, window spacing, depth, access rights or untagged dimensions
are established by these views. Choose the original capture from the contribution
map to compare the portion actually visible. No photos are embedded in meshes.

## Build or contribute a block

Start with the [mapping skill](.agents/skills/map-open-pty/SKILL.md) and the
[registration guide](credits/README.md). Add one block to
[`models/street_blocks.json`](models/street_blocks.json). Keep a separate
file at `evidence/streets/<block>.json` with exactly those site IDs and the
photos checked for that block. Use `appliesTo` on each photograph to name
only relevant sites. A context shot of an adjacent high-rise cannot establish
a shop entrance. Describe uncertainty and keep the public register honest.

Use the pinned extract, terrain and Python environments from [CENTRO.md](CENTRO.md).
The first two steps prepare measured footprints and pad elevations. The Blender
step writes the compact geometry, reopens each temporary scene and checks every
stored face and material. Run it without `--write` to preview in `.cache/`.
Keep the local scenes out of the PR. Contributors can open the reopened files
from `.cache/streets-scenes` in Blender.

```sh
python scripts/street_inventory.py --pbf .cache/panama-latest.osm.pbf
node scripts/centro_grade.mjs --streets
python scripts/street_blender.py --save --write
node scripts/check_sources.mjs
python scripts/credit_pictures.py
npm run credits -- status
node --test scripts/streets.test.js
```

Record the listed changes with the actual contributor, tools and review agents.
Run the full checks and include aerial and pedestrian views before merging.
Keep any height tag separate from estimates of 3.2 m per mapped level.

The viewer loads a street file only with its matching 2 km terrain tile.
Three.js and the Godot context export use that same assembly. An individual
scene or existing district mesh must never leave a second shell underneath.
The ledger, block selection, footprints and derived meshes are part of the
[ODbL database](GUIDE.md). Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
See [terrain credits](TERRAIN.md) and the individual photo records for the
other terms.

## Parcel and road checks

The unnamed western podium surrounds the footprint of an existing 26-storey
apartment tower. The commercial roof has an opening for it. Sky Business Center
sits beside three through lanes and a service drive. Their mapped lines run
about four metres apart. The road widths and exact curb are estimates. Locally
the driveway shares pavement with the avenue. The rendering trims the edge at
the shops and keeps the building clear. A short service spur ends at the wall.
[Five adjoining OSM revisions](evidence/streets/marbella.json) are recorded
under `connections`.

The source images include Omar David Sandoval Sida’s 2023 panorama and
sequential Mapillary views by edward. They are available on Wikimedia Commons
under CC BY-SA 4.0. The panorama establishes roof order. Roadside frames
show the white ribbon windows and a dark louvred return. Distortion and
trees limit exact dimensions. Each entrance, tread and fitting is illustrative.

### Why the shaded terrace has no official floor count

The westbound sequence places the dark terrace between the white strips and
the tall buildings to the east. The stepped retail footprint on w386406802
and the setback visible in the overhead panorama support this interpretation.
The exact correspondence, awning profile, railings and tier heights remain
estimates. The [terrace view](https://rolilink.github.io/open-pty/map/#street-centro-balboavelo)
has a separate [record and photos](https://rolilink.github.io/open-pty/contributors/#district/w386406802).
No tenant name is inferred.

For a similar block, put a justified, photo-supported visual estimate in
`observed` in the block list with the tier count, modeled height and reasoning.
The generator leaves `building:levels` empty, and the viewer calls the height
a visual estimate. A measured or tagged count requires another survey.

### Modeling a tower with no floor tags

[Bayfront and Grandbay](models/skyline/bayfront.md) have detailed individual scenes. Their source outlines still have no recorded floor count. Each scene stores the assumed tiers, height, translated footprint and reasons in its own plan. Look up both by OSM identifier in the survey and by scene in the [contribution map](https://rolilink.github.io/open-pty/contributors/#scene/bayfront). Keep these separate from the confirmed three-storey tally until a source establishes the count.

## Edificio La Abeja

[From above](https://rolilink.github.io/open-pty/map/#C1-abeja) · [Approach from the east](https://rolilink.github.io/open-pty/map/#street-centro-abeja) · [West entrance](https://rolilink.github.io/open-pty/map/#street-centro-abeja-detail) · [Contribution record and photos](https://rolilink.github.io/open-pty/contributors/#district/w913235074)

On the hospital site, the sequence starts with the curve in the eastern glass wall. The white end pier turns towards Avenida Balboa. Circular columns with blue collars run along the street before a multicolored arch frames the west entrance. These are parts of one [five-level footprint](https://www.openstreetmap.org/way/913235074/history/2). The construction site farther west has its own record.

[Nine street views](evidence/streets/abeja.json) support the shape and order of the three frontages. Height is estimated at 16 m. The radius, door and stair positions, hidden side walls, roof profile, colors and planting are approximate. A bus stop obscures the base of the arch. [The building generator](scripts/street_abeja.py) produces the street mesh in tile `-1_0`. Run `node --test scripts/abeja.test.js` to compare the exported recesses and road clearance.

## Banco Nacional on Avenida Central

[From above](https://rolilink.github.io/open-pty/map/#H4-bancocentral) · [From the intersection](https://rolilink.github.io/open-pty/map/#street-centro-bancocentral) · [Entrance detail](https://rolilink.github.io/open-pty/map/#street-centro-bancocentral-detail) · [Contributor and photos](https://rolilink.github.io/open-pty/contributors/#district/w385160877)

This corner belongs to the [Santa Ana task](https://github.com/Rolilink/open-pty/issues/33). It is also within the [Balboa study](https://github.com/Rolilink/open-pty/issues/18). The same OSM parent, `w385160877`, counts once.

The [Blender generator](scripts/street_bank.py) fits a curve to six points on the corner. The canopy projects beyond the entrances. Upstairs, two tall window rows sit above the mezzanine. A curved parapet screens the front of the top level. The red roof color and five levels come from OSM. The shape follows [two historical views](evidence/streets/bancocentral.json), taken in 2009 and 2015. The 16 m height, radius, finishes, rear volume and entrances are estimates. The narrow ends step in from the outline to clear both walking routes. Current signage, furnishings and later alterations are unverified.

Use `node --test scripts/banco_central.test.js` to check the exported curve, façade depth, ownership and ground clearance.

## Commercial rows in Santa Ana

[Edificio Kodak](https://rolilink.github.io/open-pty/map/#H4-kodak) · [Vendela courtyard](https://rolilink.github.io/open-pty/map/#H4-vendela) · [Plaza La Central at street level](https://rolilink.github.io/open-pty/map/#street-centro-plazacentral) · [Record and area photos](https://rolilink.github.io/open-pty/contributors/#district/r18226470)

The [Santa Ana register](evidence/streets/santaanacentral.json) follows eleven OSM buildings from Avenida Central along Avenida Balboa. Street photographs distinguish nine façades. The four [Commons photographs](SOURCES.md#santa-ana-commercial-rows) give context for the whole group.

Start at the [gallery beside the bank](https://rolilink.github.io/open-pty/map/#street-centro-centralgaleria). A projecting beige fascia and pale balustrade meet a taller white wall with a diagonal cut-in. Market stalls obscure much of the base. The shutter sizes are illustrative. Across the pedestrian street, [Textura](https://rolilink.github.io/open-pty/map/#street-centro-textura-detail) has two projecting rails, arched heads and dark brackets. Its rounded return is clearest in a 2024 panorama. The light finish follows the 2026 views. Pantera was being repainted in July 2026. The model shows the gray section and its pale trim.

Along the opposite sidewalk, Edificio Kodak has a red gable, a light well, a lower insert and a row of corrugated shop canopies. Compare the [pink apartment galleries](https://rolilink.github.io/open-pty/map/#street-centro-centralapart) with [Chichi’s pale balcony edges](https://rolilink.github.io/open-pty/map/#street-centro-chichi). Plaza La Central has a shaded upper arcade behind a continuous rail. [Plaza Lulu](https://rolilink.github.io/open-pty/map/#street-centro-plazalulu) has a dark shop canopy. Both plaza names use simple lettering drawn in geometry.

Vendela retains an eight-level section above a seven-level roof with an open court. The five-storey neighbor of Textura keeps its upper glazing above the shared wall. Both still need identifiable street views. Hidden faces, opening counts, materials, bracket spacing and heights remain estimates throughout the block.

See the [Blender profiles](scripts/central_fronts.py) and [per-building sources](https://rolilink.github.io/open-pty/contributors/#district/w385158354). Use `node --test scripts/street_rows.test.js scripts/central_fronts.test.js` to check roof sections, lot boundaries, street sightlines, exported relief and the photo assignments.

## Las Gemelas 1 and Costa Sur

[Las Gemelas 1 from above](https://rolilink.github.io/open-pty/map/#H4-gemelas) · [Street entrance](https://rolilink.github.io/open-pty/map/#street-centro-gemelas-detail) · [Costa Sur from above](https://rolilink.github.io/open-pty/map/#H4-costasur) · [Street view](https://rolilink.github.io/open-pty/map/#street-centro-costasur) · [Record and photos](https://rolilink.github.io/open-pty/contributors/#district/w1050667713)

[Las Gemelas 1](https://www.openstreetmap.org/way/1050667713/history/4) has 13 mapped levels in total. A broad two-storey podium supports eleven more levels and a core that projects on the landward side. The long, low building in front is a different OSM feature. Look through the gap at its eastern end to see the entrance. [Costa Sur](https://www.openstreetmap.org/way/385158350/history/4) has a five-level body with a four-level eastern wing. The position of the break comes from the part boundary. The steps are visible from the street and overhead.

Both models now use building-specific [Mapillary views and district photographs](SOURCES.md#santa-ana-east). On Las Gemelas 1, follow the continuous pale slab edges. The doors are set back behind the gallery rail. On Costa Sur, the red fins stand ahead of gray wall panels. The end windows return around the corner above yellow shutters. [Costa Sur record and photos](https://rolilink.github.io/open-pty/contributors/#district/w385158350).

The [Blender profiles](scripts/santa_ana_fronts.py) preserve the OSM parts and existing grade. Some street photos are partly obscured. Rail spacing, panel openings, equipment, shutter colors, entrances and the faces away from the street remain illustrative. Run `node --test scripts/street_rows.test.js scripts/santa_ana_fronts.test.js` to check the roof steps, street cameras, screen depth and per-building photo scope.

Every building in the 49-parent Balboa survey with at least three mapped levels now has Blender geometry. The 29 footprints without confirmed levels remain a separate research queue. The total counts OSM parents, including both quick and detailed models.

## PH Bahía Balboa

[Compare the end wall from the viaduct](https://rolilink.github.io/open-pty/map/#C1-bahia-elevado) · [Street entrance](https://rolilink.github.io/open-pty/map/#street-centro-bahiabalboa-detail) · [Photos and contributor](https://rolilink.github.io/open-pty/contributors/#scene/bahiabalboa)

The same [site](models/skyline/bahiabalboa.md) appears in the Balboa and Paitilla study areas. A sequence of 12 Mapillary photos supports a model of a pale service wall with two recessed side galleries and a stepped crown. The low podium carries vertical slats and a deck fence. Estimated height and levels stay separate from the 49 confirmed Balboa sites. The [three-distance test](scripts/bahia_balboa.test.js) also checks that the comparison view is on the elevated roadway.

## Western Calle 50

[Arti Muebles](https://rolilink.github.io/open-pty/map/#C2-artimuebles) · [Koroni at street level](https://rolilink.github.io/open-pty/map/#street-centro-koroni) · [Galindo from above](https://rolilink.github.io/open-pty/map/#C2-galindo) · [Photo register](evidence/streets/callecincuentaoeste.json)

Start at the curved crest and angled shop entrance of Arti Muebles. Across Justo Arosemena, a green band follows the corner below a tall arch. The L-shaped building opposite has a fine screen over a vehicle entrance. At P.H. Koroni 23, compare the white window grid with the open balconies on the other half of the building.

Three nearby buildings have different rooflines. Fundación Gabriel Lewis Galindo steps up around a tall glazed arch. Edificio Pedrechi & Pedrechi has two smaller arches around a raised round corner and a lower wing. At Edificio Pacifico, the stair and landing rise above a three-storey main roof.

Seven façades have direct street references. The two wings behind trees at [w383639824](https://rolilink.github.io/open-pty/contributors/#district/w383639824) still use a quick model. The eight footprints, mapped level counts and tagged roof colors come from OpenStreetMap. The roof steps within a single outline, heights in meters, grille spacing, surface finishes and hidden walls are estimates. Run `node --test scripts/calle50_west.test.js` to check the relief in the exported tile.

## Central Calle 50

[Galería 50](https://rolilink.github.io/open-pty/map/#C2-galeriacincuenta) · [Grupo Tova](https://rolilink.github.io/open-pty/map/#street-centro-grupotova) · [Madison 50](https://rolilink.github.io/open-pty/map/#street-centro-madison) · [Banco Pichincha Panamá](https://rolilink.github.io/open-pty/map/#street-centro-pichincha) · [Photo register](evidence/streets/callecincuentacentro.json)

The two central display boxes at Galería 50 stand proud of the dark outer openings. At Grupo Tova, follow the long tiled ridge. One end has a recessed terrace. The other has a projecting window bay. A smaller vent and awning mark the side entrance.

The curved red canopy, green vertical fin and blue gallery belong to three different commercial properties. Look across the avenue to distinguish the horizontal gallery rails from the window grid beside the green fin. Madison’s dark pier follows the bend between its red bands. At Banco Pichincha, the pointed yellow panel faces the main avenue. A separate bank of vertical slats projects above the side drive.

All seven have detailed models. OpenStreetMap supplies the outlines, parts and level counts. The five-storey core at Madison keeps its two single-storey wings. The gallery retains a two-storey inset and the green-fronted shop a one-storey annex. The three unnamed properties have descriptive labels. The roof pitch, storefront divisions, recess depths, materials and unseen rear openings are estimates. Check the exported geometry with `node --test scripts/calle50_central.test.js`.

## East of Obarrio

[Edificio Frontenac](https://rolilink.github.io/open-pty/map/#C2-frontenac) · [Casa de Materiales](https://rolilink.github.io/open-pty/map/#street-centro-materiales) · [West gallery](https://rolilink.github.io/open-pty/map/#street-centro-cincuentatemplo) · [Photo register](evidence/streets/callecincuentafrontenac.json)

At Frontenac, the five-storey office changes depth across several blue glass faces. Look up from the entrance to see how the roof edge follows the steps. At Casa de Materiales the red fins form an L on the four-storey street front, stop before the corner and resume in a separate bank on the long wall. A thin canopy shades the showroom and the deeper drive.

The third building is an unnamed three-level church footprint in OpenStreetMap. The west side shows a shaded upper gallery, angled supports, long horizontal railings and a lower roof with exposed brackets. Trees and a fence obscure the main approach. The name remains unconfirmed. The nearby [Parroquia Nuestra Señora de Guadalupe](https://www.openstreetmap.org/way/600785884) has a separate record.

All three have detailed street models. The roof step within the church footprint, recess depths, heights in meters, opaque walls, entrance behind the trees and hidden faces are estimates. Run `node --test scripts/calle50_obarrio.test.js` to inspect the exported geometry.

## Eastern Calle 50

[Edificio MultiBank 50](https://rolilink.github.io/open-pty/map/#C2-multibank) · [Condominio Leda](https://rolilink.github.io/open-pty/map/#street-centro-leda) · [P.H. Oldy](https://rolilink.github.io/open-pty/map/#C2-oldy) · [Condominio Monitat](https://rolilink.github.io/open-pty/map/#street-centro-monitat)

The six eastern sites have independent models. The four-level bank faces the avenue. Across the street, Leda has three mapped levels and the two smaller apartment buildings have five each. The latter have no name in the extract, so the labels describe their location. P.H. Oldy and Monitat have four levels each.

With this group, all 38 Calle 50 sites with confirmed floor counts above two in the pinned survey have a model. Another 151 footprints in the corridor have no recorded count. The [four area references](evidence/streets/callecincuentaeste.json) inform the contrast between office bays and shaded balconies. No individual entrance or balcony is verified.

Check the bank’s return and the sides of the narrow five-storey block opposite. They abut lower buildings. Glazing starts 6.4 m up on those elevations, using the two neighboring levels and the project’s estimated 3.2 m storey height.

## Punta Paitilla

[Calle Roberto Lewis](https://rolilink.github.io/open-pty/map/#C2-terraras) · [The corner building](https://rolilink.github.io/open-pty/map/#street-centro-paitillaesquina) · [Four storeys by the bay](https://rolilink.github.io/open-pty/map/#C2-paitillaorilla)

These three small buildings sit near the southern tip of the study area. Maresias and Crillón rise behind the group. The two apartment buildings have three mapped levels each. The larger, irregular outline beside them has four. The label “Terraras del Mar” follows the spelling in the pinned OpenStreetMap extract. A future contributor can check it against an openly licensed photo of the entrance.

All 23 sites with confirmed counts of three or more floors in the Paitilla study area have models. Another 204 footprints need floor counts. The study boundary is approximate. [The four views](evidence/streets/paitillapunta.json) establish neighborhood scale only. Balcony depths, entrances and exterior colors are estimates.

## Ocean Reef

[P.H. Ocean 27 from above](https://rolilink.github.io/open-pty/map/#C2-oceanveintisiete) · [Street level](https://rolilink.github.io/open-pty/map/#street-centro-oceanveintisiete) · [Façade](https://rolilink.github.io/open-pty/map/#street-centro-oceanveintisiete-detail)

The five floors of [P.H. Ocean 27](https://www.openstreetmap.org/way/1488880363) occupy the tip of Isla Este. The model follows the irregular shoreline footprint across the tile boundary. The street-facing grid, balcony rails, recessed openings and roof finish are estimates. The estimated rim reaches 16 m above grade. The roof deck sits 24 cm below it.

[Two photographs](evidence/streets/oceanveintisiete.json) show the island setting and the city beyond. The image of the island roundabout includes a nearby residential building but does not conclusively identify Ocean 27. The sculpture in that image is outside this model.

The two confirmed sites above two floors on Isla Este now have models. Nineteen other footprints lack counts there. Isla Oeste has 13 footprints without counts and no confirmed sites above two floors in this extract. Each island still needs a survey of actual building heights.

## Inspect a street model

Open [Madison 50’s record](https://rolilink.github.io/open-pty/contributors/#district/w383679710). The three links show its roof, the approach and a detail from the street. The photos below the contributor credit explain the scope of the references.

In the [Godot 4 project](examples/godot), press **End** to jump to the street buildings, then use the arrow keys. Each group of three stops uses the same desktop camera positions as the web viewer. The [camera index](models/street_views.json) identifies the OSM building.

## Decapolis and the mall crossing

[Walk under the bridge](https://rolilink.github.io/open-pty/map/#street-centro-decapolis-detail) or [look toward the glass corner](https://rolilink.github.io/open-pty/map/#street-centro-decapolis). The hotel and crossing share one scene. [The street record](https://rolilink.github.io/open-pty/contributors/survey.html#w366748213) still has unknown floors. [Model notes](models/skyline/decapolis.md) explain the estimated street frontage.

## Via Italia and Avenida Balboa

[Golden Tower](https://rolilink.github.io/open-pty/map/#C1-goldentower) curves toward the junction. The upper surface changes depth across a diagonal seam. Compare [the entrance](https://rolilink.github.io/open-pty/map/#street-centro-goldentower-detail) with the [street views and author record](https://rolilink.github.io/open-pty/contributors/#scene/goldentower). This hotel and Decapolis have separate footprints. Both remain outside confirmed floor totals.

## Plaza Paitilla

Look up at the two projecting wall ends from the [side street](https://rolilink.github.io/open-pty/map/#street-centro-plazapaitilla). The second stack is farther east. Follow the [inclined walkway](https://rolilink.github.io/open-pty/map/#street-centro-plazapaitilla-detail) north to the four rows of vents above the [recessed drive](https://rolilink.github.io/open-pty/map/#street-centro-paitillanorte-detail). The [plaza](models/skyline/plazapaitilla.md) and [glass building](models/skyline/paitillanorte.md) load independently. All heights are estimates.

## F&F Tower on Calle 50

[The tower](models/skyline/ffbella.md) takes over the 52-level parent in Bella Vista. The public [survey](https://rolilink.github.io/open-pty/contributors/survey.html#w383703904) still counts a single building. The original [tour stop](https://rolilink.github.io/open-pty/map/#w383703904) and the [new street approach](https://rolilink.github.io/open-pty/map/#street-centro-ffbella) share the same model.

## Edificio MultiBank 50

[From above](https://rolilink.github.io/open-pty/map/#C2-multibank) · [Calle 50](https://rolilink.github.io/open-pty/map/#street-centro-multibank) · [Side drive](https://rolilink.github.io/open-pty/map/#street-centro-multibank-detail) · [Contributor card](https://rolilink.github.io/open-pty/contributors/#district/w1319998977)

The [mapped building](https://www.openstreetmap.org/way/1319998977/history/1) has four levels. The [street profile](scripts/calle50_multibank.py) sets a 12.8 m illustrative height. The red beam across the front turns into a solid red volume at the side. An inset slot cuts into that wall. The glass spans the upper corner below the pale roof. A lower, separate white canopy marks the entrance.

The [source register](evidence/streets/callecincuentaeste.json) separates six direct views from wider city references. The rear beyond the turn, the canopy depths and the glass divisions are estimates. The smaller business behind the bank has its own footprint. The five other sites in this block retain preliminary models.

## Extending a northern street

Run `python scripts/district_streets.py amelia` to compare the compiled package with its checked-in tiles. The compiler reads the pinned OSM extract and ESA WorldCover locally. Use `--write` with the package name when adding a zone, then update the street record, evidence and credits. It assigns each way once across all eight areas. If a way belongs to an earlier release, only its newly covered length gets extra strips. The earlier tags and contributor record remain intact.

The original road axis, version, bridge flag and tags remain traceable. A crossing or a shelter with a source node is distinct from a procedurally placed object. The two sidewalk sides contribute separately to strip length. A candidate playing field can remain unbuilt when its corners would need a large cut into the terrain. See [terrain checks](TERRAIN.md) before inserting steps, platforms or retaining walls.

For Amelia, inspect the [street evidence](evidence/curbs/amelia.json), [six tile records](public/curbs/amelia) and [frontage observations](evidence/blocks/amelia.json). The planted medians follow pairs of OSM carriageways. The raised grass strip, planting rhythm, metal frames and blue roof at way 1260734155 are estimates. The two approach returns use separate level landings. The aisle under the roof has a sloping deck spanning the two street elevations.
