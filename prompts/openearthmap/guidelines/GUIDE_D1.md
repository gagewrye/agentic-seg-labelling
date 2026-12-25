Version D1
Revised from GUIDE_v0 using the setA round-0 notes of two blind labellers (r0a_B0-B13, r0b_B0-B13) and their agreement table (agree_r0a_r0b.csv).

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

Take them in order and stop at the first that applies. "Share" always means share of the patch's area as seen from above.

## 1. No data
1.1 Black no-data area covers more than half the patch: `UNSURE`. Otherwise label the imaged part.

## 2. Vehicles (no vehicle class)
2.1 A car, truck or machine takes the code of the ground it stands on, judged from the ground right around it.
2.2 On the carriageway of a street, including a kerbside parking lane and cars parked in a row along the street edge: `ROAD`.
2.3 In a parking lot or its bays, a driveway, a yard, a petrol-station forecourt or a construction site: `DEV`.
2.4 On unpaved ground beside a road (verge, rubble strip, works area): the code that ground gets under rules 6 and 7.

## 3. Shadows
3.1 A dark shadow is never its own class. Label the surface the shadow falls on: follow the surface that continues out
    of the shadow (street, yard, lawn) and give that code.
3.2 The building that casts the shadow is only its roof outline. A patch that is mostly shadow on the ground beside a
    building is not `BUILD`.
3.3 If you truly cannot see what continues out of the shadow, give the code of the ground neighbour sharing the longest
    border with the patch.

## 4. Buildings and structures
4.1 Anything roofed is `BUILD`: houses, shacks, corrugated-metal or tarp roofs on a structure, sheds, garages, small
    greenhouses, flat dark rooftop terraces that sit on top of a building (they share its outline and cast its shadow).
4.2 Small grey/white/rusty blobs in a dense settlement with straight edges, square corners and a shadow on one side:
    `BUILD`. Irregular blobs with no straight edges and no shadow (rubble, debris, loose sheets on the ground): rule 7.
4.3 Roofless walls: walls tall enough to cast a visible shadow and enclosing house-sized rooms: `BUILD`. Foundations
    or wall outlines at ground level with no shadow, or an excavated pit: `DEV` (construction site).
4.4 A tarp lying flat on the ground (no structure under it, no shadow): `DEV`.
4.5 A patch mixing roofs with yards and alleys between them: `BUILD` if roofs cover more than half, else the largest
    other class. A roof partly under an overhanging tree: `BUILD` unless canopy covers more than half.

## 5. Mixed patches with no class over half
5.1 Give the class with the largest share (count tree canopy as `TREE`, lawn and shrubs as `RANGE`, paving as `DEV`,
    roofs as `BUILD`). Use this for backyard mosaics, garden strips, sidewalks with street trees, streets under canopy.
5.2 If two classes look equal, take the one listed first: `BUILD`, `ROAD`, `TREE`, `WATER`, `AGRI`, `RANGE`, `DEV`, `BARE`.

## 6. Road or developed space
6.1 A strip wide enough for a car (at least about 3 m: 6 to 12 original px, 18 to 36 px in the enlarged view) that
    connects to the street network is `ROAD`, paved or not. This includes dirt streets and alleys between house rows,
    the lane between parking-lot rows, and medians and shoulders lying between the kerbs.
6.2 Narrower paved or trodden strips (footpaths, park paths, sidewalks, back passages) are `DEV`, as are strips outside
    the kerb.
6.3 A paved or dirt area that is wider than the street and does not lead anywhere (yards between warehouses, loading
    aprons, plazas, squares, forecourts, driveways ending at a house) is `DEV` (or `BARE` only under rule 7.3). A lane
    between warehouses that is open at both ends and as narrow as a street is `ROAD`.
6.4 Where an unpaved street opens into a square or yard with no edge, the street keeps its own width as `ROAD`; the
    widened part is `DEV`.
6.5 A dirt track between fields or orchard blocks: `ROAD` if a continuous bare wheel track covers more than half the
    patch, otherwise the class of the margin it runs through (usually `RANGE` or `AGRI`).
6.6 A wide strip of churned earth with excavators or rubble beside a highway: `DEV` (construction site).

## 7. Bare ground or developed space (unvegetated earth)
7.1 Unvegetated earth inside a settlement is `DEV` (compacted soil): yards, compounds, courtyards, walled or fenced lots,
    vacant lots between houses, plazas, livestock pens and farmyards, school yards and playgrounds, dirt sports grounds,
    sand riding arenas, house plots and building sites. "Inside a settlement" means buildings, walls, fences or roads
    border the patch on at least two sides, or it shows use marks (tyre tracks, paths, objects, heaps of hay or debris).
7.2 Unvegetated earth outside settlements, with no fences or use marks, is `BARE`: open desert, natural sand, rock
    outcrops, eroded slopes, dry riverbeds, beaches.
7.3 Heaps or piles of sand, gravel, rock or soil are `BARE` wherever they are.
7.4 Bare-soil beds in a plaza or garden: `RANGE` if plants cover more than half, else `DEV`.
7.5 Pale dry or cracked soil inside a field grid bounded by bunds or furrows: `AGRI`; outside the grid: rule 7.1/7.2.

## 8. Tree or rangeland
8.1 `TREE` when the vegetation has rounded crowns at least about 3 m across (6 to 12 original px) that each cast a
    distinct dark shadow, or forms a closed lumpy canopy with dark gaps between crowns. Leafless winter canopy with a
    branching texture and shadows is `TREE`.
8.2 `RANGE` when the vegetation is smooth or fine-grained with little or no shadow: grass, lawns, low bushes, shrub
    scrub, low hedges, garden beds.
8.3 Grassland with scattered bushes or trees: count only the shadow-casting crowns as `TREE` and apply rule 5.
8.4 A hedge or tree line: `TREE` if it casts a shadow as wide as itself or wider, else `RANGE`.

## 9. Agriculture or rangeland
9.1 `AGRI` needs a visible sign of cultivation: rows, furrows, tilled soil, a regular grid of evenly spaced trees
    (orchards, plantations, row-planted saplings), rice paddies inside their bund grid (fallow ones too).
9.2 Without such a sign it is `RANGE`: lawns, mown grass lots, gardens, allotments (small plots with sheds), uniform green
    cover with no rows, fallow land with no furrows.
9.3 A line of tall trees inside an orchard grid is `AGRI`; a tree line along an orchard's edge is `TREE`.

## 10. Other single cases
10.1 Sports pitches with painted line markings: `DEV`, whether the grass looks natural or artificial.
10.2 Cemetery fields of grave slabs: `DEV`. Cemetery lawn without slabs: `RANGE`.
10.3 Grass verges between sidewalk and road: `RANGE` if grass covers more than half, else `DEV`.
10.4 Flat, smooth, bright yellow-green or dark patches in wet ground (duckweed or algae on standing water): `WATER`,
     even if `sam3_water_pct` is 0.
