Version ohD1
Revised from GUIDE_v0 using the blind r0a and r0b labeller notes (14 tiles each) and agree_r0a_r0b.csv (largest gaps: BUILD/DEV, BARE/DEV, DEV/ROAD, RANGE/TREE, and vehicle patches).

# Labelling guideline, version ohD1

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

Each block is a set of ordered tests for one pair of codes. Take them in order and stop at the first that applies.

**Vehicles (no vehicle code).** A patch that is a car, lorry or machine is coded by the ground under it, as if the vehicle were not there.
1. On a street, carriageway or through lane: `ROAD`.
2. In a parking bay, driveway, yard, lot or construction site: `DEV`.
3. Otherwise: the code of the ground it sits on.

**BUILD vs DEV (roofs and walls).**
1. Roof planes cover more than half the patch, or a roof edge is visible under shadow: `BUILD`.
2. Walls with no roof (shells, unfinished foundations, ruins without a roof): `DEV`, as a construction site.
3. Deep shadow with no roof edge or building outline visible, so the ground cannot be read: `UNSURE`.
4. Otherwise: `DEV`.

**BARE vs DEV (bare earth).**
1. Ground that shows human use (tyre or foot tracks, trampling, hard-packed surface, hay or manure, a house yard or compound courtyard, a pen, a town square, a plaza, a sports or riding ground): `DEV`.
2. Natural earth, sand or loose rock with no sign of use (open desert, unused lots, roadside rubble far from buildings): `BARE`.
3. Otherwise: `DEV`.

**DEV vs ROAD (tracks, lanes and paths).**
1. A track or lane wider than a parked car that carries vehicle traffic between places (through streets, farm tracks, lanes between warehouses), paved or unpaved: `ROAD`.
2. A narrower path for pedestrians (footpath, sidewalk strip, path through a park), including one that runs beside a road: `DEV`.
3. A yard, driveway, parking bay or lot: `DEV`.
4. Otherwise: `ROAD` if vehicles can use it, `DEV` if not.

**TREE vs RANGE (and TREE vs DEV for street trees).** Judge by visible crowns and shadows, not by height.
1. Crowns or crown shadows of individual trees or tree groups cover more than half the patch: `TREE`. Leaf-off deciduous crowns count when their shapes or shadows are visible.
2. Otherwise, if the patch is herbaceous, low bushy or shrub cover with no crown shapes or shadows: `RANGE`.
3. Otherwise, the code of the ground beneath (a sidewalk strip under a tree canopy is `DEV`, a street under canopy is `ROAD`).

**Sports, graves and riding grounds (DEV vs RANGE, DEV vs BARE).**
1. A line-marked pitch, court, sand riding arena, or a paved or slab grave field: `DEV`.
2. Grass lawns in a cemetery, park or golf course, or a grass verge between sidewalk and road: `RANGE`.
3. Otherwise: follow the BARE vs DEV rules.

**RANGE vs AGRI (gardens and planted ground).**
1. Rows of crops, furrowed or row-planted fields, orchards, paddies in cultivation: `AGRI`.
2. Garden or allotment plots with lawn, shrubs, sheds or a few beds: `RANGE`.
3. Fallow or weedy ground with no regular rows or furrows: `RANGE`.

**WATER vs RANGE.**
1. Smooth, flat, water-covered surface (duckweed, algae or still water) with no visible vegetation structure: `WATER`, even when `sam3_water_pct` is 0.
2. Otherwise: `RANGE`.

**No-data pixels (UNSURE vs others).**
1. Black pixels with no image content cover more than half the patch: `UNSURE`.
2. Otherwise: code the visible ground.
