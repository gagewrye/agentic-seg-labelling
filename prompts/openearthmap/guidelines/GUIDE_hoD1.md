Version hoD1
Revised from GUIDE_v0 using the round-1 notes of labellers h0a and h0b on setA (notes B0-B13) and their agreement table agree_h0a_h0b.csv.

# Labelling guideline, version hoD1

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

Take them in order and stop at the first that applies. "Majority" always means more than half of the patch area; when a
patch mixes two things, first find which one covers more, then apply the rules to that thing only.

### A. Things that are not land cover
1. **Vehicles** (cars, trucks, buses; `sam3` = "vehicle" or visible in the picture). There is no vehicle class and the
   hint never decides the code. Code the surface the vehicle stands on:
   - in a parking lot, marked off-street bays, a car-park aisle that ends inside the lot, a yard, a driveway or a forecourt -> `DEV`;
   - on a carriageway, or parked in a kerbside lane that runs along a street -> `ROAD`;
   - a lane that crosses a parking lot and connects to a street at both ends -> `ROAD` (published rule).
   A row of cars all in one car park gets the same code, `DEV`, for every car.
2. **Shadows.** A shadow is not a class. Code the surface the shadow falls on: a dark strip of ground along a wall is
   the ground class (`DEV`, `ROAD`, `BARE`), not `BUILD`. Shadow cast onto a roof stays `BUILD`; shadow under a canopy
   edge stays `TREE`.
3. **Small objects on a surface** (satellite dishes, AC units, rubbish, a tank standing on a roof) take the code of the
   surface under them. A free-standing round or square water tank on the ground in a yard is a structure -> `BUILD`.

### B. Water
4. `WATER` when the surface is smooth and flat with no texture (no crowns, no furrows), whether blue, teal, green or dark,
   and either has a clear rim (pool) or a natural shoreline. A dark smooth patch with trees only around its edge is
   `WATER`; a dark patch with lumpy, rounded texture is `TREE`.
5. A blue or teal object that has a roof shape (ridge line, eaves, casts a shadow on the ground beside it) is `BUILD`, not
   `WATER`. Pool decks and patio paving around a pool are `DEV`.

### C. Roof or ground (BUILD vs DEV / BARE / ROAD)
6. `BUILD` if the patch is mostly a roof. A surface is a roof if at least one of these holds: it casts a shadow onto the
   ground on one side; it has a raised rim, parapet or ridge; it carries roof objects (tanks, AC units, solar panels);
   it is corrugated sheet or tiles. A tarp or sheet stretched over a frame is a roof -> `BUILD`.
7. It is ground (go on to section D) if any of these holds: vehicles, people or paths are on it; it connects without a
   step to a street or to the gaps between buildings; walls cast shadows onto it; it lies between buildings rather than
   on top of them. A narrow dark gap between two buildings is ground.
8. If neither rule 6 nor rule 7 decides and the patch is small (a sliver at a roof edge or tile edge), give it the code of
   the neighbouring patch it continues most of its boundary with.

### D. Paved and earthen ground (ROAD vs DEV vs BARE)
9. **Strips at the road edge.** Sidewalks, kerbs, footpaths and paved median islands -> `DEV`. A grass median or verge
   -> `RANGE`; a verge of trees -> `TREE`. A shoulder flush with the carriageway and of the same surface -> `ROAD`.
10. **Unpaved lanes and tracks** (dirt, sand). `ROAD` if it is a strip of roughly even width, wide enough for a car (about
   3 m or more, which is 6 px or more in the original tile), that joins two other roads or runs on through the tile.
   A dead-end gap, a strip narrower than a car, or the widened open earth beside a lane is not road: go on to rule 11.
   A narrow path through fields or scrub is `ROAD` only if wheel tracks show; otherwise it takes the code around it.
11. **Bare earth inside a settlement.** Earth (sand, dirt, red or brown soil) with no vegetation that lies inside the
   built-up area - touching buildings or walls, enclosed in a compound, a yard, a courtyard, an open lot or square between
   houses - is compacted soil -> `DEV`. This holds for large open earth squares between houses too.
12. **Bare earth outside a settlement.** Sand, dunes, rock, gravel bars, salt crust, eroded or natural-looking earth that
   is not enclosed by buildings or walls -> `BARE`. A cleared, graded site with machines, spoil heaps or foundations is a
   construction site -> `DEV`.
13. **Managed sport and leisure surfaces.** A pitch, court, track, riding arena or sand playground with a regular
   outline (rectangle or oval, line markings, fence, goals) -> `DEV`, whatever the surface (grass, clay, sand, artificial).
   Lawn around it without markings follows section E.

### E. Vegetation (TREE vs RANGE vs AGRI) and vegetation vs bare ground
14. **Cultivated land first.** `AGRI` if the patch shows field geometry: straight-edged plots in a mosaic of fields,
   parallel furrows or crop rows, a grid of vegetable beds, or trees in regular rows (orchard). This holds when the
   field is bare: ploughed, pale fallow or freshly worked soil inside a field mosaic is `AGRI`, not `BARE`. The bare
   alleys between orchard rows are `AGRI`. A smooth, evenly coloured green plot with straight edges among trees is `AGRI`;
   an unevenly textured one with ragged edges is `RANGE`.
15. **Strips between fields** (bunds, dikes, margins, hedgerows): `TREE` if they hold crowns that cast shadows; otherwise
   `RANGE`.
16. **TREE vs RANGE by height.** `TREE` if most of the patch is crowns that stand up from the ground: rounded or lumpy
   3-D texture and a shadow on the ground at least about a third as wide as the crown. Leaf-off deciduous crowns
   (grey-brown, with radiating branch texture) are `TREE` just like green ones. Low bushes and shrubs with little or no
   shadow, scrub, heath, hedges trimmed close to the ground, grass and lawns -> `RANGE`.
17. **Mixed grass and trees** (gardens, parks, cemeteries, open woodland, forest edges, clearings): estimate the share
   covered by crowns. More than half -> `TREE`; otherwise the ground under and between them decides: grass -> `RANGE`,
   paved or stone graves and paths -> `DEV`. Open brown ground under leaf-off trees counts as covered when crowns are
   above it.
18. **Sparse vegetation on bare ground.** If grass or shrubs (green or dry, recognisable by tufted or speckled texture)
   cover more than half the patch -> `RANGE`. Otherwise code the ground: `BARE` outside a settlement (rule 12), `DEV`
   inside one (rule 11).

### F. Last resort
19. `UNSURE` only if no rule above settles it and you cannot see what more than half the patch is. Do not use `UNSURE`
   for a patch that is merely mixed: apply rule 8 (neighbour it continues) or the majority test instead.
