Version hoD1e
Revised from version 0 using the round's labeller notes (two labellers, h0a and h0b, 14 batches each) and their agreement table.

# Labelling guideline, version hoD1e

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

Sizes below are in enlarged pixels (the 3x picture you see). A parked car is about 10 to 22 px wide and 25 to 55 px long;
"car width" means the width of a car in, or typical of, that tile.

## Rules that decide the hard cases

Within each section take the tests in order and stop at the first that applies.

### 0. For every patch, first
1. Label the material or object that covers more than half of the patch, not the thing the outline seems to aim at.
   If no class reaches half, take the class with the largest share.
2. Shadow is not a class. Label the surface the shadow falls on, read from the lit surface it continues into:
   a dark strip along a wall is the pavement, lane or earth there, not `BUILD`; a crown's shadow on dirt or grass is the
   ground class, not `TREE`. A dark gap inside a closed canopy is `TREE`. Dark ground is not `WATER` (section 8).
3. Use the whole tile for context: follow a lane, field or roof beyond the patch before deciding.
4. Use `UNSURE` only if two sections below still leave you with no better candidate. Small size or shadow alone is no reason.

### 1. Vehicles (no class of their own; a `sam3` "vehicle" hint does not mean `ROAD`)
1. On a carriageway or lane, moving or parked along its kerb: `ROAD`.
2. In a parking lot, in marked bays off the carriageway, or on a paved driveway, courtyard or forecourt: `DEV`.
3. On unpaved ground: the code that the ground around it gets from sections 2 and 3.

### 2. `ROAD` or not: lanes, tracks, lots, edges
1. Kerb strip, sidewalk, paved or bare median island, or paved shoulder outside the kerb or edge line: `DEV`.
   Crossings, painted markings and turning lanes on the carriageway: `ROAD`. A grassed verge or median: `RANGE`; with crowns: `TREE`.
2. Parking lot: rows of bays, and the short aisles that only serve those bays: `DEV`. A lane that runs past or between
   lots and connects to a street at both ends: `ROAD`.
3. Paved or unpaved strip that is (a) long and narrow with roughly parallel edges, (b) at least one car width wide, and
   (c) continues past the patch as a through-route or joins another road: `ROAD`. This includes dirt lanes between houses
   and compounds, also when a lane is cut into several patches: give all of them `ROAD`.
4. Private driveway, dead-end passage, or gap between buildings narrower than a car: `DEV`.
5. Unpaved ground that fails test 3 (it widens into an open area, or is only a faint footpath): go to section 3.
   Tyre marks crossing an open lot do not make the lot `ROAD`.

### 3. Unvegetated ground: `DEV`, `BARE` or `AGRI`
1. Asphalt, concrete, paving, tiles, or a building's exposed floor slab (even grey or pale tone, straight edges, joints): `DEV`.
2. Laid out for a use: clay or sand sports pitch, riding arena, playground pitch with markings or a regular outline,
   levelled gravel lot used for parking or storage, active construction site: `DEV`.
3. Plot in a field pattern (straight or bunded edges, neighbours that are fields, plough lines or crop rows), also when
   ploughed, fallow or pale with no crop visible: `AGRI`. Bare alleys between orchard rows: `AGRI`.
4. Small leftover earth between buildings or walls, narrower than the neighbouring building: `DEV` (compacted soil).
5. All other earth, sand, gravel or rock: `BARE`. This includes open dirt yards, walled empty plots, cleared lots,
   rubble-strewn earth, open ground in informal settlements, desert and salt crust. Ground that merely looks trodden or
   hard stays `BARE`; colour (red, brown, beige) does not decide.

### 4. `BARE` or `RANGE`: sparse vegetation
1. Judge cover over the whole patch. Grass (green or dry straw-coloured), shrubs and scrub together cover more than half: `RANGE`.
2. Soil, sand or rock shows over more than half, with separate tufts or shrubs: `BARE`.
3. Too close to call: a fibrous or mottled texture is `RANGE`; a smooth, even soil surface is `BARE`.

### 5. `TREE` or `RANGE`
1. Crowns: rounded or clumped shapes with a lit side and a dark side, or casting a shadow on the ground beside them,
   covering more than half: `TREE`. A closed, lumpy canopy counts even where single crowns cannot be separated.
2. Leafless trees: grey or brown fuzzy crowns, radiating branches or long branch shadows, covering more than half: `TREE`,
   although ground shows through the twigs. Brown ground or leaf litter in an opening between crowns: `RANGE`.
3. Rows of young planted trees where separate plants are visible, not an orchard: `TREE`. Orchard, vineyard: `AGRI`.
4. Hedgerows and tree lines with a bumpy top and a shadow: `TREE`.
5. Low growth with little or no shadow (lawn, tall grass, heath, scrub, low shrubs), or grass with scattered trees where
   the grass covers more: `RANGE`.
6. Dark green alone does not make `TREE`. With no crown shape and no shadow: `RANGE`.

### 6. `AGRI` or `RANGE`
1. Even crop texture, rows, beds or a bounded field plot: `AGRI`. Vegetable plots with visible beds or rows count, however small.
2. Narrow grassy bund or margin between two crop fields, no crowns: `AGRI`. With crowns: `TREE`.
3. Lawns, parks, garden and allotment grass without beds, vacant grassy lots, clearings, road verges: `RANGE`.
4. Green sports field with a pitch outline, markings, goals or a fence around the playing area: `DEV`. The grass outside it: `RANGE`.
5. Cemetery plots (rows of graves with grass or plants between): `RANGE`; where crowns cover more than half, `TREE`;
   its paved paths, `DEV`.

### 7. `BUILD` or not
1. A roof covers more than half (closed outline with straight edges, and a wall shadow, ridge, corrugation or roof
   fittings): `BUILD`. Patchwork metal roofs, sheds and shacks count; so does a roof partly under a tree.
2. Tarp or shade-net cover stretched over a structure or plot, and round storage tanks: `BUILD`.
3. Flat pale or grey surface with no edge shadow and no height, level with or running into the street or yard: not `BUILD`;
   use section 3.
4. Walled yard or courtyard open to the sky: the code of its ground, also when walls surround it.
5. Sliver between a roof and the street: `BUILD` only if more than half of it is roof; otherwise the ground beside it.
6. The `sam3` "building" hint settles a case only when tests 1 to 5 do not. "none" is no evidence against a building.

### 8. `WATER`
1. Smooth pool, pond, basin or channel surface, lying below its rim or bank: `WATER`. The pool deck: `DEV`.
2. Blue or teal object with straight edges, folds, ribs or a cast shadow is a roof or tarp: `BUILD`.
3. Dark patch beside trees or walls: `WATER` only with a visible bank and a uniform surface; otherwise treat it as shadow (section 0).
