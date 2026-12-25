Version S2
Revised from GUIDE_S1 using one labeller's round-1 notes on set A (setA\notes\r1Sa_B0 to r1Sa_B13); no agreement table, no ground truth.

# Labelling guideline, version S2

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

Take them in order, stop at the first that applies. Judge the surface seen from above: whatever is on top (canopy, roof)
is what the patch "is", except vehicles and shadows (rule 2). Scale: a car is about 2 m wide and 4.5 m long; use cars
in the tile as your ruler for every size test below.

## 1. Image gaps
- 1a. Black no-data area covers more than half the patch: `UNSURE`. Otherwise label the visible imagery only.

## 2. Vehicles and shadows (label the ground, not the object)
- 2a. A car, truck, trailer or other vehicle (or `sam3` = "vehicle") takes the code of the ground under it. Long white
  boxes about truck-trailer size (about 2.5 m x 12 m) standing in a yard or lot with no shadow taller than a car's: vehicles.
- 2b. Parking: cars parked parallel to the kerb in a lane along the street: `ROAD`. Cars parked side by side, nose-in or
  angled (bays), whether along the street edge, on a median or in a lot: `DEV`. Any other ground: rules 5 and 6.
- 2c. Shadow takes the code of the ground it falls on: follow the surface that runs into the shadow. For a street in
  shadow, extend its straight edges from where they are visible on either side; inside those lines `ROAD`, outside them
  apply rule 6a (sidewalk `DEV`) or the yard surface. Never extend `BUILD` over a cast shadow. Nothing traceable and
  shadow over half the patch: label the largest visible share of the rest; if nothing is visible, `UNSURE`.

## 3. Buildings and structures
- 3a. `BUILD` needs a solid roof: an opaque top with straight edges that casts its own shadow or is joined to one that does.
- 3b. Surfaces at roof height belong to the building: roof terraces, parapet-walled roof areas, open-roofed rooms of
  unfinished upper floors, and thin dark gaps (a few px) between adjoining roofs: `BUILD`. A surface counts as roof
  height if it lies inside the building's outline and no cast shadow or ground (plants, cars, paths) separates it from
  the roof. A dark area holding parked cars is ground, never a roof (rule 2b).
- 3c. Shade nets, mesh or tarp covers on poles (textured or see-through, ground or plants visible beneath): not `BUILD`;
  label the ground under them. A blue or coloured tarp lying on the ground is not `BUILD`, whatever `sam3` says.
- 3d. Walls or foundations with no roof: `DEV`, unless the cells inside are filled with green: smooth textureless green
  (no clumps, no shadows) is `WATER` (rule 4b); textured green vegetation over half the inside is `RANGE`.
- 3e. Dense settlements: estimate the shares of roofs, yards and alleys; roofs majority (or largest share): `BUILD`.
  Where roofs and walled yards are the same colour and you cannot tell them apart, a cell is a yard if it contains
  objects, plants, a tree or a cast shadow on its floor from the surrounding walls; uniform cells are roofs.

## 4. Water
- 4a. Visible open water and pools: `WATER`.
- 4b. Smooth, textureless, flat area (no plant clumps, no shadows, no furrows) inside wet ground or a wall grid: `WATER`,
  even if green (duckweed/algae), soft-edged, or `sam3_water_pct` is 0.
- 4c. In a garden, a green area is `WATER` only if it is darker and smoother than the lawn beside it AND has a rim
  (stones, edging) or reflections; otherwise `RANGE`.

## 5. Ground: vegetation cover first, then BARE vs DEV
- 5a. Vegetation (green or dry grass, scrub, stubble) visibly covers more than half the ground of the patch: go to
  rules 7 and 8. Less than half: the patch is unvegetated ground; continue with 5b to 5f.
- 5b. Sports and activity grounds (marked pitch or court, clay or dirt pitch, running track, riding arena): `DEV`.
- 5c. Cemetery grave fields (rows of slabs or stones): `DEV`. Cemetery lawn without slabs: `RANGE`.
- 5d. Flower beds and planted median strips inside paved squares or streets: plants cover over half the bed: `RANGE`;
  mostly bare soil: `DEV`.
- 5e. Bare ground is `DEV` if it shows use marks: tyre tracks, parked objects, heaps, stored material, pens or sheds,
  machinery, foundations, graded fresh earth or topsoil beside new construction; or if it is a yard of one plot fenced or
  walled on all sides and attached to a building (courtyard, compound, corral, farmyard). Footpaths alone are not use marks.
- 5f. Any other bare sand, rock, soil, gravel or rubble with no use marks (open desert, beaches, riverbanks, vacant
  lots and open squares between compounds that are not one walled yard, open ground at a settlement edge): `BARE`.

## 6. Roads, lanes, tracks and paths
- 6a. A strip is `ROAD` only if it is a vehicle way: it joins streets at its ends or runs through, and it shows at least one
  of: vehicles on it, lane or centre markings, wheel ruts or tyre tracks, a kerb with sidewalks, or width of two car
  widths (about 4 m) or more in a settlement street pattern. Paved or dirt does not matter.
- 6b. Otherwise a path is `DEV`: footpaths, sidewalks, the sliver between kerb and block edge, park paths and cycleways
  through grass or estates (even 3 to 5 m wide), alleys that end at a yard.
- 6c. Farm and field-edge tracks with wheel lines or ruts: `ROAD`; with no wheel lines: label by rule 5 or 8 as the
  surrounding field edge.
- 6d. Driveways to one house, yards and aprons between buildings with no through-line: `DEV`. Where a street or track
  opens into an apron or junction yard, extend the street's two straight edges across it; the part outside is `DEV`.
- 6e. A strip being built (machinery, graded earth, no finished surface), even beside a highway: `DEV`.
- 6f. Verges outside the traffic surface: grass `RANGE`, trees by rule 7, bare ground by rule 5.

## 7. Trees vs bushes vs grass (TREE vs RANGE)
- 7a. `TREE` if more than half the vegetation shows separate rounded crowns at least 3 m across (larger than a car's
  length) or casts a shadow on the ground at least as wide as a car. Includes leaf-off trees with a branching crown and shadow.
- 7b. `RANGE`: grass, low scrub, shrub beds, clipped hedges, and dense thickets or vine-covered slopes that read as a
  continuous carpet with only a thin edge shadow and no separate crowns; also shrub clumps smaller than a car.
- 7c. Hedgerows and tree-lined verges: apply 7a/7b to the canopy covering more than half the patch.
- 7d. Canopy over a roof, sidewalk, yard or road: `TREE` only if it clearly covers more than half; if you cannot tell
  whether it passes half, label what is under it.
- 7e. Gardens mixing lawn, shrubs, crowns, sheds and pools: take the largest share; if crowns and lawn look equal, `RANGE`.

## 8. Cultivated vs wild vegetation (AGRI vs RANGE)
- 8a. `AGRI` if rows or furrows are visible over more than half the patch (faint or broken rows and old ridges count),
  tilled soil, a regular grid of crowns (orchard, vineyard, plantation), or bunded paddies (also fallow or cracked).
- 8b. A plot that is one cell of a grid of cultivated fields (shares straight edges with fields that show crops or rows,
  similar size and shape) is `AGRI` even when uniform, grassy, fallow or dry. Ground outside the outermost bund or field
  edge (gravel strips, verges): rule 5 or 7.
- 8c. Uniform cover with no rows and not a cell of a field grid: `RANGE` (gardens, verges, plots beside houses,
  fenced plots inside settlements, wet grassland, scrub).
- 8d. Tree seedlings in rows inside a forest clearing (no field grid around): `RANGE`. Palm or banana stands without a
  regular grid: `TREE`.
- 8e. Allotments: small crop beds over half: `AGRI`; otherwise the largest share.

## 9. Still undecided
- 9a. Two classes look equal and rules 1 to 8 do not settle it: take the first in this order: `BUILD`, `ROAD`, `WATER`,
  `TREE`, `DEV`, `AGRI`, `RANGE`, `BARE`. Use `UNSURE` only under rules 1a and 2c.
