Version hoS1
Revised from version 0 using one labeller's notes on the cases it found unclear (14 note files), plus a look at nine of the tiles.

# Labelling guideline, version hoS1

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

First pick the group that fits the patch, then take its tests in order and stop at the first that applies.

### 0. Before anything else

1. Judge the area inside the outline, not the object next to it. If two classes share the patch, the larger area wins.
2. Shadow is not a class. Code the surface the shadow falls on, read from the lit surface it continues into. A dark strip
   along a wall is the ground beside the wall (`DEV`, `ROAD`, `RANGE` or `BARE`), not `BUILD`. Shadow inside or between
   tree crowns is `TREE`.
3. Use `UNSURE` only when, after the tests below, two classes still fit equally well. Small size alone is no reason.

### A. Vehicles (cars, trucks, buses, boats on trailers)

There is no vehicle class: code the ground the vehicle stands on.

1. On a carriageway, moving or parked along its kerb: `ROAD`.
2. In a marked bay, parking lot, driveway, courtyard or yard: `DEV`. This holds even when the lane beside the bay is `ROAD`.
3. On grass or on open natural ground: the code of that ground.

### B. Paved ground: ROAD or DEV

1. A strip vehicles drive along to get somewhere, including the driving aisle between rows of parking bays: `ROAD`.
2. Parking bays, driveways inside one plot, forecourts, courtyards, pool decks: `DEV`.
3. Sidewalk, kerb strip, paved shoulder outside the edge line, raised or paved median island: `DEV`. If the strip has no
   visible kerb, line or colour change separating it from the carriageway, it is `ROAD`.
4. A verge or median covered by grass: `RANGE`.

### C. Ground of bare soil, sand or gravel: ROAD, AGRI, DEV or BARE

1. Track or lane: a long band of steady width that continues beyond the patch, joins other lanes, or shows wheel ruts,
   including unpaved lanes and alleys between houses: `ROAD`. A wide open space that people could merely cross is not.
2. Field: a plot with straight or clean edges in farmland, or with plough lines, furrows, crop rows or stubble: `AGRI`,
   whatever its colour, also when no crop is visible. Bare soil between orchard or vineyard rows is `AGRI`.
   A pale scraped patch with irregular edges and no lines, beside the fields, is not a field: go on.
3. Vegetation: if grass or scrub covers more than half the patch, `RANGE` (dry yellow or brown grass counts as
   vegetation). Scattered tufts or shrubs with soil making up most of the area do not count: go on.
4. Made or used surface: `DEV` if any of these is visible:
   - it is a yard, courtyard or plot attached to houses, or enclosed by walls, fences or buildings;
   - it is a smooth, packed open space inside a settlement, with buildings along at least two sides;
   - it is a cleared, levelled lot, a construction site, a gravel parking or storage area;
   - it is a sand or clay sports surface with a regular outline (riding arena, clay court, ball field).
5. Everything else, such as dunes, beach, desert, salt crust, river bank, rock, earth heaps, eroded or rough open ground
   at the edge of or outside a settlement: `BARE`.

### D. Sports fields and grass

1. A pitch or court with line markings, a fence or running track around it, or a uniform rectangular surface built for
   sport: `DEV`, even when the grass looks natural. Every patch inside the same pitch gets the same code.
2. Other grass (lawns, parks, golf courses, cemeteries, verges, paddocks with no sign of cultivation): `RANGE`.

### E. Green or woody cover: TREE, RANGE or AGRI

1. Planted rows of fruit trees, vines or crops, garden beds in rows, or an even, single-texture green field with clean
   plot edges: `AGRI`.
2. Crowns: rounded or star-shaped (palm) tops, a lumpy canopy with dark gaps, or a cast shadow showing height, covering
   more than half the patch: `TREE`. This includes closed canopy where single crowns cannot be told apart, tall dark
   hedgerows and clumps, dense forest plantation, and leafless crowns whose branches fill the patch.
3. Low cover: smooth or finely mottled, no cast shadow, ground visible between small bushes: `RANGE`. This includes grass
   clearings in forest, low dry scrub, grassy field dikes and ditch banks, and brown forest floor seen as the main
   surface under sparse leafless trees.
4. Mixed grass and trees (gardens, cemeteries, savanna): estimate the crown area. More than half is `TREE`, otherwise the
   ground code. Do not count the shadow a tree throws on open ground as crown.
5. Striped young planting where separate crowns are not visible: `TREE` if a closed, dark, raised canopy covers the soil;
   `AGRI` if it is a plot in farmland; otherwise `RANGE`.

### F. Roofs and things that look like roofs: BUILD, DEV or WATER

1. Raised with a straight roof edge, a ridge, a cast shadow on one side, or corrugated or tiled texture: `BUILD`. Flat
   grey or beige roofs, sheds, shacks and roofs patched with tarp count. The `sam3` hint "building" supports this.
2. Round storage tanks, round huts and similar fixed raised structures: `BUILD`.
3. Flat and level with the ground around it, no shadow edge, or running on into the neighbouring yard or lane: ground, so
   use group B or C. Walls around an open floor do not make it `BUILD` when the floor is most of the patch.
4. A dense block where roofs and small yards share one patch: `BUILD` if roofs cover more than half, otherwise the ground
   code.
5. Blue or teal: `WATER` only if it is a basin sunk in the ground with a rim or deck, or an open water surface. With a
   roof edge, ridges or a cast shadow it is `BUILD`. A small blue object with none of these (tarp, container, vehicle)
   takes the code of the ground it lies on.

### G. Dark smooth patches

1. An even dark surface with a natural or banked shoreline, no crowns and no plough lines: `WATER`.
2. A lumpy surface, or shadow that lines up with neighbouring trees: `TREE`.
3. A dark strip with furrows or among fields: `AGRI`. With markings, vehicles or kerbs: group B.
