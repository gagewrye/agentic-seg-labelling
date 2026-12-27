Version hoD1c
Revised from version 0, using the notes of two labellers (h0a, h0b) on tiles T001-T048 and their per-class agreement table.

# Labelling guideline, version hoD1c

You get one image tile at a time (512 x 512 px, shown enlarged 3x; 1 original pixel is 0.25 to 0.5 m on the ground, so a
tile is roughly 130 to 250 m across). Outlines of numbered patches are drawn on it. For every patch number give one code.
Label what the patch mostly is (more than half its area).

| Code | Class | Published definition |
|---|---|---|
| `BARE` | Bareland | Natural areas covered by sand or rocks without vegetation, and other accumulations of earthen materials. |
| `RANGE` | Rangeland | Areas dominated by herbaceous vegetation or bushes that are not cultivated or grazed; also grass and shrubs in gardens, parks and golf courses. |
| `DEV` | Developed space | Sidewalks, pavements, footpaths, parking lots, construction sites and similar (asphalt, concrete, stones, bricks, tiles); artificial grass such as tennis courts and sports fields; compacted soil. |
| `ROAD` | Road | Lanes, streets, railways, airport runways, highways and motorways for vehicles (asphalt, concrete or soil). A lane between parking lots is a road. |
| `TREE` | Tree | Individual trees and groups of trees, identified from their shape, shadow and height. |
| `WATER` | Water | Water bodies (rivers, streams, lakes, sea, ponds, dams) and swimming pools. |
| `AGRI` | Agriculture land | Areas used for producing crops (rice, wheat, corn, soybeans, vegetables and so on); orchards and vineyards; planted vegetation used for grazing. |
| `BUILD` | Building | Residential, commercial and industrial buildings. |
| `UNSURE` | | You cannot tell. |

Hints in `<tile>.json` per patch: `sam3` ("building" or "vehicle" when an object detector outlined the patch as one, else
"none"; it misses some) and `sam3_water_pct` (share of the patch the detector calls water). When a hint and the picture
disagree, the picture wins.

# Rules that decide the hard cases

Find the section that fits the patch. Inside a section take the tests in order and stop at the first that applies.
Where a rule here is more specific than the definitions table, follow the rule.

## 0. Before anything else

1. Label only what lies inside the outline, not the neighbour it touches or the object it sits beside.
2. Mixed patch: code the class covering more than half. If none does, code the class with the largest share.
3. Shadow is not a class. Code the surface you can make out under it. If you cannot make it out: shadow inside or beside
   tree canopy is `TREE`; shadow on a street is `ROAD`; shadow between or along buildings is `DEV`. Never `BUILD` for a
   shadow lying on the ground.
4. `UNSURE` only when, after the rules below, you cannot name even a most likely class. A choice between two classes is
   not `UNSURE`: take the one with the larger share.

## A. Vehicles (`sam3` = "vehicle", or a car, van or truck you can see)

There is no vehicle class. Code the ground the vehicle stands on. The hint "vehicle" never means `ROAD` by itself.
1. On the carriageway, moving, or parked parallel along the kerb of a street or in a lane: `ROAD`.
2. In a parking lot, in marked bays set off from the lane, on a driveway, or on a paved or packed yard: `DEV`.
3. On open earth coded `BARE` or on grass coded `RANGE` by the rules below: that same code.
Apply this the same way to every vehicle patch in every tile.

## B. Road or developed space (`ROAD` / `DEV`), paved ground

1. A strip that vehicles drive along to get somewhere (street, alley wide enough for a car, service road): `ROAD`.
   Crossings, road markings and junctions are part of it.
2. A long lane between rows of parking bays, outlined separately from the bays: `ROAD`. If the patch covers both lane and
   bays, or is just open lot surface: `DEV`.
3. Sidewalk, kerb strip, paved shoulder outside the edge line, raised median or traffic island: `DEV` when outlined
   separately. If planted, use section E.
4. Private driveway, courtyard, patio, pool deck, plaza, footpath, gap between buildings too narrow for a car: `DEV`.

## C. Unpaved ground without vegetation (`BARE` / `DEV` / `ROAD` / `AGRI`)

First check section D if there are fields in the tile. Colour (red, brown, grey, pale) does not decide between these.
1. It is a lane or track: a strip of fairly even width that continues beyond the patch, joins other lanes or the street,
   and runs between plots or shows wheel tracks: `ROAD`. This includes earth streets in settlements, even when the street
   is cut into several patches. A faint footpath or a widening with no through-route is not a lane.
2. It is a built or worked surface: a sand riding arena, clay court, playing pitch or playground with a regular outline;
   a construction site, foundation or floor slab; an evenly spread gravel or concrete lot; a lot in use for parking or
   storage: `DEV`.
3. It is a small yard or gap closely enclosed by houses, shacks or walls (no wider than about one neighbouring
   house): `DEV`, as compacted soil.
4. All other open earth, sand, gravel or rock: `BARE`. This includes large open plots inside or beside a settlement,
   vacant walled plots, desert ground, salt crust, dunes, banks and rubble-strewn earth. "It looks trodden" or "it looks
   hard" is not enough for `DEV`.

## D. Fields (`AGRI` / `BARE` / `RANGE` / `TREE`)

1. A plot with straight or clearly drawn field edges, lying among similar plots, or with plough lines, furrows or crop
   rows: `AGRI`, whether green, brown, or pale and empty. Pale or patchy soil inside such a plot is still `AGRI`.
2. Small garden plots with visible beds or rows: `AGRI`. Garden ground without beds or rows: section E.
3. Orchard, vineyard or palm rows on farmland, with the ground between the rows: `AGRI`. Young trees planted in rows in a
   forest clearing: `TREE`, with the ground between the rows.
4. A smooth, even green area with field edges is `AGRI`; without field edges, or as lawn beside houses, it is `RANGE`.
5. Strips between fields (dikes, margins, verges): `TREE` if they show canopy by section E, `ROAD` if a vehicle track,
   otherwise `RANGE` when green and `AGRI` when bare.

## E. Vegetation (`TREE` / `RANGE` / `BARE`)

1. `TREE` if more than half the patch is canopy. Canopy shows at least one of: separate rounded crowns; a cast shadow at
   its edge; a coarse, lumpy surface with dark gaps between crowns; bare branches radiating from a trunk. Leafless crowns
   and shaded canopy count, and so do hedgerows, palms and tall garden shrubs that show one of these signs.
   Dark or green colour alone is not a sign.
2. Grass sports pitch with markings, goals or a clear pitch outline: `DEV`.
3. Cemetery plots with grass or planting among the graves: `RANGE`. Paved cemetery paths: `DEV`.
4. Forest in leaf-off season where mostly brown forest floor shows, with few branches across it: `RANGE`, not `BARE`.
5. Soil or sand shows on more than half, with plants only as separate dots or tufts: not vegetation; use section C.
   Count dry, yellow or brown grass as vegetation, not as soil.
6. All other low vegetation (smooth or finely mottled, no crowns, no cast shadow): `RANGE`. This covers grass, lawn, heath,
   low scrub, dry brushwood, forest clearings, planted road islands, and grass with trees on less than half.

## F. Roofs (`BUILD` against `DEV`, `BARE`, `TREE`)

1. Tree crown over a roof: `TREE` if the crown covers more than half of the patch; otherwise go on.
2. Patch holding both roofs and yard, or a thin sliver along a roof edge: `BUILD` if roof covers more than half, otherwise
   the ground or vegetation class with the largest share (wall shadow: section 0).
3. `BUILD` if you see a roof: a closed outline with straight edges plus at least one of a cast shadow on one side, a
   ridge or slope, corrugation, or visible wall. Sheds, shacks, rusty or patched roofs count, as do sheets, tarps or
   shade nets stretched as a cover over a structure. Round storage tanks standing in yards also count.
4. Flat pale or grey surface with none of these signs, at the same level as the ground around it: not a roof. Code `DEV`
   if paved, otherwise use section C.

## G. Water

1. Swimming pool or basin: water inside a rim or deck, lying at ground level: `WATER`. The deck around it is `DEV`.
2. Blue or teal surface with roof signs (section F), or a blue sheet or object lying in a yard: not `WATER`. Roof or
   stretched cover is `BUILD`, a loose object takes the code of the ground it lies on.
3. Dark smooth patch: `WATER` if it is flat and even with a clear bank; if crowns or leaf texture show in it, or it lies
   as a shadow beside trees, `TREE`.
