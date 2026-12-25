Version sT1
Revised from GUIDE_v0 using only the two-labeller agreement table for set A (s0a vs s0b); no labeller notes were available.

# Labelling guideline, version sT1

You get one image tile at a time (512 x 512 px, shown enlarged 3x; 1 original pixel is 0.25 to 0.5 m on the ground, so a
tile is roughly 130 to 250 m across). Outlines of numbered patches are drawn on it. For every patch number give one code.
Label what the patch mostly is (more than half its area). Judge the ground inside the outline, not what is next to it.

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

# Rules that decide the hard cases

Use UNSURE only when you cannot see the ground at all (heavy shadow, blur, cloud). Every rule below ends in a code, so
if a rule applies you do not use UNSURE.

## Rule 1. Bare ground against developed space (BARE or DEV)
The most common disagreement. Take the tests in order, stop at the first that applies.
1. Is there any sign of people at work on it: straight or rectangular edges, a fence or wall line, a regular grid of
   markings, vehicle tracks laid out in a pattern, stacked materials, a building pad or foundation, or a clear
   edge against a road or building? Then `DEV`.
2. Is it smooth, flat, uniformly grey, white or pale, like paving, a courtyard, a yard in front of a building or a
   parking area (even if dusty)? Then `DEV`.
3. Is it a paved or beaten surface next to buildings, inside a compound, or at the end of a road as a parking or
   turning space? Then `DEV`.
4. Is it uneven, with irregular patchy edges, mottled brown, tan, sand or rock colour, no straight borders, and not
   enclosed by anything built? Then `BARE`.
5. Still undecided (for example flat brown soil with one straight edge only)? Look at the surroundings. Surrounded by
   buildings, roads or fences on two or more sides: `DEV`. Surrounded by vegetation, slope or open land: `BARE`.

## Rule 2. Building against developed space or road (BUILD, DEV, ROAD)
Take in order.
1. Does the patch show a roof: a visible ridge line, roof panels, a flat roof with a parapet edge, solar panels, or
   a shadow cast on the ground along one side showing height? Then `BUILD`. Roof colour does not matter; grey and
   brown roofs are still roofs.
2. Is the `sam3` hint "building" and the picture shows a compact rectangular object with sharp corners? `BUILD`.
3. A flat grey rectangle with no ridge, no parapet and no cast shadow (a slab, terrace, car park, tennis court base,
   open yard)? `DEV`.
4. A long, narrow surface (length more than about 4 times width) carrying or leading to traffic? Go to Rule 3.
5. A building that is mostly hidden by a tree crown: label what covers more than half the patch (see Rule 4 for the
   tree test).

## Rule 3. Developed space against road (DEV, ROAD)
Take in order.
1. Is the surface a continuous strip or network that connects to other roads, with lane markings, kerbs, or a
   consistent width along its length? Then `ROAD`.
2. Is it a short spur, driveway, or aisle inside a parking area that only serves the lot? The published rule applies:
   a lane between parking lots is a `ROAD`. A driveway to a single house or the open bays where cars park are `DEV`.
3. Is it a wide paved area (wider than about 3 times a normal lane) with parked vehicles, a plaza, a forecourt or a
   junction apron? `DEV`.
4. Is it a path, pavement or sidewalk (narrow, beside a road or between lawns, a person-width rather than a car-width)?
   `DEV`.
5. A dirt track used by vehicles that links to roads and runs more than a patch-length? `ROAD`. A dirt area with no
   through line? Apply Rule 1.

## Rule 4. Tree against rangeland (TREE, RANGE)
Take in order.
1. Do you see individual rounded crowns with bumpy texture and a dark shadow edge on one side? Then `TREE`.
2. Is the surface smooth and even, light to mid green or straw coloured, with no crown outlines and no shadows? Then
   `RANGE`.
3. Is it dense dark green with fine grainy texture but no separate crowns (a thicket)? If it casts a shadow at the edge
   it is `TREE`; if the edge is flat with no shadow it is `RANGE`.
4. Mixed trees and grass: count the area of crowns (including their shadow) against the grass between them. More than
   half crown: `TREE`; otherwise `RANGE`.
5. Low shrubs, bushes and hedges less than roughly one car-width across with no clear shadow: `RANGE`. Taller or
   wider bushes casting a clear shadow: `TREE`.

## Rule 5. Vegetation against paving (RANGE or TREE against DEV)
Take in order.
1. Count visible green or vegetated area inside the outline. More than half: label it `RANGE` or `TREE` by Rule 4.
2. Less than half green, rest paved or built: label the surface under it (`DEV`, `ROAD` or `BUILD` by Rules 1 to 3).
3. A tree crown overhanging a road or yard: look at what you can see most of in the outline, not at what you guess is
   below. If the crown fills more than half, `TREE`; if not, the surface.
4. Mown lawn in a garden, park, school ground or roadside verge: `RANGE`. Artificial grass (a uniformly bright, flat
   green with markings, an enclosed pitch or court): `DEV`.

## Rule 6. Bare ground against rangeland, road or trees (BARE with RANGE, ROAD, TREE)
1. More than half of the patch is vegetated (green or straw grass, even if thin)? `RANGE` or `TREE` by Rule 4.
2. More than half is soil, sand or rock with only scattered plants? Apply Rule 1 to choose `BARE` or `DEV`.
3. A pale straight strip across soil that links to roads: `ROAD` (Rule 3 test 5).

## Reminders
- Decide by the first rule that matches; do not average two rules.
- Never choose a class because the neighbouring patches have it.
- If two classes are both plausible after the rules, pick the one the rule order puts first.
