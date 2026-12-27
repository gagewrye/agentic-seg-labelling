Version oG1
Revised from version 0 using the round-0 notes of two labellers, their agreement table, and a gold set of 8 tiles with the dataset's own labels.

# Labelling guideline, version oG1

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

## Rules that decide the hard cases

First pick the section that fits the patch. Inside a section take the tests in order and stop at the first that applies.
Where no section fits, use the definitions table.

### 0. How to read any patch
1. Judge the area inside the outline only. More than half wins; if nothing reaches half, take the largest single class.
2. Large, ragged patches between houses are what is left after the roofs were outlined separately. Do not call one
   `BUILD` because houses surround it, or `ROAD` because a street touches it. Count what is inside it.
3. Use `UNSURE` only for black or missing image, never for a hard choice.

### 1. Open ground without plants: BARE or DEV
1. Any bare earth inside or touching a settlement (yards, courtyards, walled or vacant lots, house plots, squares, trampled
   ground, livestock pens, building sites, cleared soil beside houses) -> `DEV`, whatever its colour or size. It counts as
   compacted soil. Exceptions: test 2, and streets (section 3).
2. A bare or littered brown spot in a settlement whose open ground is otherwise mostly grass, with grass running into it
   and no wall, paving or vehicle marks -> `RANGE`.
3. Tilled soil with furrows, ridges or field bunds -> `AGRI` (section 6).
4. A small gap of soil or dead stems inside continuous forest or scrub -> the code of the vegetation around it.
5. Natural ground away from houses: rock, eroded slope, sand, gullies, faint foot trails included -> `BARE`.
6. Sports ground or riding arena of sand, clay or hard court -> `DEV`.

### 2. Roofs, slabs and shells: BUILD or DEV
1. You see a roof: an even surface with straight edges, and a ridge, sheet pattern or cast shadow -> `BUILD`. This includes
   small sheds and lean-tos, rusty or patched sheet roofs, and the shaded half of a pitched roof.
2. Walls with no roof (open grid of rooms, foundation, unfinished or ruined house): plants fill the rooms -> `RANGE`; earth,
   concrete or rubble fills them -> `DEV`. Not `BUILD`, even when the `sam3` hint says building.
3. A flat grey or beige area with a blotchy surface like the yard next to it, no ridge and no shadow along any side
   (concrete pad, walled plot, terrace, paved court) -> `DEV`, even when the hint says building.
4. Pile of rubble, timber, stone or household goods in a yard; tarpaulin on the ground; container or parked trailer
   -> `DEV`.
5. A thin sliver along a roof edge: roof material or eave -> `BUILD`; otherwise the ground beside it (`DEV` for earth or
   paving, `RANGE` for grass). Do not give it `BUILD` only because it touches a house.
6. Large mixed patch of roofs, yards and alleys: `BUILD` only if roofs you can point to fill more than half. If not, `DEV`
   when the ground between is earth or paving, `RANGE` when it is green.

### 3. Lanes and streets: ROAD or DEV
1. The carriageway of a paved street, highway, railway or runway, with its markings and medians between lanes -> `ROAD`.
2. Everything between the carriageway edge and the house plots -> `DEV`: sidewalks, crossings to driveways, lay-bys, and
   also the narrow strips of thin grass or soil enclosed by paving there. (These verges look like `RANGE` or `BARE`; the
   dataset does not separate them.) Wide continuous grass beside a rural road with no sidewalk stays `RANGE`.
3. Unpaved street with houses along it: the travelled strip -> `ROAD`. If the patch spreads past that strip into shoulders,
   forecourts and yards so that the strip is less than half of it -> `DEV`.
4. Unpaved track through forest, scrub or fields with no houses along it, and footpaths and field bunds -> `DEV`. If the
   patch is a thin strip mostly covered by grass or trees beside the track -> `RANGE` or `TREE`.
5. Paved lane or shared drive that cars use to reach several houses -> `ROAD`. Forecourt, parking lot, yard, driveway of one
   house, industrial yard -> `DEV`. A marked driving lane between parking lots is `ROAD`.
6. Paved footpath in a park or between houses, too narrow for a car -> `DEV`.

### 4. Vehicles
Vehicles have no class. Give the code of the surface under and around the vehicle:
1. on the carriageway, or parked along its edge -> `ROAD` (a car standing in a street or lane is not `DEV`);
2. in a yard, forecourt, driveway, parking bay or lot, or beside the lane off the carriageway -> `DEV`;
3. on grass -> `RANGE`.

### 5. Green cover: TREE or RANGE
1. Dark shadow next to a lit crown or a house is not a tree. A patch that is mostly shadow on open ground takes the code of
   the ground it falls on: `RANGE` beside lawn or garden, `DEV` beside paving. Only inside closed forest is shadow between
   crowns `TREE`.
2. The outline follows one crown or one clump of crowns (rounded, coarse leafy texture, casts a shadow) -> `TREE`. Palms and
   leafless trees with visible branches count.
3. Continuous closed cover on a hillside or in woodland that fills most of the tile -> `TREE` for the whole of it. This
   includes light green, bushy or finer-textured parts, thin spots, and smooth green pockets enclosed by the forest. Do not
   split it into `TREE` and `RANGE` by shade of green.
4. An open clearing in forest where you see grass, soil, stumps or rows of small seedlings -> `RANGE`.
5. Low, smooth, even green cover with no separate crowns and no shadows (creepers, tall grass, weeds), in or beside a
   settlement -> `RANGE`, even when it is dense and vivid. If it is lumpy, with crowns you could count -> `TREE`.
6. Garden, back yard, allotment or overgrown plot that mixes lawn, beds, shrubs, small trees and shadow -> `RANGE`, unless
   crowns without their shadows clearly fill more than half -> `TREE`. If roofs or paving fill the largest part,
   use section 2 or 3.
7. Grassland or dry scrub with scattered bushes -> `RANGE`; a bush or tree outlined as its own patch -> test 2.
8. Tree crowns hanging over a street, sidewalk or yard -> `TREE` if canopy covers more than half, otherwise the surface below.
   Bare winter branches with the ground showing through count as the ground.

### 6. Crops: AGRI or RANGE
1. Field with rows, furrows, bunds or a regular parcel grid, planted, flooded, harvested or fallow -> `AGRI`. Weedy strips
   and pale dry soil inside that grid are also `AGRI`.
2. Orchard, vineyard or plantation in regular rows on farmland, with the soil between rows -> `AGRI`. Tree seedlings in a
   forest clearing are not an orchard: section 5, test 4.
3. Lawns, flower beds, vegetable beds and allotments beside houses -> `RANGE`.
4. Uniform green or dry cover with no row, furrow or parcel edge -> `RANGE`.

### 7. Water
1. Bright, flat, even yellow-green surface with no leaf texture and a sharp smooth edge, in low wet ground or against
   buildings -> `WATER`: it is standing water covered by algae or duckweed. The `sam3_water_pct` hint reads 0 there; ignore it.
   Darker green with visible grass texture -> `RANGE`.
2. Open water or a swimming pool -> `WATER`. Pool surround and deck -> `DEV`.

### 8. Other cases
1. Marked sports pitch or court -> `DEV`. Unmarked mown grass in a park or school ground -> `RANGE`.
2. Cemetery: rows of graves and slabs -> `DEV`; lawn without graves -> `RANGE`.
3. Planted flower bed in a square -> `RANGE`; bed of bare soil in paving -> `DEV`.
