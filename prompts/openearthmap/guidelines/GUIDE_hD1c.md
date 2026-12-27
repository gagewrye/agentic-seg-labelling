Version hD1c
Revised from labeller notes h0a and h0b on the hard cases they flagged, and the agreement table (by patch, BARE, DEV and RANGE agreed least; RANGE/TREE, BUILD/DEV and DEV/ROAD were the most-split pairs by area).

# Labelling guideline (version hD1c)

You get one image tile at a time (512 x 512 px, shown enlarged 3x; 1 original pixel is 0.25 to 0.5 m on the ground, so a tile is roughly 130 to 250 m across). Outlines of numbered patches are drawn on it. For every patch number give one code.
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

Hints in `<tile>.json` per patch: `sam3` ("building" or "vehicle" when an object detector outlined the patch as one, else "none"; it misses some) and `sam3_water_pct` (share of the patch the detector calls water). When a hint and the picture disagree, the picture wins.

## Rules that decide the hard cases

Take the tests in order and stop at the first that applies. "Covers" means covers more than half the patch.

**Water and pools**

1. A flat, smooth, uniform surface inside a pond, basin, pool or channel, with no crown or roof texture, covers the patch: WATER.
2. Paving, deck or driveway around a pool or pond: DEV.

**Structures**

3. A roof, a tarp-covered structure or a roof edge covers the patch: BUILD. This overrides tree crowns and blue roofs (a blue roof with a roof outline is BUILD, not WATER).
4. Round tanks, satellite dishes or sheds standing inside a yard: BUILD. No listed class fits them; this is the nearest one.
5. A dark shadow strip along a wall, or a pale or grey flat slab, plaza or foundation with no roof showing: DEV.

**Vehicles**

6. The patch is mainly one vehicle (sam3 "vehicle"): code the surface under it, not the vehicle. In a marked bay, car park or yard: DEV. On a carriageway or a lane that carries traffic: ROAD.

**Strips at edges**

7. A raised paved island, kerb or pavement with no lane markings: DEV. A carriageway with lane markings or traffic: ROAD. A row of planted roadside trees with visible crowns: TREE.
8. A thin sliver between a roof and a street: if the patch centre is on the roof side, BUILD; otherwise apply test 7.
9. An unpaved earth track that runs past the patch edges to another road or open ground and carries tyre marks or vehicles: ROAD.
10. A narrow gap between walls or houses, narrower than a vehicle: DEV if grey, hard or paved; BARE if bare earth.

**Fields and planted land**

11. A field with plot edges, furrows or planted rows (ploughed brown plots, orchards, fenced vegetable beds in a grid), or planted vegetation enclosed by a plot boundary or field bund: AGRI, even where bare soil shows between rows. A hedgerow made of visible individual crowns is not a field; apply test 15.
12. Pale, almost white, unfurrowed soil with no plot grid or boundary: BARE.
13. Uniform green with no rows, and not enclosed by a plot boundary: go on to test 16.

**Sports and arenas**

14. A mown green pitch with markings, goals or a clubhouse beside it, or a clay or sand pitch, or a sand equestrian arena: DEV. Lawns and park grass without these are not pitches (see test 16).

**Trees, shrubs and grass**

15. Individual rounded crowns with shadow under them, or leaf-off crowns with visible outlines, cover the patch: TREE. A shadow counts as canopy only if its crown outline is visible.
16. Green cover (grass, shrub, or dark bushy canopy with no visible crown outlines) covers the patch: RANGE. Trees are identified from shape and shadow, so a dark canopy with no visible crowns is not TREE. This includes grave plots, garden lawns and shrub clumps.
17. Brown or sandy ground covers the patch, with scattered green or leafless shrub below half: BARE.

**Bare ground**

18. Natural open ground, sand, dune or rock, loose and uncompacted, with no trodden path or enclosing wall: BARE.
19. Yard, lot or courtyard earth that is trodden, grey or hard-looking, or walled in or built around: DEV (compacted soil).
20. No test above applies and you cannot name the surface that covers more than half the patch: UNSURE.
