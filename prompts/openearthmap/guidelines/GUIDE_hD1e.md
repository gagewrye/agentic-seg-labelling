Version hD1e
Revised from labeller notes h0a and h0b (batches B0–B13 each) and agree_h0a_h0b.csv (overall agreement 0.83; weakest BARE, DEV, RANGE, WATER).

# Labelling guideline (aerial land-cover tiles)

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

Use these only when the definitions above do not settle the patch. Take the tests in order and stop at the first that applies. "More than half" means more than half of the patch's area.

1. **Vehicle.** For a patch outlined around a car, van or truck, the ground under the vehicle decides, not the vehicle. On a moving lane, a carriageway or its shoulder, code ROAD. In a bay off the carriageway, a car park, an aisle or a yard, code DEV.

2. **Roof.** If a roof is visible (roof edge, roofing texture, or the shadow cast by a roof edge) and covers more than half the patch, code BUILD. This includes water tanks, satellite dishes and dark-roofed sheds. A tree crown over part of a roof does not change this while the roof still covers more than half.

3. **Water.** A smooth, uniform surface with no crowns and no roof edge, filling more than half the patch, is WATER. This includes a swimming pool whose water fills the patch. A pool deck, driveway or paving around a pool is DEV.

4. **Pitch or arena.** A marked sports field (lines, goals or fencing), a clay or artificial-grass pitch, or a sand riding arena is DEV. Unmarked lawns, park grass and cemetery grass are not this; go on.

5. **Field.** Visible furrows or ploughed rows, a bounded plot of even crop texture, fenced vegetable beds in a grid, an orchard (rows of trees across a managed plot with cultivated alleys between them), or a planted strip between crop fields, is AGRI. This applies even where the ground between rows is bare. A pale plot with no furrows and no boundary is not this; go on.

6. **Road edges.** A paved or kerbed strip running alongside a carriageway, and a raised median island, are DEV. A lane surface up to the kerb, with lane markings or used by traffic, is ROAD. For a sliver at the tile edge that straddles a kerb, code by the side of the kerb where the patch centre falls.

7. **Dirt track.** An unpaved strip that carries vehicles, or runs through between two other places, is ROAD. A dead-end unpaved lane or a walkway between walls is not ROAD; go on to test 9.

8. **Tree.** Individual crowns with cast shadows, or a closed canopy with no ground visible, covering more than half the patch, is TREE. Palm clusters with visible crowns are TREE. A young planted stand (rows of small equal trees on pale ground, with no field boundary) is TREE. A narrow, dark, clumped hedgerow strip is TREE.

9. **Yard or lot.** Ground enclosed by walls, fences or buildings and used as a yard, courtyard, lot or drive, trodden or compacted, is DEV, provided grass does not cover more than half. A hard pale surface with joints, edges or a smooth finish (concrete, tile, paving, plaza, slab, foundation) is DEV. A dark strip between buildings or walls that is paved or trodden is DEV.

10. **Grass or shrub.** Grass or shrub covering more than half the patch is RANGE. This includes garden lawns, park grass, cemetery grave plots with grass, and dry scrub.

11. **Bare soil.** Soil, sand, dust or rock covering more than half the patch, not enclosed (test 9) and not a track (test 7), is BARE. This includes desert and salt-crust ground, and open dry ground with scattered shrubs that cover less than half.

12. **Still undecided.** If no test gives the majority class, and the patch is a mix that you cannot place, code UNSURE.

Vehicles are not a class: code them by the ground they stand on (tests 1 and 7).
