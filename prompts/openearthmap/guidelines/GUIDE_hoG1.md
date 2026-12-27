Version hoG1
Revised from version 0 using the round-0 notes of labellers h0a and h0b, their agreement table, and a gold set of 8 tiles with true labels.

# Labelling guideline, version hoG1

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

Go through the sections in order. Inside a section take the tests in order and stop at the first that applies.
Where a rule and your first impression differ, follow the rule: most of them correct mistakes that both labellers made.

### 0. How to read any patch
1. Judge the whole area inside the outline, not the spot where the number is printed.
2. If no class fills half the patch, give the single class with the largest area. Count roofs, tree crowns, grass and
   hard or earth ground separately. Do not choose the class of the most eye-catching object.
3. **Shadow is not a class.** A dark patch takes the code of the ground the shadow falls on:
   a. shadow beside a house or a lone tree, with lawn or garden around it: `RANGE`;
   b. shadow on a yard, pavement or paved gap between buildings: `DEV`; on a carriageway: `ROAD`;
   c. dark gaps between crowns inside closed forest: `TREE`;
   d. the shaded slope of a roof is still `BUILD`.
4. `UNSURE` is a last resort. If you can narrow it to two codes, choose the likelier one.

### 1. Building or ground (BUILD / DEV / RANGE)
1. A roof is visible (even tone or sheet or tile pattern, straight edges, and a ridge, an eave or a shadow cast on one
   side): `BUILD`. This includes sheds, patched metal roofs, dark or weathered grey roofs, and round tents or tanks
   that stand in yards.
2. Walls without a roof (a grid of low walls, a foundation, a shell or ruin with its floor visible): not `BUILD`, even
   if the hint says "building". Grass or weeds inside: `RANGE`. Earth, concrete or rubble inside: `DEV`.
3. A pale or grey rectangle that is stained, uneven or littered, is bounded by a thin wall line, and casts no shadow
   outward is a walled yard or slab: `DEV`, even if the hint says "building".
4. A large patch that wraps around several houses and takes in the gaps between them: `BUILD` only if roofs cover more
   of it than anything else does. Otherwise use the ground: `DEV` where the ground is earth or paving, `RANGE` where it
   is grass or garden.
5. A thin sliver along a wall: the ground code beside it, unless it clearly lies on the roof.

### 2. Road or other hard ground (ROAD / DEV)
1. The road is only the running lane: a band of constant width that continues across the picture or joins another road.
   Patch mostly inside that band: `ROAD`, paved or unpaved.
2. Sidewalks, kerbs, medians, paved or earthen shoulders, driveway crossings, parking bays, and the prepared
   bare or thinly grassed beds between sidewalk and carriageway: `DEV`. A verge clearly covered in grass is `RANGE`.
3. A patch that contains a dirt street plus the earth margins, forecourts or yards beside it: compare widths. `ROAD` only
   if the running lane itself fills more than half the patch, otherwise `DEV`. Along wide unpaved village streets the
   margins often cover more than the lane.
4. An unpaved street or lane with rows of houses or plots along it: `ROAD`.
5. An unpaved track through woodland or open country, with no houses along it: `DEV`. If it is only a faint footpath
   or animal trail, use the code of the land around it.
6. A paved residential side street or cul-de-sac is `ROAD`, even if it is short, wide, tree-shaded or lined with parked
   cars. A drive serving one house, a courtyard, or a dead-end alley too narrow for a car is `DEV`.
7. Car parks: the parking bays and the open surface are `DEV`; a distinct lane between parking lots is `ROAD`.

### 3. Vehicles
There is no vehicle class. Give the code of the surface the vehicle stands on, using section 2:
1. on a street, side street or cul-de-sac, moving or parked along its edge: `ROAD`;
2. in a car park, marked bay, driveway, yard or depot: `DEV`.
The hint "vehicle" does not mean `ROAD`.

### 4. Bare earth (BARE / DEV / RANGE / AGRI / ROAD)
1. The running lane of a street: `ROAD` (section 2).
2. A plot with field shape: straight or bunded edges, plough lines, furrows, stubble, or neighbours that are fields:
   `AGRI`, even with no crop and even if very pale.
3. Earth inside a settlement or work site, that is, between, beside or enclosed by houses, walls or streets (yards,
   courtyards, vacant lots, forecourts, trodden squares, cleared building plots): `DEV`, whatever its colour (brown, red
   or pale). It counts as compacted soil. Riding arenas and clay or sand sports pitches are also `DEV`.
4. Exception to 3: a small worn or muddy patch that fades without an edge into the lawn or grass around it, in a
   settlement whose open ground is mostly green: `RANGE`.
5. Small earth scars inside continuous shrub or forest cover: the code of that cover.
6. Natural or undeveloped ground of sand, rock, gravel, dry slope, dune, salt crust or heaped earth, not enclosed by
   buildings: `BARE`. Dark mottling, gullies and faint trails do not change this.
7. Natural ground with plants: `RANGE` if grass, dry grass or shrubs cover more than half, otherwise `BARE`.
   Dry yellow or brown grass is vegetation, not bare soil.

### 5. Tree or low vegetation (TREE / RANGE)
1. Single crown with a rounded or star-shaped (palm) outline and its own shadow, filling most of the patch: `TREE`.
2. Continuous woody cover over a large area: a lumpy, leafy surface of many small tufts with dark specks between them,
   and no smooth grass visible: `TREE`. This holds **even if it is bright or yellowish green, bushy, and shows no separate
   crowns**. Dense thicket on hillsides belongs here. Do not call it `RANGE` for being light in colour.
3. A lighter or smoother green area inside closed forest, blending into the crowns without a sharp edge: `TREE`.
4. A clearing where the ground shows, or a young plantation (stripes of pale soil or grass with small dots of saplings):
   `RANGE`. Only a patch drawn around one larger tree in it is `TREE`.
5. Smooth or finely textured green with no lumps, such as lawn, meadow, pitch edge, or a low mat of creepers or weeds
   next to taller trees: `RANGE`.
6. Gardens and yards with a mix of trees, shrubs, grass and shadow: `TREE` only if the crowns themselves, without their
   shadows, cover more than half. Otherwise `RANGE`. In dark suburban pictures the murky areas between houses
   are mostly garden ground, not canopy.
7. Lawn or grass with scattered trees, including cemeteries and orchard-like gardens with wide gaps: `RANGE`.
8. Open scrub: `TREE` if touching crowns cover more than half, otherwise `RANGE`. Low dry or leafless scrub without
   crown shadows: `RANGE`. Leafless forest: `TREE` where branch patterns cover the patch, `RANGE` where the brown floor does.

### 6. Agriculture (AGRI / RANGE / TREE)
1. `AGRI` needs a field shape or crop rows (see 4.2). Regular orchard or vineyard rows, with the ground between them,
   are also `AGRI`.
2. Bushy or wooded land that only borders a field is not part of it: use section 5.
3. Rough, weedy or littered plots between houses are not `AGRI`: use `RANGE` if plants cover them, `DEV` if earth or
   rubble does. Wall grids with green inside are ruins, not vegetable beds (see 1.2).
4. Strips between fields: grass `RANGE`, clear line of crowns `TREE`; a thin bund inside one field `AGRI`.

### 7. Water
1. Swimming pools and pond basins, including above-ground pools and pools with a blue cover: `WATER`. A blue surface with
   a ridge, ribs or eaves is a roof: `BUILD`. The paving around a pool is `DEV`.
2. **Flat, uniform yellow-green or lime patches with no texture and a crisp edge, lying against walls or in low spots of a
   waterlogged settlement, are standing water covered with algae or floating weed: `WATER`.** The grass next to them is
   darker and has texture (`RANGE`).
3. A dark patch is `WATER` only if it is smooth and has a bank or shoreline; otherwise treat it as shadow (0.3).
