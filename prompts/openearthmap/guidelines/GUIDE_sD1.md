Version sD1
Revised from guideline v0, using the two labellers' unclear-case notes and the agreement table of their first round (set A, 14 batches each).

# Labelling guideline, version sD1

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

Work out what covers more than half the patch first. Then, for each case below, take the tests in order and stop at the
first that applies. There is no vehicle class: a car, truck or bus is never a reason for a code.

## 1. Bare ground: BARE or DEV (and ROAD)
Applies to any patch of brown, tan, red or grey earth, sand, gravel or rubble with no vegetation and no roof.
1. A strip that is long and narrow (clearly longer than wide, about 3 or more times) and runs through or between plots,
   buildings or fields, with wheel ruts or a worn edge: ROAD (see rule 3).
2. A marked or fenced sports surface (pitch, court, riding arena, playground, running track), whatever it is made of
   (sand, clay, rubber, turf): DEV.
3. Ground inside or touching a built-up area and bounded by walls, fences, house fronts or roads: courtyards, yards,
   plazas, corrals, farmyards, school grounds, parking or storage areas, building plots with foundations, rubble, road
   shoulders and verges, earthworks beside a highway: DEV.
4. Pale, loose, uneven or unbounded ground that runs on outside the settlement (desert, dunes, hillside, riverbank,
   quarry, burnt or cleared land, sand without edges): BARE.
5. Still unclear: BARE if the ground has no wall, fence or kerb on any side, otherwise DEV.

## 2. Roads, lanes and tracks: ROAD or DEV
1. Paved surface with parked vehicles in rows or bays, or with painted bays: the whole lot is DEV, including the aisle
   between bays that sits inside the lot.
2. Paved surface that connects to the street network and is open at both ends (street, avenue, driveway longer than the
   patch is wide, service lane between buildings that cars can drive through): ROAD.
3. Unpaved track: ROAD if it is a continuous line that enters and leaves the patch and is wider than a footpath
   (about 2 m); narrower worn paths and footpaths, paved or not: DEV.
4. A patch that is only a small vehicle (or a vehicle outline from the detector): label the surface it stands on,
   using tests 1 to 3. On a street or carriageway: ROAD. In a bay, yard, driveway or beside a building: DEV.
5. Rails and runways: ROAD.

## 3. Buildings and what sits next to them: BUILD or DEV
1. A patch showing a roof with a visible edge or ridge (flat roofs count: look for the parapet, a straight edge or a
   shadow line on one side): BUILD. This includes sheds, huts, tents, yurts, greenhouses and shelters with a cover.
2. A thin dark strip (shadow or wall) lying along a building: BUILD if it touches a roof edge and is narrower than
   the roof beside it; if it lies along a street, alley or yard edge with no roof in the patch, give it the code of the
   surface it falls on (ROAD, DEV or TREE).
3. Walls with no roof (unfinished shells, ruins, foundations, walled plots): DEV.
4. A dense cluster of small roofs where roof is more than half of the patch: BUILD. Where yards, lanes and gaps are more
   than half: DEV.
5. Containers, trailers, stacked sheets and other loose things standing on the ground: DEV. A tarp lying flat: DEV.
6. Flat brown surface with no edge, shadow or texture change that separates it from the neighbouring ground: DEV.

## 4. Trees or Rangeland
1. Round or irregular crowns with their own cast shadow, a rough lumpy texture, or a patch inside a forest or along a
   tree row, hedge or street: TREE. Palms and leafless trees with visible crowns and shadows are TREE.
2. Smooth, even texture with no individual crowns and no shadows of their own (lawn, meadow, reeds, crop-like green):
   RANGE.
3. Low shrubs, bushes, thickets and scrub: if the patch shows crowns that overlap into a closed canopy (no ground
   or grass visible between them), TREE; if grass or ground shows between clumps, RANGE.
4. Clipped hedges narrower than about 3 m: take the code of the larger neighbour (garden: RANGE; tree row or field
   edge with trees: TREE).
5. Garden mixes of grass, shrubs and a few trees: TREE if tree crowns cover more than half the patch, else RANGE.

## 5. Grass surfaces: RANGE or DEV
1. Mown natural grass, with or without markings (football pitch, bowling green, golf green, lawn): RANGE.
   Only artificial or plastic surfaces (bright, flat green with no blade texture) are DEV.
2. Grass or weeds growing through a paved or slab surface (cemetery plots, ruins): DEV if slab, stone or paving covers
   more than half; otherwise RANGE.

## 6. Cropland: AGRI or other
1. Visible rows, furrows, bunds, raised beds, plastic mulch or regular plots with a field shape: AGRI, including
   fallow, dry or harvested plots. Bare soil between orchard or crop rows stays AGRI.
2. Planted rows of young trees in a clearing: AGRI. Natural regrowth with no rows: RANGE.
3. Dry fields with no visible rows, furrows or bunds, or weedy bund strips: RANGE, or BARE if bare earth.

## 7. Water
1. Open water, including green or algae-covered ponds, with a smooth surface and no stems or soil showing: WATER.
2. Muddy strips, wet ground with plants or stream margins where soil or plants show over half: BARE or RANGE by what shows.

## 8. UNSURE
Use UNSURE only for black or blank no-data patches, or a patch where nothing beyond tile-edge slivers is visible.
Dark shadow between buildings is not UNSURE: apply rule 3, test 2.
