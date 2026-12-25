Version sG1
Revised from GUIDE_v0 using the round-0 notes and agreement table of labellers s0a and s0b, and a gold set of 8 tiles (true labels, with the two labellers' errors).

# Labelling guideline, version sG1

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

Take the tests in each rule in order and stop at the first that applies. Decide on the whole patch, not on its most
striking corner. Use UNSURE only for no-data (black) patches or when no rule gets you to a code.

### R1. Bare earth: BARE or DEV (the most common disagreement)
1. Is the earth inside or touching a built-up area: yard, courtyard, vacant lot between houses, plaza, schoolyard, building
   plot, dirt verge beside a street, rubble, a patch of orange or brown soil next to houses? -> `DEV` (the dataset treats
   all of this as compacted soil).
2. Is it a construction site, earthworks or a gravel/crushed-stone surface beside a road? -> `DEV`.
3. Is it open natural ground away from buildings and roads (desert, hillside, rock, dune, dry riverbed, dried mud,
   a large empty field with no work or traffic marks), including faint animal or foot tracks across it? -> `BARE`.
4. A sandy sports ground (riding arena, volleyball court) -> `DEV`. Open sand or soil that merely lies near a settlement
   edge but has no fence, wall, tracks or buildings against it -> `BARE`.

### R2. Roads: ROAD or DEV
1. Is the surface asphalt or concrete (dark grey, lane markings, kerbs, crossings, sharp straight edges)? -> `ROAD`
   for the carriageway. The pavement, kerb strip, footpath, parking bays and driveway beside it are `DEV`.
2. Is it a dirt, sand or gravel street, track or lane (brown or pale, soft edges, worn verges), in a settlement or in
   forest or fields? -> `DEV`. Do not label a soil track `ROAD` just because it is linear or wide. A faint track across
   natural ground stays with that ground (`BARE`, `RANGE`, `TREE`).
3. A patch that is a mixture of carriageway and the yards, walls and verges beside it: `ROAD` only if the carriageway
   fills more than half; otherwise `DEV`.
4. A narrow street strip mostly hidden by tree crowns or shadow: count only the visible road surface; if crowns cover
   more than half, `TREE`.
5. A railway, runway or motorway is `ROAD`.

### R3. Vehicles (patches the detector marks "vehicle", or tiny car-sized patches)
There is no vehicle class. Label the surface the vehicle stands on:
1. On a street carriageway or in a parking lane along the kerb of a paved street -> `ROAD`.
2. In an off-street lot, driveway, yard or on a pavement -> `DEV`.
3. On a dirt track or lane -> `DEV` (R2 step 2).

### R4. Building or Developed space
1. Does the patch show a roof: pitched or ridged roof, tiles, sheet metal with seams, a flat roof with a clear edge and a
   wall shadow, solar panels, a roof terrace? Count the roof area. More than half -> `BUILD`.
2. Is the patch a very small piece (about 200 px or less) wedged between roofs or along a roof edge, showing roof
   surface, a wall or a roof-edge shadow and no clear foliage? -> `BUILD`. Dense housing is mostly building; a speck
   of dark between roofs is not tree unless leaves are clearly visible.
3. Is it a large flat surface of the same grey or brown as the yards and ground around it, with no ridge, no roof
   edge or wall shadow, or a walled courtyard, concrete slab, tank platform, cemetery plot, unfinished roofless walls?
   -> `DEV`. In a crowded, low-contrast settlement, a big patch that is a mix of small roofs, yards and passages is
   `DEV` unless roofs clearly fill more than half of it.
4. Sheds, huts, containers and yurts with a visible roof are `BUILD`; a free-standing wall or fence strip is `DEV`.
5. A shadow cast on open ground (not touching a roof edge in a way that merges with it) takes the class of the ground
   beneath it (`DEV` for paving, yard or street verge, `RANGE` for grass).

### R5. Tree or Rangeland (the second most common disagreement)
1. Do you see rounded crowns, lumpy or billowy texture, dark gaps or shadow between crowns, or palms and tall trees,
   including bright-green dense hillside or thicket canopy? -> `TREE`. Dense wild woody cover on a hillside or in a
   woodland counts as `TREE` even if it is low, bright green or scrubby.
2. Is the surface smooth, even or finely fuzzy with no crown outlines and no shadow relief (grass, tall weeds, vines
   over a slope, reeds, mown or dry lawn, open meadow, a clearing in forest)? -> `RANGE`.
3. Low shrub clumps without a shadow of their own, scattered in dry ground or grass, and clipped hedges or garden
   shrubs less than a tree crown in size -> `RANGE`. Tree rows and shade trees with a visible crown and shadow -> `TREE`.
4. Mixed garden patch (lawn with a few trees): count the crown area; if crowns cover more than half, `TREE`,
   otherwise `RANGE`.
5. Leafless trees with visible bare crowns and shadows are still `TREE`.
6. Green or olive ground between houses, even dull or half in shadow, with plant texture and no pavement edge is `RANGE`
   (not `DEV` or `BARE`).

### R6. Agriculture
1. Is it an open field of crop rows, terraced paddies with bunds, or an orchard or vineyard with rows at field scale?
   -> `AGRI`.
2. Small raised garden beds, timber-framed vegetable plots, allotments among houses, weedy bunds between plots, rows
   of young planted trees in a forest clearing, dry walled plots with only faint furrows -> `RANGE`.
3. Fallow or ploughed field with the field pattern still clear -> `AGRI`; a pale patch with no pattern -> `BARE`.

### R7. Water
1. A smooth, glossy or uniform surface with a defined shoreline: pond, stream, flooded plot, swimming pool, a bright
   green duckweed or algae mat on a pond with a sharp margin, a rectangular saturated-blue area with no roof ridges
   or folds beside a house (pool) -> `WATER`, even if the colour looks like a lawn. Check the detector's
   `sam3_water_pct`; above about 50 it supports `WATER`.
2. Grass with texture and no distinct edge, or soggy ground with plants showing through -> `RANGE`.
3. A blue surface with ridges, folds, weights or a roof frame (tarp on a roof or shed) -> `BUILD`.

### R8. Sports fields and parks
1. Artificial or red-clay pitches, tennis courts and paved courts -> `DEV`.
2. Mown natural grass pitches, bowling greens and lawns -> `RANGE`.
3. Sand arenas -> `DEV` (R1 step 4).
