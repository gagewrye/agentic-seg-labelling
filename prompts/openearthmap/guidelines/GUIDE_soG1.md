Version soG1
Revised from version 0 using the round-0 labellers' notes, their agreement table, and a gold set of eight tiles with the dataset's own labels.

# Labelling guideline

You get one image tile at a time (512 x 512 px, shown enlarged 3x; 1 original pixel is 0.25 to 0.5 m on the ground, so a
tile is roughly 130 to 250 m across). Outlines of numbered patches are drawn on it. For every patch number give one code.
Label what the patch mostly is. If nothing covers more than half, give the code with the largest single share.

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
disagree, the picture wins. In particular, a "building" hint on an unroofed slab, yard or rubble heap is wrong (rule C).

## Rules that decide the hard cases

First look at the whole tile and decide its setting: settlement, forest, farmland or open natural ground. Several rules
depend on it. Then use the section that fits the patch. In each section take the tests in order and stop at the first
that applies.

### A. Bare soil, sand, dirt, rubble (BARE / DEV / RANGE / ROAD)

1. A strip that vehicles drive along: go to section B.
2. Ploughed, bunded or planted plot: go to section E.
3. Strip between a carriageway and a sidewalk, wall or house front, even if it is bare soil or thin worn grass: `DEV`.
4. Bare ground belonging to a settlement: yards, courtyards, walled or fenced lots, corrals, plazas, work yards, building
   plots, ground between houses: `DEV`. This holds for loose, sandy, red or brown soil alike, and for large lots too.
   Do not use `BARE` because the soil looks loose.
   Exception: the settlement stands in continuous grass, and the soil is just a worn or muddy part of that grass with
   soft edges and no wall or paving around it: `RANGE`.
5. Heaps of rubble, stone, timber or building material, and construction earthworks: `DEV`.
6. Small bare or pale spots inside continuous forest or thicket, no larger than a few crowns: the class of the vegetation
   around them, usually `TREE`.
7. Sports surface of clay or sand: `DEV`.
8. Open natural ground (hillside, desert, rock, river sand) that is not enclosed or built on: `BARE`. Darker stains,
   erosion cracks and thin footpaths crossing it stay `BARE`.
9. Soil with scattered dry grass or low scrub over more than half of it: `RANGE`; less than half: `BARE`.

### B. Roads, tracks, paved ground, vehicles (ROAD / DEV)

1. Street, paved or unpaved, that runs through or past a settlement and serves several plots: `ROAD`. This includes side
   lanes and dead-end lanes between rows of houses, and paved widenings of the street where cars stop.
2. The dataset draws only the driven carriageway as `ROAD`, as a strip of even width. Shoulders, verges, sidewalks and
   frontage are not road. When a patch takes in the street plus its sides, compare the areas: if the driven strip is less
   than half and the rest is mostly yard, verge or paving, give `DEV`; if the rest is mostly one other class, give that.
3. Pale dirt track through forest or fields with no houses along it: `DEV` (compacted soil).
4. Footpath, sidewalk, garden path, or paved crossing over a verge: `DEV`.
5. Forecourt, driveway apron, parking lot, factory or work yard: `DEV`. A marked lane between parking bays: `ROAD`.
6. Vehicle patch: there is no vehicle class. Give the code of the surface under and around it: `ROAD` on a street or
   shared lane, including cars parked along its edge; `DEV` in a private driveway, yard or parking lot.
7. Tree crowns hanging over a street: `TREE` where crowns cover more of the patch than visible road does.

### C. Roofs, slabs, walls, slivers (BUILD / DEV)

1. A roof is visible (sheet metal, tile, thatch, concrete roof with parapet, tent, yurt, shade-cloth shelter): `BUILD`.
   Signs of a roof: a ridge or two differently lit slopes, a sharp straight outline, a shadow cast on the ground beside it.
2. No roof: a wall grid, foundation, unfinished rooms, or a flat blotchy grey or brown surface that lies at ground level,
   is ringed by a thin wall and casts no shadow of its own: `DEV`. In hazy, low-contrast settlements check every
   "building" outline for this; walled concrete or dirt yards look like dull roofs.
   If such a wall grid is overgrown with grass or water plants: `RANGE`.
3. Heap of stone, planks or scrap, or a pale slab in a garden: `DEV`.
4. Large patch mixing small roofs, yards and plants: compare roofs, ground, crowns and grass separately and give the
   largest. Do not default to `TREE` because the patch is dark; roof pieces and dark roofs count as `BUILD`.
5. Thin sliver along a roof edge or between two roofs, too narrow to show any ground of its own: `BUILD`. If ground is
   visible in it, give that ground's code (`DEV` for soil or paving, `RANGE` for grass).

### D. Trees, bushes, grass (TREE / RANGE)

1. Shadow is not a class. A dark area on the ground beside a tree or house takes the code of the ground it falls on: grass
   or garden is `RANGE`, paving or yard is `DEV`. Compare with the lit ground right next to it. Do not give `TREE` to a
   shadow. Within closed forest, dark gaps between crowns are `TREE`.
2. Crowns that can be picked out (rounded or star-shaped outline, lit side and dark side, own shadow), including palms,
   leafless trees, hedges and garden rows of bushes taller than the grass: `TREE` where they cover the larger share.
3. Continuous woody cover with a lumpy, grainy canopy, with many small crowns and dark gaps, is `TREE` even if it is low,
   bright green or shrubby. On a forested tile this includes lighter or smoother green patches enclosed by the forest and
   small openings a few crowns wide.
4. Smooth, even, carpet-like green cover with no separate crowns and hardly any internal shadow (tall grass, creepers,
   reeds, low weeds), on a slope or open plot: `RANGE`, even when it is dense and deep green.
5. A large clearing where grass, stumps or soil show between scattered small trees: `RANGE`; its separate trees are
   `TREE` where they have their own patch.
6. Gardens and plots around houses that mix lawn, beds, low shrubs and a few trees: `RANGE`, unless outlined crowns
   (without their shadows) clearly cover more than half.
7. Scattered bushes in grass: `RANGE` unless the bushes close up into a thicket that hides the ground.
8. Lawn, mown grass, dry yellow grass, natural-grass pitch: `RANGE`. A plot worn down to pale soil with only traces of
   grass, inside a settlement: `DEV`.

### E. Crops (AGRI / RANGE / BARE)

1. Field with crop rows, furrows, or paddies divided by low banks, set in farmland or a valley floor: `AGRI`, also when it
   is harvested, flooded, brown or bare. Pale dry spots inside such a field stay `AGRI`.
2. Orchard or vineyard in regular rows, including the soil between rows: `AGRI`.
3. Rows of young trees or ridges in a clearing cut out of forest: this is replanting, not a crop: `RANGE`.
4. Small framed or walled squares of green among houses, garden beds and allotments: `RANGE`.
5. Grass or weeds without visible rows: `RANGE`.

### F. Water (WATER)

1. Flat, evenly coloured yellow-green or lime film with no leaf texture, lying in low ground or against house walls, is
   pond water covered by algae or duckweed: `WATER`. If the green shows leaf texture or tufts: `RANGE`.
2. Blue or turquoise rectangle or oval at ground level in a garden or terrace, with a rim: a pool, `WATER`, even when a
   detector calls it a building. A wrinkled blue sheet lying over a roof or shed is `BUILD`; over goods or ground, `DEV`.
3. Stream bed or ditch: `WATER` where water is visible over the larger share; otherwise the code of what covers it.

### G. When to use UNSURE

Only for black no-data areas or patches where no rule above gives an answer. A dark patch is not `UNSURE`: use D1 or C4.
