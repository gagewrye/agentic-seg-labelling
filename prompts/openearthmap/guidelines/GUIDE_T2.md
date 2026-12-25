Version T2
Revised from GUIDE_T1 using only the round-1 agreement table for setA (setA\agree_r1Ta_r1Tb.csv: per-code agreement of two blind labellers who used T1, and their most frequent disagreeing code pairs); no labeller notes were used.

# Labelling guideline T2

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
clearly disagree, the picture wins; when the picture is ambiguous, follow the hint as rules 2 and 7 say.

## Rules that decide the hard cases

Take them in order and stop at the first that applies. Each rule names what to look at in the picture.

### 0. Patches split between two surfaces
0a. Judge the patch inside its own outline only, not the object it touches. Count area; crowns, roofs and pools count by
    their visible top surface, shadows count as the ground they fall on.
0b. If you cannot tell which part is larger (roughly 40/60 or closer), give the code of the surface under the patch
    number (the number is drawn near the patch centre).
0c. Thin sliver patches (a few px wide) along a boundary take the code of the surface that fills the sliver, even if it
    is only the edge of a larger object: a sliver of roof edge is `BUILD`, a sliver of kerb/pavement is `DEV`.

### 1. Objects that are not land cover: vehicles, containers, stored goods
1a. Vehicles (cars, vans, trucks, buses, trailers, tractors, machines, boats on land) are never `BUILD`. Give the code
    of the surface they stand on: street or highway lane `ROAD`; parking lot, yard, forecourt, driveway `DEV`; grass
    `RANGE`; bare soil rule 4. A `sam3` = "vehicle" hint means "use the surface".
1b. Shipping containers, stacked pallets, piles of goods, parked equipment and open storage are `DEV`.

### 2. `BUILD` against `DEV` (roof or ground?)
2a. A patch is `BUILD` when more than half of it is roof: a raised fixed structure with straight roof edges, ridges,
    corrugation or panel lines, vents/AC units/skylights, and a cast shadow on the ground along one side.
2b. Flat grey roof against grey paving: it is roof if it is enclosed by a straight edge with a dark shadow band or a
    parapet line on the ground side, or if it continues a roof without an edge. Otherwise it is ground (`DEV`).
2c. Dark shadow bands beside a building (the strip on the ground in the building's shadow) are `DEV` (or `ROAD`/`RANGE`
    by what continues past the shadow edge), never `BUILD`. A dark patch that is enclosed by roof edges on all sides and
    has its own shadow is a dark roof: `BUILD`.
2d. Carports, roofed canopies (petrol station, loading dock roof), sheds, kiosks, greenhouses, roofed stands: `BUILD`.
    Open-sided frames with no roof surface, fences, walls and low ramps: `DEV`.
2e. Still ambiguous after 2a to 2c: `sam3` = "building" decides `BUILD`; `sam3` = "none" decides `DEV`.

### 3. `ROAD` against `DEV` (paved strips)
3a. `ROAD`: the carriageway of a public street, highway, railway or runway: a strip of constant width that leaves the
    tile or joins another road at both ends, usually with a centre line, lane markings or kerbs. Its junctions and
    roundabouts are `ROAD`; a bus/turn lane or painted cycle lane inside the carriageway is `ROAD`.
3b. Everything paved beside the kerb is `DEV`: sidewalks, footpaths, cycle paths separated from the carriageway,
    driveways, entrances crossing the sidewalk, forecourts.
3c. Paved space inside a lot or yard (bounded by buildings, fences or parking bays) is `DEV`, including its driving
    aisles and service lanes between buildings, UNLESS the strip runs the full length between two lots or two streets,
    with bays or buildings on both sides and open ends on both: then it is `ROAD` (the published "lane between parking
    lots").
3d. An alley or service road that continues out of the tile or into a street at both ends with no gate or yard at
    either end is `ROAD`; a dead-end lane that ends in a yard, loading dock or car park is `DEV`.
3e. Unpaved tracks: rule 3a/3d apply (a soil track linking places is `ROAD`).

### 4. Earthen surfaces: `BARE`, `DEV` or `RANGE`
4a. Earth, sand or gravel inside built-up land with signs of use (tyre tracks, stored material, straight edges, fences,
    levelled plot, construction works, next to buildings) is `DEV`.
4b. `BARE`: earth, sand or rock with natural edges and no sign of use (beaches, dunes, rock, riverbanks, eroded slopes,
    open soil in countryside), and loose earth heaps outside a site.
4c. Earth with plants: if green or straw-coloured plant cover (fine, uneven texture) is more than half the patch,
    `RANGE`; if the ground colour shows through in more than half, use 4a/4b.

### 5. Vegetation: `TREE` against `RANGE` (and `AGRI`)
5a. `TREE` needs crowns with height: lumpy/cauliflower texture AND a dark cast shadow beside each crown. Crowns larger
    than a car (about 4 m, i.e. wider than a parked car seen in the tile) with shadow are `TREE`.
5b. Bushes and shrubs smaller than a car, hedges with no cast shadow wider than a car's width, shrubland of small
    clumps, and lawns are `RANGE`.
5c. Mixed crown and grass: count crown area only (not shadow); if close, rule 0b.
5d. `AGRI` instead of `RANGE` only with visible farming: crop rows, tillage or mowing stripes, regular rectangular
    field edges in rural land, orchard/vineyard rows. Grass in towns, verges, parks, gardens, golf courses and unkept
    rural scrub is `RANGE`. Trees in straight regular rows (orchard) are `AGRI`; other tree groups are `TREE`.

### 6. Vegetation against paved surface: `RANGE`/`TREE` against `DEV`/`ROAD`
6a. Real grass on verges, medians, roundabouts and in parks is `RANGE` when grass covers more than half the patch.
6b. Artificial turf and sports courts (flat uniform colour, painted lines, sharp rectangular edges) are `DEV`.
6c. Paving with weeds or sparse grass stays `DEV`/`ROAD` unless plants cover more than half.
6d. Crowns overhanging a road, car park or roof: `TREE` only when crown covers more than half the patch; tree shadow on
    paving is the paving (`DEV`/`ROAD`).
6e. Green roofs and roofs with plant pots are `BUILD`; a roof partly hidden by crowns follows 0a/0b.

### 7. Water
7a. Any swimming pool (bright blue/turquoise, sharp edges) is `WATER`, however small; its paved surround is `DEV`.
    An empty or covered pool is `DEV`.
7b. Ponds, rivers and lakes: `WATER` when open water surface (smooth, dark or green-brown, no texture, reflections) is
    more than half the patch. Floating plants, reed beds and wet grass with water showing through less than half are
    `RANGE`; overhanging crowns over more than half are `TREE`.
7c. Dark smooth patch: water if it has a shoreline and no object casting it; shadow if it lies on the far side of a
    building or tree from the sun and has that object's outline. If still unclear, `sam3_water_pct` 50 or more
    decides `WATER`, under 50 decides the shadow rule (2c).

### 8. Still undecided
8a. Choose the code of the larger neighbouring patch that this patch continues without a visible edge.
8b. `UNSURE` only when the surface cannot be seen at all and no neighbour continues into it.
