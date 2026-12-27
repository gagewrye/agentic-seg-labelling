Version soD1
Revised from version 0 using the notes of two labellers who worked blind to each other on the same tiles, and the table of codes on which they disagreed.

# Labelling guideline

You get one image tile at a time (512 x 512 px, shown enlarged 3x; 1 original pixel is 0.25 to 0.5 m on the ground, so a
tile is roughly 130 to 250 m across). Outlines of numbered patches are drawn on it. For every patch number give one code.
Label what the patch mostly is (more than half its area).

## Published definitions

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

Start with section A, then go to the section for the codes you are torn between. In each section take the tests in order
and stop at the first that applies. Sizes are in metres; 3 m is about 18 to 36 px on the enlarged picture.

### A. Every patch first

1. Black area with no image data: `UNSURE`. Use `UNSURE` for nothing else unless no surface can be made out at all.
2. Patch is only a vehicle (or a vehicle and its shadow): there is no vehicle code. Give the code of the surface it stands
   on, by sections B and C: street or lane, also when parked along the kerb = `ROAD`; parking bay, driveway, yard or
   pavement = `DEV`. Do not give `ROAD` just because it is a vehicle. Trailers and shipping containers count as vehicles.
3. Patch is mostly shadow: give the code of the surface the shadow falls on, read from its visible continuation just
   outside the shadow (street, yard, grass). A shadow is not `BUILD` because it touches a building, and not `TREE`
   because it is dark. If the surface cannot be read: `DEV` between or beside buildings, `TREE` inside a tree group.
4. Thin sliver along an edge (under about 1 m wide): give the code of the thing it lies on. If it straddles two things,
   give the one covering more of it; if still equal, the ground code and not the roof.
5. Mixed patch (roofs, yard, plants together): compare the single codes and take the one with the largest share, even
   if it is under half. Add up all roofs as `BUILD`, all crowns as `TREE`, all grass and low plants as `RANGE`, all yard
   ground as one code by section B.

### B. Bare ground without plants: `ROAD`, `DEV` or `BARE`

This is the most frequent disagreement. Colour does not decide it (brown, red, grey and sand-coloured ground can be
either); what decides is whether people have enclosed, built on or use the ground.

1. A strip that vehicles travel along, longer than wide, that leads on to another road or runs between plots: `ROAD`, also when it is
   soil, sand or gravel. See section C.
2. Visible furrows, crop rows or field banks: `AGRI`. See section F.
3. Plants cover more than half: `RANGE` or `TREE`, by section E.
4. Heaps, mounds or spoil of loose earth, sand, gravel or rock; eroded slopes, gullies, stream banks, rock
   outcrops: `BARE`, also inside a settlement or a building site.
5. Laid-out ground: sports pitch or court of clay or sand, riding arena, playground, building site being
   worked (foundations, machines, graded strip): `DEV`.
6. Ground enclosed by walls, fences or buildings on at least three sides: courtyards, compound yards, animal corrals,
   walled plots, work yards, gaps between houses: `DEV`, whatever the size, and also when the plot is empty.
7. Open ground inside a settlement that is smooth and trodden or driven on (plaza, forecourt, verge or shoulder along
   a street, parking on dirt), with buildings or streets along at least two sides: `DEV`.
8. Everything else, typically open ground running out into land with no buildings, with natural relief, stones or
   scattered weeds: `BARE`. A footpath or a few wheel tracks across it do not change that.

### C. `ROAD` or `DEV` (paved or not)

1. Street, lane, alley or track wide enough for a car (about 2.5 m or more) that continues past the plots beside it or joins two
   roads: `ROAD`. This includes soil lanes between houses or fenced plots, and the main track through scrub or fields.
2. Driving lane between rows of parking bays, when the patch is mostly the lane: `ROAD`. When the patch is mostly bays
   or takes in bays and lane together: `DEV`.
3. Driveway or track that ends inside one plot, yard or factory site; paved ground around sheds: `DEV`.
4. Sidewalk, footpath, park path, stairs, ramp, paved or gravel median, paths on field banks: `DEV`. A path too narrow
   for a car is never `ROAD`.
5. A wide dirt street that merges into open ground: the part in line with the street, between its edges, is `ROAD`; the
   part that widens out is judged by section B from test 4 on.

### D. `BUILD` or something else

1. Any roof: `BUILD`. This includes sheds, garden huts, tents, yurts (white circles), shade-cloth and
   tarpaulin roofs on supports, and flat roofs of the same colour as the ground.
2. Flat roof or dirt yard of the same colour? Roof if it has a straight edge that casts a shadow outward onto lower ground,
   or roof objects, sheet lines or drain spouts. Yard if the surrounding walls cast their shadow onto it, or if it holds
   plants, vehicles or rubbish. With neither sign, follow the `sam3` hint: "building" = `BUILD`, "none" = `DEV`.
3. Roofless walls standing in the shape of rooms (unfinished or ruined house): `BUILD`. Foundations or slabs at ground
   level without standing walls: `DEV`.
4. Free-standing wall or fence, tarpaulin lying on the ground, stacked material, junk, grave plots, open
   tank or concrete platform: `DEV`.
5. The patch is a yard with some small roofs in it: count shares by A5.

### E. `TREE` or `RANGE` (or `DEV`)

1. Crown you can pick out: rounded or star-shaped (palm), about 3 m or more across, or casting its own shadow on the ground
   beside it: `TREE`. Leafless trees count when branches or a branching shadow show.
2. Closed cover with a lumpy surface, light and dark sides and dark gaps between crowns, no ground visible: `TREE`, also
   when bright green, and also on hillsides and in gardens.
3. Closed cover with an even, fine texture and no separate crowns or dark gaps (reeds, tall grass, low
   thicket): `RANGE`.
4. Bushes scattered in grass: `TREE` only if crowns by tests 1 and 2 cover more than half of the patch; otherwise
   `RANGE`. Brown leafless brush without visible branches or shadow is `RANGE`.
5. Hedges: clipped, narrow (under about 3 m) and low: `RANGE`. A row of separate crowns or a tall belt with a clear
   shadow: `TREE`.
6. Private gardens, courtyards and embankments: no automatic code. Crowns over half = `TREE`; lawn, beds and
   shrubs over half = `RANGE`; paving or trodden soil over half = `DEV`.
7. Tree crowns hanging over a road or yard: `TREE` when the crowns cover more than half of the patch.
8. Sports grass: natural turf (mowing stripes, worn or uneven colour), also with pitch lines, and bowling greens: `RANGE`.
   Artificial or hard surface (perfectly even colour, crisp painted lines, red, blue or flat green): `DEV`.
9. Thin dry grass or weeds on soil: `RANGE` when plants cover more than half; otherwise section B.

### F. `AGRI` and `WATER`

1. Parallel rows or furrows, planted beds, or plots divided by low banks: `AGRI`. This includes harvested or fallow
   paddies, pale or muddy spots inside such a field, soil between orchard rows, young planted rows in a forest clearing,
   and framed or fenced vegetable plots among houses.
2. Dry or grassy plot, walled or not, with no rows, furrows or beds visible: `RANGE` if plants cover more than half,
   otherwise section B. Allotments that are mostly lawn, shrubs and huts are not `AGRI`.
3. Weedy banks and strips at the field edge that form their own patch: section E.
4. Ponds stay `WATER` when covered with algae or duckweed (flat, even green with a sharp shoreline). Muddy stream bed with
   no water showing: `BARE`, or `RANGE` if overgrown. A blue tarpaulin is not water: see section D.
