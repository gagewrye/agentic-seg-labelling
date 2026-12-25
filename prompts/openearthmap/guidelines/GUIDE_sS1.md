Version sS1
Revised from GUIDE_v0 using the 14 labeller note files s0a_B0 to s0a_B13 (set A). No agreement table was used.

# Labelling guideline, version sS1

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

# Rules that decide the hard cases

General: apply the rule for the case, take its tests in order, stop at the first that applies. Decide from the picture
inside the outline, not from what you think the place is used for.

## R1. Vehicle patches (cars, trucks, trailers; there is no vehicle class)
Ignore the vehicle and label the surface it stands on or beside, using R2 to R4.
1. Surface is a street, a lane open at both ends, or a track that continues out of the patch: `ROAD`.
2. Surface is a parking bay, parking lot, driveway, yard, forecourt or sidewalk: `DEV`.
3. Surface is loose soil or sand with no paving: `BARE`.
4. Only the vehicle is visible and the surface cannot be seen: `ROAD` if the patch touches a street, else `DEV`.
A vehicle is never `BUILD`, even a long trailer or container. A parked row of cars is `DEV`; the drive aisle beside it is `ROAD`.

## R2. Paved or packed ground: ROAD, DEV or BARE
1. Dark, smooth or regular surface (asphalt, concrete, slabs, bricks, paving, foundations, a building plot with
   foundations, a sports field of any surface, school playground with a marked or hard surface): `DEV`.
2. Long, narrow strip (length at least 4 times width) that continues beyond the patch or joins two other roads or open
   areas, paved or unpaved, clearly wider than a footpath: `ROAD`. This includes wide gravel or dirt tracks. Narrow
   footpaths and paths beside roads are `DEV` if paved and `BARE` if dirt, unless they are lost in vegetation (then label
   the vegetation).
3. Enclosed or fenced yard, courtyard, corral, compound or the open space between houses, with a uniform pale brown or red
   soil and tracks, trampling or a hard flat look: `DEV`.
4. Loose, pale or sandy ground, natural or abandoned soil, rubble, dune sand, a vacant lot with no sign of use, or a large
   open earth area with no fence or buildings around it: `BARE`.
5. Cannot tell which of 3 and 4: `BARE`.
Sand riding arenas, sand volleyball courts and sandy playgrounds follow step 4 (`BARE`) unless lines, hard surface or
fencing mark them as a built court (step 1).

## R3. Building, shadow and small gaps: BUILD, DEV, TREE
1. A roof is visible (flat or pitched, any colour, including dusty flat roofs, tin sheets, tents, shade-cloth shelters,
   yurts and unfinished buildings that already show walls and a floor or roof frame): `BUILD`. Judge flat roofs by edges
   straight on all sides and a shadow line on one side; a dirt courtyard has no roof edge.
2. The patch is a narrow sliver of dark shadow or wall beside or between buildings, and no roof, foliage or paving shows
   in it: `BUILD` if it touches a building on the side the shadow falls from, else `DEV`.
3. Foliage texture (rounded crowns, green or leafless branches) shows in the dark area: `TREE`.
4. Mixed patch of small roofs, yards and trees where roofs cover more than half: `BUILD`; otherwise `DEV` if hard ground
   covers more than half; otherwise follow R5.
5. Free-standing wall strip, fence line or ramp: `DEV`.
6. Small sheds and garden huts with a visible roof: `BUILD`.

## R4. Sports fields, cemeteries, gardens and other special surfaces
1. Cemetery with slabs or tombs filling most of the patch: `DEV`. Cemetery that is mostly grass or trees: follow R5.
2. Mown grass pitch, bowling green, golf green or lawn: `RANGE` unless it is plainly artificial turf (uniform
   unnaturally bright green, sharp painted lines): then `DEV`. Red clay or sand field: R2 step 1 or 4 (clay court with
   lines is `DEV`).
3. Construction site or muddy building strip: `DEV`.
4. Blue tarp or plastic sheet: `BUILD` if it covers a roof frame or sits on a structure, else `DEV`.

## R5. Vegetation: TREE, RANGE, AGRI
1. Rounded individual crowns, visible shadows cast by the canopy, or a dense canopy with a rough, bumpy texture: `TREE`.
   Palm crowns and bare-branched deciduous trees (grey-brown starred crowns with shadows) are `TREE`.
2. Hedges, shelter belts and rows of trees that are as wide as a crown and cast a shadow: `TREE`. Narrow weedy field
   edges with no shadow: `RANGE`.
3. Smooth, even green or tan texture with no individual crowns and no shadows, including reeds, tall dry grass,
   shrub-in-grass mixes, young regrowth, scrub and low thickets: `RANGE`.
4. Taller thicket where crowns are not separable but the surface is clearly lumpy and shaded: `TREE`; if it looks smooth
   from above: `RANGE`.
Do not use the label of the place (park, wasteland, hillside) to decide; use texture only.

## R6. Field or not: AGRI vs RANGE vs BARE
1. Visible regular rows, furrows, ridges, paddies with bunds, fence-and-grid plots, orchard tree rows or planted tree
   lines: `AGRI`. Bare soil between orchard rows or inside a paddy field with bunds, including post-harvest fields and pale
   or muddy patches inside them, stays `AGRI`.
2. Small fenced or walled garden plots with green growth among houses: `AGRI` if beds or rows can be seen, else `RANGE`.
3. Dry open ground with only faint marks, dead grass and no clear rows: `RANGE` if it has vegetation cover, `BARE` if it
   is mostly soil.
4. Open pale ground with sparse shrubs and wheel tracks: `BARE` if shrubs cover less than a quarter, else `RANGE`.

## R7. Water edge cases
1. Open water, including green or algae-covered ponds, garden ponds and swimming pools: `WATER`.
2. A stream or river strip whose water is visible, even if muddy: `WATER` when water covers more than half the patch,
   else `BARE` if bank mud or sand shows, else the vegetation class.
3. Water only suggested by the `sam3_water_pct` hint but not visible: ignore the hint.

## R8. UNSURE
`UNSURE` only for black or blank no-data areas, or when after R1 to R7 two codes are still equally likely and the patch is
smaller than about 15 px across. Never use it for ordinary shadow, vehicles or mixed ground; apply the rules.
