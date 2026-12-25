Version S1
Revised from GUIDE_v0 using one labeller's round-0 notes on set A (setA\notes\r0a_B0 to r0a_B13); no agreement table, no ground truth.

# Labelling guideline, version S1

You get one image tile at a time (512 x 512 px, shown enlarged 3x; 1 original pixel is 0.25 to 0.5 m on the ground, so a
tile is roughly 130 to 250 m across). Outlines of numbered patches are drawn on it. For every patch number give one code.
Label what the patch mostly is (more than half its area). If no class covers half, give the class with the largest share.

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

Take them in order, stop at the first that applies. Always judge the surface you see from above: whatever is on top
(canopy, roof, car) is what the patch "is", except for cars and shadows, which have their own rules (1 and 2).

## 1. Image gaps
- 1a. Black no-data area covers more than half the patch: `UNSURE`. Otherwise label the visible imagery only.

## 2. Vehicles and shadows (label the ground, not the object)
- 2a. A patch that is a car, truck or other vehicle (or `sam3` = "vehicle") takes the code of the ground under and around it:
  in a traffic lane or a parking lane along the kerb of a street: `ROAD`; in a parking lot, parking bay, driveway, yard or
  on a sidewalk: `DEV`; on dirt or rubble beside a road: apply rule 5 to that ground.
- 2b. Dark building or tree shadow: the shadow takes the code of the ground it falls on. Find that ground by following the
  visible surface that runs into the shadow on the side away from the object (lawn continuing into shadow: `RANGE`;
  pavement: `DEV`; street: `ROAD`). The building is only the roof outline; never extend `BUILD` over its cast shadow.
  If no surface can be traced into the shadow and the shadow covers more than half the patch: `UNSURE`.

## 3. Buildings and structures
- 3a. `BUILD` needs a roof: a solid top with straight edges that casts its own shadow on the ground. Small grey/white
  blobs count as `BUILD` only if they have straight edges and a shadow; flat slabs, rubble or tarps with no shadow are
  ground (go on to rule 5).
- 3b. Walls or foundations with no roof (under construction or ruined): `DEV` (construction site), unless green
  vegetation covers more than half the inside: then `RANGE`.
- 3c. A blue or coloured tarp lying on the ground is not a building, whatever `sam3` says.
- 3d. Dense settlements where a patch mixes roofs, yards and alleys: estimate shares; roofs majority (or largest share): `BUILD`.

## 4. Water
- 4a. Visible open water and pools: `WATER`.
- 4b. Smooth, textureless, flat patch (no plant clumps, no shadows, no furrows) with a sharp pond-like edge inside wet
  ground: `WATER`, even if coloured green (algae/duckweed) and even if `sam3_water_pct` is 0.

## 5. Unvegetated ground: BARE vs DEV (the commonest disagreement)
- 5a. Sports and activity grounds: line-marked pitch or court, clay pitch, dirt sports ground, running track, sand riding
  arena (fences, jumps): `DEV`, whatever the surface (natural or artificial grass, clay, sand, soil).
- 5b. Cemetery grave fields (rows of slabs or stones): `DEV`. Cemetery lawn without slabs: `RANGE`.
- 5c. Bare earth that is part of the built fabric: `DEV`. It is part of the built fabric if any of these holds:
  it is enclosed by buildings, walls, fences or streets on three or more sides; it is a yard, courtyard, compound,
  corral or farmyard attached to buildings; it shows tyre tracks, trampled paths, parked objects, heaps or stored
  material; it is a construction site (machinery, stockpiles, foundations); it is a flower bed or planter in a paved square.
- 5d. Otherwise unvegetated sand, rock, soil or gravel (open desert, dunes, beaches, riverbanks, quarry faces, large open
  plots at the edge of a settlement not enclosed as in 5c): `BARE`.

## 6. Roads, lanes, tracks and paths
- 6a. Footpaths, sidewalks and paths in parks too narrow for a car (under about 2.5 m, i.e. under 5 to 10 original px):
  `DEV`.
- 6b. A linear strip wide enough for a car that connects to other roads or runs through (streets, alleys between houses,
  service lanes between warehouses, dirt streets in settlements, farm and orchard tracks with wheel ruts): `ROAD`, paved or not.
  Concrete medians and kerb parking lanes inside the street edges: `ROAD`.
- 6c. A driveway serving one house, or an open yard or apron between buildings with no through-line: `DEV`.
- 6d. Where a street opens into a yard or square with no visible edge, extend the street's two straight edges across the
  opening; the part outside those lines is `DEV` (or by rule 5).
- 6e. Road verges outside the traffic surface: grass `RANGE`, trees `TREE` (rule 7), dirt or gravel by rule 5.
  A road strip being built (machinery, graded earth, no finished surface): `DEV` (construction site).

## 7. Trees vs bushes vs grass (TREE vs RANGE)
- 7a. `TREE` if you can see individual rounded crowns (lumpy texture with each crown roughly 3 m or more across) or the
  vegetation casts a distinct shadow on the ground beside it. This includes leaf-off winter trees: a branching grey/brown
  crown pattern with a cast shadow is `TREE`, even over dirt yards or sidewalks.
- 7b. `RANGE` if the vegetation is low and even: no separate crowns and no cast shadow (grass, low scrub, shrub beds,
  thickets that look like a flat textured carpet), including garden lawns and shrub beds.
- 7c. Hedgerows and tree-lined verges: apply 7a/7b to the canopy that covers more than half the patch.
- 7d. Canopy covering more than half of a roof, sidewalk or road patch: `TREE`. Less than half: label what is under it.

## 8. Cultivated vs wild vegetation (AGRI vs RANGE vs BARE)
- 8a. `AGRI` if the patch shows visible signs of cultivation: parallel planting rows or furrows, tilled soil, regular
  grid of crowns (orchard, banana or plantation grove, vineyard), or lies inside a field grid with straight bunds or field
  boundaries (paddies, including fallow or weedy paddies and dry cracked soil inside the bunded grid).
  Row-planted seedlings on tilled ground: `AGRI`.
- 8b. Allotments and vegetable gardens: rows of small tilled or crop beds cover more than half: `AGRI`; otherwise
  (lawn, shrubs, sheds, paths dominate) take the largest share, with garden grass and shrubs `RANGE`.
- 8c. Uniform green or dry cover with no rows, furrows, field edges or grid: `RANGE` (private gardens, verges, wet
  grassland, scrub, dry unfurrowed fenced plots).
- 8d. Dry cracked or bare soil outside any field grid and with no furrows: rule 5.

## 9. Still undecided
- 9a. Two or more classes each look close to half and none of rules 1 to 8 settles it: take the larger share; if you
  truly cannot judge the shares, `UNSURE`.
