Version hS1
Revised from labeller h0a's note files (B0 to B13) on the cases its labellers found unclear; no agreement table was used.

# Labelling guideline, version hS1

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

Each group below is a set of ordered tests. Take them in order and stop at the first that applies.

### 1. Vehicles (cars, vans, lorries)
There is no vehicle class. Code a patch that is mostly vehicles by the ground the vehicles sit on.
1. Vehicles on a carriageway, street lane or dirt track that carries through traffic: ROAD.
2. Vehicles in a marked parking bay, car park, driveway or yard: DEV.
3. Otherwise: apply the test for the ground under them (sections 3 to 5).

### 2. Road edges, kerbs, medians and shoulders
1. A strip that vehicles drive on (a lane): ROAD.
2. A kerb, sidewalk, pavement or raised median island beside the lanes: DEV.
3. An unpaved shoulder at the road edge: ROAD if vehicles use it, otherwise BARE.

### 3. Unpaved, unvegetated ground (BARE vs DEV vs ROAD)
1. A continuous earth or sand strip running between walls or houses that vehicles use to pass through: ROAD.
2. A surface laid out for sport or play (pitch, court, arena, playground) or a gravel or concrete lot: DEV.
3. A smooth, flat, trodden or hard-looking compacted yard surface (for example red earth worn by footfall): DEV.
4. Loose sand, dune, salt crust, rubble or grainy earth with no vegetation over half the patch: BARE.
5. Grass or shrub covers more than half the patch: RANGE (or TREE under section 4).

### 4. Vegetation: TREE vs RANGE
1. Individual crowns, round or palm-shaped, with shadows beneath them, cover more than half the patch: TREE.
2. Dark, clumped, shadowed canopy with a rounded outline (dark shrub clumps, hedgerow strips): TREE.
3. Bright or pale open grass with scattered bushes and no crown shadows: RANGE.
4. Leaf-off trees with ground showing between crowns: score the patch by its crowns; if crowns cover less than half, use the ground class (RANGE where grass or herbs show, BARE where soil shows).
5. A crown edge next to roof shadow at a tile border: TREE if the outline is round and textured; BUILD if the edges are straight.

### 5. Cropland vs bare ground (AGRI vs BARE vs DEV)
1. Crop rows, furrows, planted rows (orchard, vineyard, plantation), paddy strips or garden beds in rows: AGRI.
2. Brown tilled soil bounded by a field edge or dike: AGRI.
3. Pale, almost white, flat plot with no rows, furrows or edges to the field, and no crop: BARE.
4. Dark, flat strip with painted lines or a parking layout: DEV. Dark strip with furrows: AGRI.

### 6. Buildings vs ground (BUILD vs DEV vs BARE)
1. A roof or structure with a visible edge and a shadow on one side (flat roof, tarp over a structure, round water tank with a rim, blue roof): BUILD.
2. A dark shadow strip along a wall on paved ground, with no roof edge: DEV.
3. A flat yard beside a house with no roof edge: DEV if hard and paved-looking, BARE if earth or sand (section 3).

### 7. Water (WATER vs TREE vs DEV vs BUILD)
1. Water surface covers more than half the patch (lake, pond, river, pool water): WATER. A basin of teal water in a yard is WATER.
2. Dark water with trees at its edge where water covers less than half: TREE.
3. Pool deck, driveway or paving around a pool: DEV.
4. Blue or teal roof with a roof edge: BUILD (section 6).

### 8. Unsettled patch
1. If a patch is large and spans road, building and bare ground at once, and no test above shows which covers more than half: UNSURE.
