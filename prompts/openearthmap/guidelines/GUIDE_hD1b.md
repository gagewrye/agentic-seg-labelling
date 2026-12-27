Version hD1b
Revised from the h0a and h0b labeller notes (tiles T001 to T047) and agree_h0a_h0b.csv, where the pairs with the most disagreed area were RANGE/TREE, BARE/DEV, BARE/RANGE, BUILD/DEV, DEV/ROAD and BARE/ROAD.

# Labelling guideline, version hD1b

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

Work through groups A, F, B, C, D and E in that order. Within a group, stop at the first test that applies. "Covers" means
more than half the patch's area. Code the surface a patch shows, not the look of an object on it.

**A. Roofs and structures** (BUILD against DEV, TREE, ROAD)

- A1. A roof outline, or a flat uniform roof surface, covers the patch: BUILD. Round water tanks, sheds and satellite dishes
  on a plot count as roof: BUILD.
- A2. Shade is not a roof. Dark shadow along a wall, a dark narrow gap between buildings, or canopy shade at a roof edge with
  no roof outline does not make BUILD. Go on to group F, then B (for crowns) or C (for the surface).

**F. Water**

- F1. A smooth, uniform, dark or teal surface with no texture covers the patch: WATER. This includes a swimming pool, even a
  teal basin in a yard, and a dark pond. The detector's water share is a hint only.
- F2. Paving round a pool, driveways and pale patio slabs are not water: go on to group C.

**B. Vegetation** (TREE against RANGE, AGRI, BARE)

- B1. Discrete rounded crowns with cast shadow cover the patch: TREE. Palm clusters with visible crowns count as TREE.
- B2. Regular rows of trees with cultivated ground between them, such as an orchard or vineyard: AGRI.
- B3. Rows of young planted trees on pale ground with no cultivated pattern: TREE.
- B4. Bushes, shrubs, scrub, grass and lawns with no tree crowns cover the patch: RANGE, however dense the bushes are. Shadow
  alone does not make a crown. A marked sports pitch is not this case; see C2.
- B5. Leaf-off trees with the ground showing through the branches: RANGE if the ground covers more than half the patch.
- B6. A hedge or tree line along a field edge: TREE if discrete crowns show; RANGE if it is grass with no crowns; AGRI if it
  is a planted margin that belongs to a crop field.

**C. Bare, compacted and cultivated ground**

- C1. Parallel furrows, ploughed rows or regular beds (vegetable beds, fenced grids) cover the patch: AGRI, even when the soil
  is bare brown.
- C2. A marked sports pitch, riding arena or court with a rectangular boundary or line markings: DEV, including sand and clay
  surfaces.
- C3. Green plant cover (grass, shrub or herb) covers more than half the patch: RANGE. Sparse brown shrubs covering less
  than half stay in this group and go on to C4 or C5.
- C4. A sealed or slab surface with sharp joints or straight edges (concrete, asphalt, paving, plaza, building foundation,
  driveway): DEV.
- C5. Loose or grainy soil, sand, dust, rubble, or a pale plot with no furrows, rows or crop: BARE. A trodden, flat,
  hard-packed yard or lot bounded by walls: DEV. Unpaved and unvegetated but walled and worn: DEV; unwalled and loose: BARE.

**D. Roads, lanes, kerbs and vehicles**

- D1. Vehicles: code the surface under the vehicle, not the vehicle. A car in a marked bay or car park: DEV. A car on a
  carriageway, or parked at a street kerb: ROAD. Apply the same test to every vehicle in the tile.
- D2. Kerb, sidewalk, pavement strip, median island, or a shoulder that vehicles do not drive on: DEV.
- D3. A carriageway or vehicle lane that runs through the tile and joins other roads or lanes, including a lane between
  parking lots: ROAD.
- D4. A dirt track or alley: ROAD if it is a through-route for vehicles (it continues past the patch and connects places).
  A dead-end alley, footpath or yard edge is not a road: go on to C5.
- D5. A sliver at the tile edge between a kerb and a carriageway: take the side of the kerb where the patch centre falls
  (carriageway: ROAD; pavement: DEV).

**E. Unsure**

- E1. If no class covers more than half the patch and the patch splits between classes with no dominant one (for example road
  and roof edge), code UNSURE. Do not use UNSURE for shade, for a vehicle, or where one class covers more than half the patch.
