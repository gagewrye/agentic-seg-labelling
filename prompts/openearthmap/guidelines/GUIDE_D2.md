Version D2
Revised from GUIDE_D1 using the setA round-1 notes of two blind labellers (r1Da_B0-B13, r1Db_B0-B13) and their agreement table (agree_r1Da_r1Db.csv).

# Labelling guideline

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

Take them in order and stop at the first that applies. "Share" means share of the patch's area seen from above.

## 1. No data and slivers
1.1 Black no-data area covers more than half the patch: `UNSURE`. Otherwise label the imaged part.
1.2 A sliver at most about 2 m wide (4 original px, 12 px enlarged) between two larger patches (gap between roofs, wall
    top, boundary strip between roof and yard, edge strip of a sidewalk): give the code of the neighbour that shares the
    longest border with it. Do not try to read what the sliver itself shows.

## 2. Estimating shares when it is close
2.1 When a patch mixes classes and none is clearly over half, split the patch in your mind into four quarters, give each
    quarter its own majority class, and take the class that wins most quarters. Count tree canopy as `TREE`, lawn and
    shrubs as `RANGE`, paving and bare yard as `DEV`, roofs as `BUILD`, shadow as the surface it falls on (rule 4).
2.2 Two classes still tied: take the one listed first: `BUILD`, `ROAD`, `TREE`, `WATER`, `AGRI`, `RANGE`, `DEV`, `BARE`.

## 3. Vehicles (no vehicle class)
3.1 A vehicle takes the code of the ground around it. On a street's carriageway or kerbside parking lane: `ROAD`.
3.2 In marked parking bays, wherever they are (including bays on a central island between two carriageways), in a parking
    lot, driveway, yard, forecourt or construction site: `DEV`. The driving aisle between two rows of bays is `ROAD`.
3.3 Containers and trailers (uniform boxes about 2.5 m wide, 6 to 12 m long, often in rows, or `sam3` "vehicle") standing
    in a yard: `DEV`. A long low white row with a ridge or roof seams and its own shadow, fixed to the ground: `BUILD`.

## 4. Shadows
4.1 A shadow is never its own class. Label the surface that continues out of the shadow. A tree shadow on a street is
    `ROAD`, on a field `AGRI`, on a lawn `RANGE`; only the crown outline is `TREE`. A building's shadow is not `BUILD`.
4.2 If nothing visibly continues out of the shadow, use rule 1.2's longest-border neighbour.

## 5. Roofs, roofless walls and yards
5.1 Anything roofed is `BUILD` (houses, shacks, sheds, garages, greenhouses, tarp or metal roofs on a structure, rooftop
    terraces sharing the building's outline). Tarps lying flat with no shadow: `DEV`.
5.2 Roof or yard, when the surface is dark or earth-coloured: it is a roof if it is flat and even in tone, has straight
    edges, and shows roof objects (water tanks, small square openings, vents, stairs heads) or casts a straight shadow
    onto a lower neighbour. It is a yard (`DEV`) if it shows ground texture: tracks, scattered debris, plants, a tree,
    people or animals, or objects lying at random.
5.3 Dark straight-edged rectangles behind row houses beside an alley: `DEV` if a car or bay lines are visible inside,
    else `BUILD` (garage roof).
5.4 Roofless walled cells (foundations or unfinished houses): judge each cell, not wall height. A cell no larger than
    a room (under about 6 m, 12 to 24 original px) with a bare, dark or rubble floor is `BUILD`. A cell whose floor shows
    grass, duckweed or water takes the floor's code (`RANGE`, `WATER`). An enclosure larger than a room is a yard: `DEV`.
    A patch holding both rooms and yard: count room cells as `BUILD` and yard as `DEV`, then rule 2.
5.5 Small irregular grey blobs with no straight edges and no shadow, even if `sam3` says "building": rule 8.3.

## 6. Road or developed space
6.1 Paved street: `ROAD` is the asphalt or concrete carriageway only, including medians between its kerbs and a dead-end
    turning head at its end. Strips between the carriageway edge and the walls or fences (dirt shoulders, sidewalks,
    verges) are `DEV` (grass verge: rule 10.3). A shaded strip whose surface is continuous with the carriageway, with no
    kerb line or change of material, is `ROAD`.
6.2 Unpaved street with no kerb: `ROAD` runs from wall to wall (fence to fence) where the facing compound walls are at
    most about two car widths apart. Where it opens into a square or yard, extend the street's two edges from its
    nearest narrow stretch straight across the opening; inside them `ROAD`, outside `DEV`.
6.3 A lane from the street into a yard, parking court, cemetery or industrial site, about car width or wider, is `ROAD`
    up to where it opens into the yard; the yard itself is `DEV`. Narrow walled lanes in dense towns: `ROAD`.
6.4 A paved path under about 4 m wide (8 to 16 original px) with no cars on it and no lane markings, running through a
    park, golf course, scrub or along a railway, or joining two streets as a footpath or cycle path, is `DEV`. With a
    car on it, or carrying tyre tracks into buildings, it is `ROAD`. A paved service road beside a highway: `ROAD`.
6.5 A wide strip of churned earth with excavators or rubble beside a road: `DEV`.
6.6 Dirt track between fields: `ROAD` if a bare wheel track at least car width covers more than half the patch; a thinner
    track is part of its margin (usually `RANGE` or `AGRI`).

## 7. Sparse or dry vegetation on soil (RANGE or DEV/BARE)
7.1 Decide by what forms the background. If bare soil is the continuous background and plants (green or dry brown grass,
    small shrubs) sit on it as separate tufts or dots: unvegetated earth, go to rule 8. If plant cover is the continuous
    background and soil shows only as gaps, paths or spots: `RANGE`. This applies to vacant lots, compound yards,
    fenced plots, verges and plaza or garden beds alike.
7.2 Dead grass counts as plants when it shows a fibrous or tufted texture; smooth even tan or brown ground is soil.

## 8. Bare ground or developed space (unvegetated earth)
8.1 `DEV` (compacted soil) if the patch is fenced or walled, or buildings, walls, fences or roads border it on at least
    two sides: yards, compounds, vacant lots, plazas, farmyards, livestock pens, school yards, dirt sports grounds, house
    plots and building sites. Footpaths alone do not make it `DEV`.
8.2 Otherwise `BARE`: open desert, natural slopes and gravel hillsides (even crossed by footpaths), eroded ground,
    cleared earth or muddy trails in forest, dry riverbeds, beaches, rubbish spots on open verges.
8.3 Heaps of sand, gravel, rock, soil or cement, and irregular round grey blobs: `BARE`, wherever they are. Heaps of hay,
    straw or dung: `DEV`. Stacked building blocks in neat rows with straight edges: `DEV`.

## 9. Tree or rangeland
9.1 `TREE` if you can make out individual rounded crowns at least about 3 m across (lumpy texture with darker edges or
    gaps between crowns), even when their shadows are weak. Tall dense tropical scrub, regrowth and palm stands with that
    lumpy crown texture: `TREE`. Leafless crowns with a branching texture count by their outline as `TREE`.
9.2 `RANGE` if the cover is smooth or fine-grained with no crowns you can separate: grass, lawns, low bushes, scrub,
    vine-covered ground, leafless shrub clumps smaller than 3 m.
9.3 Dark smeared blobs where no shape can be seen: `TREE` if darker than the grass around them and at least 3 m across,
    else `RANGE`.
9.4 A hedge or tree line: `TREE` if it casts a shadow as wide as itself or wider, else `RANGE`.
9.5 Gardens, backyards and shrubland mixing lawn, shrubs, sheds and small trees: use rule 2.

## 10. Agriculture, orchards and other single cases
10.1 `AGRI` needs a visible sign of cultivation: rows, furrows, tilled soil, a regular grid of evenly spaced trees,
     rice paddies inside their bunds. Faint lines count only if parallel and evenly spaced across the whole plot.
10.2 Trees standing on the orchard or plantation grid, even larger or darker ones, are `AGRI`. A belt of trees off the
     grid spacing (irregular, taller, mixed crowns) inside or along an orchard is `TREE`.
10.3 Grass margins and headlands with no rows of their own: `RANGE`. Bare tilled headlands joined to the field: `AGRI`.
     Pale strips at a paddy grid edge with no bunds around them: rule 8.
10.4 Sports pitches and courts (painted lines, goals, an oval or rectangular pitch shape, a running track around it):
     `DEV`. Cemetery slabs: `DEV`; cemetery lawn: `RANGE`.
10.5 Grass verges between sidewalk and road: `RANGE` if grass is the background (rule 7.1), else `DEV`.
10.6 `WATER` needs a flat, smooth, textureless surface with a sharp edge: ponds, duckweed or algae mats on standing water,
     pools (smooth light blue with a rim). A small brown stain or mud spot in grass is not water: label the ground.
     A small blue object with seams, a ridge or a shadow is a tarp roof: `BUILD`.
