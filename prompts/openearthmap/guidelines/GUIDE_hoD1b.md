Version hoD1b
Revised from version 0, using the notes of two labellers (h0a, h0b) and their agreement table (0.83 of patches the same).

# Labelling guideline, version hoD1b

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
disagree, the picture wins. `sam3` = "vehicle" is never a reason to choose `ROAD`: use rule A.

## Rules that decide the hard cases

How to use them: find the section that fits the patch, take its tests in order, stop at the first that applies.
Sizes: 1 m is about 2 to 4 original pixels, so about 6 to 12 pixels in the enlarged picture. "Vehicle width" is about
2.5 m; if a car is visible in the tile, compare with it.

### 0. Every patch
1. Judge only what is inside the outline, by area. Neighbouring patches help to identify a surface, never to outvote it.
2. More than half one class: that class. If no class has half, the class with the largest share.
3. Shadow is not a class. Label the surface the shadow falls on, read from its lit continuation. If the surface cannot be
   read at all: between or beside buildings `DEV`; among tree crowns `TREE`; on a street `ROAD`.
4. Thin slivers follow the same rules: label the surface under them, not the larger object they touch.
5. `UNSURE` only when two classes remain equally likely after all the tests below.

### A. Vehicles: label the ground under them
1. On a carriageway, moving or parked parallel along its edge: `ROAD`.
2. In a car park, in marked bays set off from the driving lane, on a driveway, in a yard or courtyard: `DEV`.

### B. Paved ground: `ROAD` or `DEV`
1. Carriageway, or a lane that vehicles drive through between streets, blocks or parking rows: `ROAD`.
2. Parking bays, or a car-park patch that mixes bays and aisle: `DEV`. A patch that is only the driving aisle: `ROAD`.
3. Sidewalk, kerb strip, raised median island, paved shoulder outside the lane edge, plaza, patio, pool deck, private
   driveway: `DEV`. If the strip is mostly grass or crowns, use section E instead.
4. Paved alley or gap between buildings: `ROAD` if it is at least a vehicle wide and open to a street at both ends; else
   `DEV`.

### C. Unpaved earth, sand or gravel: `ROAD`, `DEV`, `BARE`, `RANGE` or `AGRI`
1. Vegetation, dry grass included, covers more than half: section E. Cultivated plot: section D.
2. A strip of fairly even width, at least a vehicle wide, that runs on through the patch to other streets or tracks
   (wheel marks help): `ROAD`. This includes dirt streets and through-lanes in settlements. A widening of the same street
   stays `ROAD` as long as the through-route fills most of the patch.
3. A path too narrow for a vehicle, or a dead-end gap between houses or walls: `DEV`.
4. Made or worked surface: riding arena, clay or sand sports pitch, construction site, building foundation, levelled
   gravel lot, a lot with parked vehicles: `DEV`.
5. Small earth yard or courtyard that belongs to a house: enclosed by buildings or walls on at least three sides and no
   larger than the roofs around it: `DEV`.
6. All other open earth, sand, rock or rubble: `BARE`. This includes open plots and large dirt grounds inside a settlement,
   sandy lots, playground sand, dunes, desert and pale salt-crusted ground. Colour or a smooth, trodden look alone does
   not make it `DEV`.

### D. Fields: `AGRI` or `BARE`, `RANGE`, `TREE`
1. Plough lines, crop rows, planting beds or an even crop cover inside a plot with clear edges: `AGRI`, also when the soil
   is bare, brown or very dark. Small fenced vegetable beds in a grid count.
2. A bare or stubble plot with straight or clear field edges that lies among other fields: `AGRI`.
3. Pale or bare ground with ragged, irregular edges and no rows or furrows: `BARE`, or `RANGE` if plants cover over half.
4. Orchard or vineyard, trees in regular rows for a crop: `AGRI`, including the ground between the rows. Young forestry
   planting in rows inside or beside woodland: `TREE`.
5. Strips between fields: crowns with shadow `TREE`; grass or low green growth `RANGE`; bare ridge or furrow edge `AGRI`;
   a track a vehicle wide `ROAD`.
6. Smooth green ground with no rows, no crop edges and no field pattern around it: `RANGE`.

### E. Vegetation: `TREE` or `RANGE` (and `BARE`)
1. Rounded or clumped crowns that stand above the ground (they cast a shadow, or show a lit side and a dark side) cover
   more than half: `TREE`. This includes palms, hedgerows, tall shrub clumps and garden trees.
2. Closed canopy with rough, lumpy texture: `TREE`, even if single crowns cannot be separated.
3. Leafless crowns count as crowns: pale or grey-brown branches that radiate or make a fuzzy rounded shape are `TREE`.
   Flat brown ground or leaf litter seen between them is `RANGE` when it fills more than half.
4. Low growth without its own shadow (grass, weeds, heath, low scrub, dry brush): `RANGE`.
5. Mosaic of bushes and open grass: `TREE` only if crowns by test 1 cover more than half; otherwise `RANGE`.
6. Plants scattered on soil or sand: `RANGE` if plants, green or dry, cover more than half; otherwise `BARE`. Dark stones,
   soil stains and ground relief are not plants.
7. Lawn, verge, garden or clearing: `RANGE`, unless crowns cover more than half.
8. Cemetery: grave plots with grass between them `RANGE`; crowns `TREE`; paved paths `DEV`.
9. Sports pitch, marked or clearly laid out for play (goals, lines, court edges), grass or not: `DEV`. Plain mown grass
   without such signs: `RANGE`.

### F. Buildings: `BUILD` or `DEV`, `BARE`, `TREE`
1. A roof (straight edges, corners, ridge or sheet lines, or a shadow cast on the ground beside it) covers more than half:
   `BUILD`. This includes sheds, shacks, tarp-covered structures and round water tanks.
2. Flat grey or pale surface: if it casts a shadow outward or stands above its surroundings, `BUILD`; if it is level with
   the ground, or shadows of neighbours fall across it, it is ground: section B or C.
3. Dark strip along a wall, or a gap between two roofs: ground, so `DEV` by rule 0.3, not `BUILD`.
4. Patch that mixes roofs and yard: `BUILD` only if roofs fill more than half; otherwise the class of the ground.
5. Crown hanging over a roof: whichever covers more of the patch as seen from above.

### G. Water
1. Pool or basin with visible water: `WATER`. Its deck or paving: `DEV`.
2. Blue or teal alone is not water: with roof edges, sheet lines or a cast shadow it is `BUILD`; a tarp or loose object
   on the ground takes the class of that ground.
3. Dark smooth patch: `WATER` only if it is even in tone and has a shoreline; if leaf texture shows, or it is the shadow
   side of crowns, `TREE`.
