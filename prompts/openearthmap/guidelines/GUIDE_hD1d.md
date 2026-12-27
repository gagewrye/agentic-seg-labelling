Version hD1d
Revised from: labeller notes h0a_B0–B13 and h0b_B0–B13 and the agreement table agree_h0a_h0b.csv (the two labellers agreed on 83% of patches; DEV, RANGE and BARE agreed least).

# Labelling guideline, version hD1d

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

Hints in `<tile>.json` per patch: `sam3` ("building" or "vehicle" when an object detector outlined the patch as one, else "none"; it misses some) and `sam3_water_pct` (share of the patch the detector calls water). When a hint and the picture disagree, the picture wins.

## Rules that decide the hard cases

Take the rules in order for each patch. Stop at the first that applies. "Covers" means more than half of the patch area. Judge from the picture; use hints only to check.

1. **Vehicle patch** (a car, van or truck visible, or `sam3` = vehicle).
   - Vehicle sits on a moving carriageway or through lane (road edge markings, kerb or lane continuing beyond the patch) → `ROAD`.
   - Vehicle sits in a parking bay, car park, yard, alley-side lot or kerbside bay → `DEV`.
   - Do not decide by the vehicle; decide by the surface under it.

2. **Roof or roof-like object.**
   - A building roof (flat or pitched, with an edge or outline) covers the patch → `BUILD`. This holds even if a tree crown or shadow touches one edge.
   - Round white water tanks, satellite dishes, sheds with a roof outline inside a plot → `BUILD`.
   - Dark strip along a wall with no roof over it, and the ground is paved or concrete → `DEV`.
   - Pale flat surface beside buildings with no roof edge visible → `DEV` if hard, paved or concrete; go to rule 6 if it is loose earth.

3. **Water.**
   - Smooth, reflective, blue or teal surface inside a pool outline or basin → `WATER`.
   - Dark, smooth water body with a tree fringe covering less than half of it → `WATER`. If the tree fringe covers more than half, `TREE`.
   - Pool deck, driveway, patio or pavement next to the pool → `DEV`.

4. **Marked or artificial surfaces.**
   - Rectangular surface with pitch, court or arena lines, goals, or fenced sand/clay surface (sports pitch, equestrian arena, tennis court) → `DEV`, even if the surface is grass or sand.
   - Unmarked mown lawn, park grass or golf rough → `RANGE`.

5. **Kerb, pavement and carriageway strips.**
   - Concrete or paved strip, pavement or kerb along a road → `DEV`.
   - Carriageway lanes with vehicle use → `ROAD`.
   - Concrete median island → `DEV`.
   - Edge slivers that straddle a kerb: code by the side of the kerb the patch centre falls on.

6. **Unpaved, unvegetated ground.** Check in this order:
   - a. Dirt or soil track that runs through between plots or fields to another route (continues beyond the patch, wide enough for a vehicle) → `ROAD`.
   - b. Dead-end yard, courtyard or lot edge with no through-route → go to c.
   - c. Loose, powdery or sandy earth with no vegetation → `BARE`.
   - d. Hard, smooth, trodden or rolled earth in a yard or lot → `DEV`.
   - e. Pale, almost white, unworked plot with no crop and no furrows → `BARE`.

7. **Cultivated land.**
   - Ploughed or tilled brown field with furrows, or rows of crops or garden beds in a grid → `AGRI`.
   - Orchard or vineyard with bare ground between tree rows → `AGRI` for the whole patch.
   - Narrow green strip on a field margin or bund: crown shadows visible → `TREE`; uniform field texture with no crowns → `AGRI`.

8. **Vegetation cover.** Apply only when rules 1–7 did not decide.
   - Individual crowns with a shadow under them, rounded or clumped, covering more than half → `TREE`. Palm groves with visible crowns → `TREE`.
   - Leaf-off deciduous canopy: `TREE` if branch crowns cover more than half; otherwise `RANGE` where brown open ground shows through.
   - Dark shrub or garden bush clumps with no separate crown shadow → `RANGE`.
   - Grass, lawn, scrub, grave plots with grass, or shrub cover below half of the patch with the ground visible → `RANGE` if green cover is more than half; otherwise `BARE` if the rest is loose earth.
   - Dry brown ground with sparse shrubs where green cover is half or less → `BARE`.

9. **Fallback.** If no class covers more than half of the patch, and the picture gives no tie-break from rules 1–8 → `UNSURE`. Use `UNSURE` only when the patch cannot be read: it is cut off, blurred, or mixes three or more surfaces with none above half.
