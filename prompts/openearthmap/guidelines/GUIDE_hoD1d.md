Version hoD1d
Revised from GUIDE_v0 using the notes of two labellers (h0a, h0b; 14 batches each) and their patch-by-patch agreement table.

# Labelling guideline, version hoD1d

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

### How to use them

- Decide first what covers the most area in the patch. Then, if two codes still compete, go to the section for that pair.
  Within a section take the tests in order and stop at the first that applies.
- Look at the whole tile before a single patch: lanes, field grids, yards and car parks only show in context.
- Pixel sizes below are original pixels; the enlarged picture shows them 3x.
- `UNSURE` is a last resort. If you can narrow it to two codes, use the section below and give a code.

### A. Shadow, vehicles and small objects

1. **Shadow.** Never code the shadow itself. Code the surface it falls on, read from the lit surface that continues out of
   it: a dark strip along a wall is `DEV` beside paving, `ROAD` on a lane, `BARE` on open earth, `RANGE` on grass.
   A shaded side of a tree crown stays `TREE`; a shaded roof slope stays `BUILD`.
2. **Vehicles** (any patch that is a car, truck, bus or trailer, parked or moving). There is no vehicle class, and the
   `vehicle` hint does not mean `ROAD`. Code the ground under it:
   - on a carriageway or street, including cars parked along the kerb in line with the street: `ROAD`;
   - in a car park (marked bays, rows of cars side by side), driveway, courtyard, depot or yard: `DEV`;
   - on open earth or grass away from any lane or yard: the code of that ground.
3. **Tanks and small structures.** Round water tanks, sheds, containers used as rooms, and tarp or sheet roofs: `BUILD`.
4. **Blue or teal patches.** Ribs, a ridge, straight roof edges or a cast shadow: `BUILD`. Flat, even colour set down in
   paving or lawn, with a rim: pool, `WATER`. The paved deck around a pool is `DEV`.
5. **Dark, smooth patches among trees.** `WATER` only if the surface is even, without leaf texture, and has a clear bank
   line. Otherwise it is shaded canopy: `TREE`.

### B. Paved ground: ROAD or DEV

1. Part of a strip that runs on through the tile or joins other lanes at its ends, and is wide enough for a car
   (about 6 px or more): `ROAD`. This includes streets, lanes between house blocks and the driving aisles that run
   between rows of parking bays.
2. Sidewalk, kerb strip, raised median or paved traffic island, when it is outlined as its own patch: `DEV`. If the patch
   holds both carriageway and sidewalk, code the larger part. A planted median or verge is `RANGE` or `TREE` (section E).
3. Parking bays, driveways to one property, forecourts, loading areas, plazas, courtyards, patios: `DEV`.
4. Gaps between buildings that are too narrow for a car, or that end at a wall: `DEV`.

### C. Unpaved ground: ROAD, BARE, DEV or RANGE

Use this for soil, sand, gravel or dust. Take the tests in order.

1. **Lane.** A track that keeps a steady width, continues beyond the patch and links places, or shows wheel ruts:
   `ROAD`, even though it is soil. This holds for lanes between houses and tracks across open land. A footpath too narrow
   for a vehicle does not count: go on to the next tests. An open space that vehicles merely could cross is not a lane.
2. **Plants.** Grass, scrub or weeds cover more than half of the patch, green or dry: `RANGE`. Scattered shrubs with sand
   or soil dominating between them do not make it `RANGE`; go on. (For farm plots use section D first.)
3. **Made surface.** Construction site, laid gravel or concrete hardstanding, building foundation, sports court or pitch,
   riding arena: `DEV`.
4. **Yard or gap.** Smooth, trodden soil in a small space tied to buildings: a gap between houses, or a yard with
   buildings or their walls directly on at least two sides, and no larger than a few of the neighbouring houses: `DEV`.
5. **Everything else that is earth**: `BARE`. This covers open plots inside a settlement, large cleared lots, big walled
   plots that are mostly empty, desert, dunes, salt crust, rubble and soil heaps, road-shoulder earth. A pale or hard
   look alone does not make open earth `DEV`.

### D. Farmland: AGRI or something else

1. Ground inside a field shape (straight or regular edges, field banks, neighbours of the same pattern) or with plough
   lines, crop rows or planting beds: `AGRI`, also when it is bare, brown, pale or freshly worked. A pale spot inside a
   field is still `AGRI`.
2. Small vegetable plots with visible beds or rows: `AGRI`. Garden lawn or mixed garden green without rows: section E.
3. Orchard or vineyard, meaning evenly spaced crop trees in rows: `AGRI`, including the soil between the rows. Rows of
   young trees in a clearing inside a forest are a forest plantation: `TREE`.
4. Smooth, even green ground with field edges: `AGRI`. The same green in a clearing, verge, park or yard: `RANGE`.
5. Strips between fields: tree crowns or a hedge with shadow: `TREE`; a low bank narrower than about 10 px with fields on
   both sides: `AGRI`; a wider strip of grass or weeds: `RANGE`.
6. Bare soil with no field edge, no rows and no plough lines: section C.

### E. Green or woody cover: TREE or RANGE

1. Rounded crowns, or a lumpy canopy with dark gaps, or a shadow cast on the ground beside it: `TREE`. Dense closed canopy
   is `TREE` even if single crowns cannot be told apart.
2. Leafless trees: visible branch pattern, pale crowns or long branch shadows: `TREE`, although brown ground shows
   through. Code `RANGE` only when open ground, not branches, fills more than half of the patch.
3. Smooth or finely grained surface with no height and no shadow: grass, `RANGE`.
4. Low shrubs, heath or scrub: small tufts, no cast shadow longer than the plant is wide: `RANGE`, even when dense.
   If the plants stand clearly above their surroundings with a shadow to show it: `TREE`.
5. Grass with scattered trees, including gardens, cemeteries and verges: `TREE` if crowns cover more than half of the
   patch, otherwise `RANGE`. Cemetery plots with low greenery between graves: `RANGE`.
6. Sports pitches with markings, goals, a fence or a regular outline: `DEV`, natural or artificial grass, clay or sand.
   Lawn beside the pitch, parks and golf grass: `RANGE`.

### F. Roof or not: BUILD against DEV, BARE, TREE and ROAD

1. A straight roof edge with a shadow on one side, a ridge, ribs, or walls seen from the side: `BUILD`. Pale, grey, rusty
   and dark roofs all count, and so does a half-built house whose walls form rooms.
2. Flat grey or pale patch with no roof edge and no shadow of its own, at the same level as the ground around it: ground.
   Use section B if paved, section C if earth.
3. The `building` hint settles it for `BUILD` only when tests 1 and 2 leave you undecided. A hint of `none` is no
   evidence against a roof.
4. A tree over a roof, or a sliver on a roof edge: code whichever covers more than half. In a sliver between roof and
   street, code the side that holds more of its area, not the more noticeable one.
5. A walled plot is not a building. Code the ground inside it.
