Version hoT1
Revised from version 0, using the table of agreement between two labellers who worked blind to each other (per code, and most frequent disagreeing pairs) and a look at 7 tile pictures.

# Labelling guideline, version hoT1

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

Check group A first, then find the group (B to H) that fits the patch. Inside a group take the tests in order and stop
at the first that applies.

### A. Before anything else: what am I labelling?

1. **Mixed patch.** Judge by area inside the outline, not by the most eye-catching object or by what the number sits on.
   If no class passes half, give the class with the largest share.
2. **Vehicle** (car, truck, bus, boat on a trailer; `sam3` may say "vehicle"). Never `BUILD`. Code the surface it stands
   on, using groups C and D: in a traffic lane or parked along a street = `ROAD`; in a parking lot, driveway or yard =
   `DEV`; on grass = `RANGE`.
3. **Shadow.** A shadow is not a class. Go to group B if the patch is mostly dark shadow.
4. **`UNSURE`** only when you cannot narrow it down even with the surroundings. Between two codes, use the rules below.

### B. Shadow patches and thin slivers

1. Dark patch with leaf texture, or a ragged or rounded outline continuing a crown: if some crown texture is visible in
   more than half of it, `TREE`.
2. Dark patch where the surface can still be made out (lane, paving, grass, soil, roof): code that surface.
3. Dark patch where nothing can be made out: code the surface that continues on its open side, away from the object
   casting the shadow. A tree's shadow on a street is `ROAD`, on a lawn `RANGE`; a building's shadow in a paved yard is
   `DEV`. Only inside closed woodland, with crowns on all sides, is a black gap `TREE`.
4. Thin rim or sliver along a roof edge: `BUILD` only if more than half of it has the roof's colour or is the roof's own
   edge or wall. Otherwise it is the ground beside it (usually `DEV`; grass `RANGE`; soil by group E).
5. Thin strip between two roofs: a gap at ground level is `DEV` unless plants are visible in it.

### C. Building or not (`BUILD` / `DEV`, `ROAD`, `BARE`, `TREE`)

1. Raised object with a roof: straight edges and at least one of a cast shadow, a ridge line, roof sheets or tiles, or a
   visible wall. `BUILD`, whatever its size: sheds, garages, carports, greenhouses and lean-to roofs count.
2. Walled rooms without a roof (a grid of wall lines with soil or shadow in the cells): `BUILD`.
3. A flat roof the same colour as the ground: look for a shadow on one side, a parapet line, or neighbouring roofs in the
   same row and size. Any one makes it `BUILD`. None of them, and the surface runs on level into the yard: not `BUILD`.
4. A walled yard or courtyard is not a building. Code its floor (groups D and E). If the patch covers roofs and yard
   together, compare the areas.
5. Free-standing wall or fence, patio, terrace, pool deck, slab, stacked material: `DEV`.
6. Tree crown hanging over a roof: `TREE` if crown covers more than half the patch, otherwise `BUILD`.
7. `sam3` = "building" supports `BUILD`, but does not decide it. `sam3` = "none" is no evidence against `BUILD`.

### D. Road or other hard surface (`ROAD` / `DEV`)

Decide by use and shape, not by material or colour.

1. A continuous strip that vehicles drive **through**, joining other streets or leaving the tile: `ROAD`, whether asphalt,
   concrete, paving blocks or soil. Includes junctions, cul-de-sac turning heads, road shoulders with no kerb or edge
   line, parking places along the kerb, and railway tracks.
2. A lane between rows of parked cars, or the lane that leads into a parking lot: `ROAD`. The parking bays: `DEV`.
   If one patch covers bays and lane together, take the larger area.
3. A private driveway or paved forecourt that ends at one house or building: `DEV`.
4. A sidewalk, footpath, or paved strip separated from the lanes by a kerb, line or change of surface: `DEV`.
5. A median or roadside verge: by its own cover (grass `RANGE`, paving `DEV`, soil by group E).
6. Any other open paved area (plaza, loading yard, storage yard, school yard): `DEV`.

### E. Soil and sand (`BARE` / `DEV`, `ROAD`, `RANGE`, `AGRI`)

1. A strip with wheel tracks, or a worn strip of steady width, that vehicles use to get through: `ROAD`.
2. Soil in crop rows, furrows or a ploughed field with straight edges: `AGRI` (group G).
3. Plants, dry or green, cover more than half: `RANGE`. Dry grass is brown or straw-coloured with a rough, mottled
   texture; bare soil is smooth and of one colour. Scattered tufts on visible soil are still soil: go on to 4.
4. Soil that people have made or keep hard by use: `DEV`. This needs one of these to be visible: it is the yard or swept
   ground around and between houses; it is used for parking or storage; it is an active construction site with
   materials, foundations or machines.
5. All other soil, sand, gravel or rock: `BARE`. This includes empty plots with nothing built or stored on them, open
   ground beyond the houses, earth heaps and dug pits, river banks and beaches, and wide roadside soil outside the
   driven strip.

A colour difference alone never decides between `BARE` and `DEV`.

### F. Trees, bushes, grass (`TREE` / `RANGE`, `DEV`)

1. Orchard or plantation crop in regular rows: group G, not `TREE`.
2. A crown: rounded or lumpy outline, leafy texture with a lit side and a dark side, and a cast shadow or clear height.
   `TREE`, also for a single garden tree, a palm, a leafless tree with a visible branch pattern, or a tall hedge.
3. Low plants with no separate shadow, or bushes about knee to head height scattered in grass: `RANGE`.
4. Trees with grass between them: `TREE` if crowns cover more than half of the patch, otherwise `RANGE`. Do not count
   the shadows on the grass as crown.
5. A thicket where you cannot separate bushes from trees: `TREE` if it casts a shadow at its edge or its crowns are as
   wide as a car is long; otherwise `RANGE`.
6. Lawns, verges, weedy plots, parks and golf grass: `RANGE`, not `DEV`, even in a paved neighbourhood.
7. Sports ground: painted lines on an even, carpet-like surface or hard court = `DEV`. Grass that shows worn patches,
   mowing variation or weeds = `RANGE`.
8. A garden patch mixing paving and plants: whichever covers more. A crown over paving or road counts as `TREE`.

### G. Farmland (`AGRI` / `RANGE`, `TREE`, `BARE`)

1. Parallel rows, furrows, planting lines, or an even crop filling a plot with straight borders: `AGRI`. This holds for
   the whole field: the soil between the rows, single orchard trees or row pieces outlined on their own, young plants on
   bare soil, and freshly ploughed or harvested ground.
2. Farm track that vehicles use: `ROAD`. Windbreak or wood at the field edge, not in the rows: `TREE`.
3. Uneven plants with no rows, tracks wandering through, or an abandoned plot among houses: `RANGE`.

### H. Water

Pools, ponds, ditches with visible water: `WATER` when the water covers more than half the patch. The deck around a pool is
`DEV`. A dark patch is water only if it is smooth and has a bank or shore line; otherwise treat it as shadow (group B).
