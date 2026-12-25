Version T1
Revised from GUIDE_v0 using only the round-0 agreement table for setA (setA\agree_r0a_r0b.csv: per-code agreement of two blind labellers and their most frequent disagreeing code pairs); no labeller notes were used.

# Labelling guideline T1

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

Take them in order and stop at the first that applies. Each rule names what to look at in the picture.

### 1. Objects that are not land cover: vehicles, containers, shadows
1a. Vehicles (cars, vans, trucks, buses, trailers, tractors, construction machines, boats on land) are never `BUILD`.
    Give the patch the code of the surface the vehicle stands on: on a street or highway lane `ROAD`; in a parking lot,
    yard, forecourt or driveway `DEV`; on grass `RANGE`; on bare soil apply rule 3. A `sam3` = "vehicle" hint means
    "use the surface", not a class of its own.
1b. A rectangular object with wheels, a cab, windscreen, or that sits in a row of parking bays is a vehicle, even when
    long and white (lorries, buses, caravans). Shipping containers, stacked pallets, piles of goods and parked
    equipment in a yard are not buildings either: `DEV`.
1c. `BUILD` needs a fixed roofed structure: a roof with edges/ridges, a cast shadow showing height, and a footprint that
    is part of a parcel (houses, sheds, warehouses, garages, carports, roofed canopies such as petrol-station roofs).
    A small shed or kiosk with a roof is `BUILD`.
1d. A dark shadow patch is labelled as what lies under the shadow, judged from the visible edges and the neighbouring
    surface it continues: shadow on a car park `DEV`, on a street `ROAD`, on grass `RANGE`. The shadow cast BY a
    building onto the ground is not `BUILD`; only the roof itself is `BUILD`. If nothing under the shadow can be seen,
    use the surface the shadow edge touches on the side away from the object casting it.

### 2. Paved surfaces: `ROAD` or `DEV` (and `BUILD` edges)
2a. `ROAD`: a strip made for vehicles to travel along: long, of fairly constant width, continuing to the tile edge or
    joining other roads, often with lane markings, kerbs or a centre line. Includes the full carriageway width,
    road junctions, roundabouts, railway tracks, and an unpaved soil or gravel track used as a road (wheel ruts,
    constant width, linking places).
2b. A driving aisle between rows of parking bays is `ROAD` (published rule) only when it is a through-lane that
    continues past the lot or connects two streets. The bays and the lot's internal circulation space are `DEV`.
2c. `DEV`: pavements/sidewalks beside a road, footpaths, parking lots and bays, forecourts, loading yards, paved
    courtyards, plazas, a driveway serving one property, open storage yards. A sidewalk next to a road is `DEV` even
    when it touches the road patch; the kerb line is the boundary.
2d. Flat paved ground around or between buildings (yards, alleys between warehouses that do not continue as a street)
    is `DEV`, not `BUILD`. A patch is `BUILD` only when more than half of it is roof.
2e. Flat roofs and roof terraces (seen as roof: parapet edge, vents, AC units, skylights, shadow on the ground beside
    them) are `BUILD`, even if grey like concrete.

### 3. Earthen surfaces: `BARE` or `DEV` (or `RANGE`)
3a. Earth, sand or gravel inside built-up land and showing human use is `DEV` (compacted soil / construction site):
    tyre tracks, parked vehicles or stored material on it, straight edges or fences, inside a yard or lot, next to
    buildings, a levelled building plot, or earthworks of a construction site.
3b. `BARE` is earth, sand or rock with natural edges and no sign of use: beaches, dunes, rock outcrops, riverbanks,
    eroded slopes, natural open soil in countryside, loose heaps of earth outside a site.
3c. An unpaved track for vehicles is `ROAD` (rule 2a), not `BARE` or `DEV`.
3d. Earthen ground with scattered vegetation: if green or dry plant cover is more than half the patch, `RANGE`;
    otherwise apply 3a/3b.

### 4. Vegetation: `TREE` or `RANGE`
4a. `TREE` when more than half the patch is tree crown: rounded or lumpy crowns with a cauliflower texture, visible
    crown edges, and a dark cast shadow beside them showing height. Hedgerows of tall trees count.
4b. `RANGE` for grass, lawns, and low bushes or shrubs: smooth or fine texture, no distinct crown outline, little or no
    cast shadow. Single small bushes inside a lawn stay `RANGE`.
4c. A patch split between crowns and grass: count area. Crown area includes the crown only, not its shadow on grass;
    shadow on grass counts as `RANGE`.
4d. Tree crowns overhanging a road, car park or roof: if crown covers more than half the patch, `TREE`; otherwise the
    surface below (`ROAD`, `DEV`, `BUILD`).

### 5. Vegetation or surface: `RANGE` against `DEV`/`ROAD`
5a. Real grass (uneven tone, patchy, worn or dry spots) on verges, road medians, roundabouts, parks and gardens is
    `RANGE`. A grass verge between road and sidewalk is `RANGE` when grass covers more than half the patch.
5b. Artificial turf and sports courts (uniform flat colour, painted lines, sharp rectangular edges, often bright green,
    blue, red) are `DEV`.
5c. Paving with weeds or sparse grass growing through it stays `DEV` (or `ROAD`) unless vegetation covers more than half.

### 6. Still undecided
6a. If after rules 1 to 5 you are between two codes, choose the code of the larger neighbouring patch of the same
    material that this patch continues without a visible edge.
6b. Use `UNSURE` only when the surface cannot be seen at all (for example a black shadow with no visible edges and no
    neighbour to continue).
