Version hG1
Revised from the gold set (8 tiles, 1,025 patches: where both round-0 labellers gave the same wrong code, and the area confusion of each labeller), the round-0 notes of h0a and h0b, and the agreement table (h0a/h0b).

# Labelling guideline (hG1): aerial land-cover imagery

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

Take the tests in order for each patch and stop at the first that applies. "Share" means share of the patch's area.
Tests look only at what is visible in the picture. Where the gold set and the labellers disagree with the published
wording, the rules below follow the dataset's own annotation.

1. **Water (WATER).** A flat patch with no grass-blade, leaf or crown texture, lying in a low spot or edged like a pond,
   puddle, drain, algae film or pool, is WATER, whatever its colour from grey-green to pale lime. A turquoise or blue
   rectangle beside a deck is a swimming pool: WATER. A `sam3_water_pct` of 50 or more supports this test, but the picture decides.
   Gold: both labellers gave RANGE to water in 65 to 74 % of its area.

2. **Roof (BUILD).** BUILD needs a roof outline: a straight or pitched edge, a ridge line, or a wall shadow along one side
   of the patch. The outline counts in shade, in dark colour and under tree shadow.
   - Outline visible and the roof covers more than half the patch: BUILD.
   - No outline, and the surface is flat (pale or grey concrete, a yard, a court, a slab): not BUILD. Go to test 6 or 7.
   - Dark, roof-coloured ground with no outline (a garden bed, a shaded yard): not BUILD. Go to test 4 or 5.
   Gold: BUILD was over-called. DEV was labelled BUILD for 17 to 22 % of its area, while BUILD was labelled DEV for
   2 to 3.5 %. Both labellers called the same flat concrete and shaded grass BUILD in dense housing.

3. **Tree (TREE).** TREE needs crowns covering more than half the patch: lumpy crown outlines with shadow gaps between
   them. Brightness does not matter. A sunlit, light-green canopy with lumpy outlines is TREE. A crown whose outline is
   not visible is not TREE.
   Gold: RANGE was labelled TREE for 34 to 39 % of its area and TREE was labelled RANGE for 20 %. Both labellers called
   TREE-true canopy RANGE in 19 patches, most of them bright, lumpy canopy in closed forest.

4. **Grass and open ground (RANGE).** A smooth, even green surface with no crown outline covering more than half the
   patch is RANGE, even where a few small trees stand in it. A cleared grave plot, lawn or pale clearing with scattered
   trees inside a forest is RANGE.
   Gold: both labellers called RANGE-true open ground TREE in 48 patches, about half of them inside one forest tile.

5. **Dark shadow and gaps (not TREE).** A dark patch with no crown texture (a shadow strip between buildings, a dark
   gap in a yard, shade on paving) is not TREE. It is DEV on paving or in a yard, and RANGE on grass.
   Gold: DEV was labelled TREE for 15 to 21 % of its area, mostly dark gaps between houses.

6. **Vehicles and surfaces (ROAD vs DEV).**
   - A through-carriageway (asphalt or concrete, with lane markings or kerbs on both sides) is ROAD, and so is a vehicle
     sitting on it.
   - A car park, forecourt, pavement, kerb strip, footpath or driveway is DEV, including cars parked on it.
   - An unsurfaced track is ROAD only when it is a through-route joining a paved road at both ends. A dead-end track,
     a lane inside a settlement yard, or a gap between buildings is DEV.
   Gold: a vehicle on a carriageway was labelled DEV by both labellers (4 patches, 94 to 100 % of truth ROAD). ROAD was
   labelled DEV for 7 to 13 % of ROAD area; DEV was labelled ROAD for 19 to 20 % of DEV area, mostly on unsurfaced
   settlement and forest tracks. The unsurfaced-track part of this rule rests on that gold evidence and on the notes,
   and is the least settled test.

7. **Bare and compacted ground (BARE vs DEV).** Loose sand, dust, dry earth, or desert crust without walls and without
   trampling is BARE. Trodden or walled yard ground, hard-packed lots and equestrian or sports sand is DEV. Gold: BARE
   was right for 99.6 to 99.7 % of its area; the errors were DEV ground called BARE or the reverse in yards, so judge the
   trodden or walled look first.

8. **Default.** If no test above settles the patch, give the class that covers most of it, as the definitions table
   describes. Use UNSURE only when the picture cannot separate two classes at all.

## Notes for the next round

- Test 6 (unsurfaced tracks) is the least settled and should be checked against the next gold set before it is relied on.
- AGRI and BARE were already reliable on the gold set; no new rule was written for them.
