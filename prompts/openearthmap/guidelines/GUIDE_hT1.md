Version hT1
Revised from: agreement table `tiles/agree_h0a_h0b.csv` only (blind labeller-pair agreement per code, and the most frequent disagreeing code pairs). No labeller notes were available.

You get one image tile at a time (512 x 512 px, shown enlarged 3x; 1 original pixel is 0.25 to 0.5 m on the ground, so a tile is roughly 130 to 250 m across). Outlines of numbered patches are drawn on it. For every patch number give one code. Label what the patch mostly is (more than half its area).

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

Hints in `<tile>.json` per patch: `sam3` ("building" or "vehicle" when an object detector outlined the patch as one, else "none"; it misses some) and `sam3_water_pct` (share of the patch the detector calls water). When a hint and the picture disagree, the picture wins. A hint supports a test below; it never settles one on its own.

## Rules that decide the hard cases

Take the rules in order for each patch. Stop at the first rule that applies. "Majority" means more than half of the patch's area, judged from the picture.

**Rule 1. Building (BUILD against DEV, ROAD, BARE, RANGE, TREE).**
Is there a roof: a closed outline with a crisp roof edge, and a cast shadow or a visible wall face along one side that shows height? If roof planes cover the majority, the code is `BUILD`. A flat grey or pale surface with no roof outline and no shadow or wall face is not `BUILD`, even if the hint says "building". Go on to Rule 2.

**Rule 2. Road (ROAD against DEV, BARE, RANGE, TREE).**
Is the majority a strip at least three times as long as it is wide, which runs past the patch edges or joins another road or a railway, and which carries vehicles (lane markings, wheel ruts, or vehicles on it)? If yes, the code is `ROAD`. A lane between parking bays is `ROAD` under this test. A narrow strip used only by people (footpath, sidewalk, path worn for walking) is not `ROAD`; it goes on to the later rules and is `DEV` if it is paved, compacted or a footpath. A compact parking area, plaza or yard is not `ROAD`, however many lines it has. Go on to Rule 3 if no.

**Rule 3. Tree (TREE against RANGE, DEV, ROAD, BUILD).**
Are the majority of the patch's area covered by tree crowns: rounded or irregular canopy outlines with dark shadow pockets beneath, or clear height shadows? If yes, the code is `TREE`. If the crowns cover less than half, the patch is not `TREE`. It takes the class of the ground it mostly shows (Rules 4 to 8). Scattered trees on grass stay `RANGE`, and a few trees on pavement stay `DEV`.

**Rule 4. Agriculture (AGRI against RANGE).**
Do regular planted rows, furrows, or a uniform crop surface in a field parcel cover the majority? If yes, the code is `AGRI`. Grass or bush with no row structure is not `AGRI`; it is `RANGE` unless Rule 5 or 6 says otherwise.

**Rule 5. Artificial or natural green (DEV against RANGE).**
Is the green surface artificial? Look for painted court or pitch markings, edges that follow a court or pitch boundary, or a uniform, flat colour with no tuft or mottled texture. If yes, the code is `DEV`. If the grass is mottled, tufted or irregular, including park lawns and golf turf, the code is `RANGE`.

**Rule 6. Artificial or natural bare ground (DEV against BARE).**
Does the majority show man-made geometry: straight edges, kerbs, painted markings, parked vehicles, construction machinery, or a compacted surface bounded by hard edges? If yes, the code is `DEV`. If the ground is natural, with an irregular outline, sand or rock, and no man-made edges, the code is `BARE`. A compacted vehicle track is `ROAD` under Rule 2, not `BARE`.

**Rule 7. Vegetated or not (RANGE against BARE).**
Does visible vegetation (green or dried grass, herbs or bush texture) cover more than half of the patch? If yes, the code is `RANGE`. If not, the code is `BARE`. Sand or rock with a few scattered plants is `BARE`.

**Rule 8. Fallback.**
If no rule above applies, give the code of the surface that covers the most of the patch, using the definitions table. Use `UNSURE` only when two classes still tie after this rule, or when the patch cannot be read at all.

## Notes for labellers

- Judge area, not outline. A patch that is half roof and half pavement is decided by which is larger, not by which looks more like a building.
- Apply each test to what is visible in the picture. Do not use the place name or what the area is probably used for.
- If a patch passes a test only at its edge, that is not the majority; go on.
