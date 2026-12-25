Version hD1
Revised from the h0a and h0b labeller notes on setA (tiles B0 to B13, 28 notes) and the agreement table setA/agree_h0a_h0b.csv: the unsettled cases were vehicles, unpaved lanes, compacted yards, sparse scrub, tree versus grass, sports pitches, roofs versus paved surfaces, and water.

You get one image tile at a time (512 x 512 px, shown enlarged 3x; 1 original pixel is 0.25 to 0.5 m on the ground, so a tile is roughly 130 to 250 m across). Outlines of numbered patches are drawn on it. For every patch number give one code. Label what the patch mostly is (more than half its area).

Hints in `<tile>.json` per patch: `sam3` ("building" or "vehicle" when an object detector outlined the patch as one, else "none"; it misses some) and `sam3_water_pct` (share of the patch the detector calls water). When a hint and the picture disagree, the picture wins.

## Published class definitions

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

## Rules that decide the hard cases

For each patch, take the tests below in order and stop at the first that applies. Judge the patch by what covers more than half of it.

1. **BUILD.** A roof covers more than half the patch: a roof edge, ridge or flat roof outline with its shadow, whatever its colour (grey, red, blue or white). Fixed built objects such as round water tanks, sheds and satellite dish bases also count as BUILD. A "building" hint is a reason to look for a roof, not a label. A dark shadow strip on the ground beside a wall is not a roof; go on.

2. **WATER.** A single still surface (uniform blue, teal or dark, with no roof outline) covers more than half the patch. This includes the water of a swimming pool; the paving around a pool is DEV. A `sam3_water_pct` hint is a reason to look, not a label.

3. **Vehicles** (a `sam3` "vehicle" hint, or cars visible in the patch). A vehicle is not a class, so code the ground the vehicle sits on. Parking bays, a car-park surface, a yard, or a lane between parking lots with no through traffic: DEV. A carriageway, or a lane between parking lots that carries through traffic: ROAD.

4. **Pitches and courts.** Marked pitch lines, a fenced court, a clay or artificial pitch, or a fenced sand riding arena: DEV. Grass with no markings is not this; go on.

5. **Kerbs, pavements and medians.** A raised kerb, pavement, walkway or median island that is paved: DEV. This applies to the kerb strip even where it touches the road.

6. **Sealed carriageway.** Asphalt or concrete carriageway, with or without lane markings: ROAD.

7. **Unpaved through-track.** An earthen or sandy strip much longer than it is wide, with vehicle tracks in it, or running on past the patch so that it links two other passages: ROAD. A dead-end gap or yard between walls or houses is not a through-track; go on.

8. **Field parcel.** A field inside boundaries (bunds, fences or field edges) that shows furrows, crop rows, an even planted green, or a fenced vegetable bed; or regular tree rows inside a parcel (an orchard): AGRI. Ploughed brown plots and pale, recently worked plots count as AGRI even with no visible crop. A planted bund strip with an even texture is AGRI; a hedgerow whose crowns show is not (go to 9).

9. **Tree canopy.** Individual crowns or a grove, with shadow under them, cover more than half the patch: TREE. This includes palm clusters, verge and street trees, and dark canopy. Leaf-off deciduous crowns count as TREE when they cover more than half; open brown ground between them does not (go on).

10. **Hard or enclosed ground.** Concrete, paving, a flat pale plaza or building foundation, a car-park surface, or compacted earth inside a walled, fenced or building-enclosed yard or courtyard: DEV. A narrow gap between walls or buildings with a hard floor: DEV. Pale salt crust and open desert flats outside any enclosure are not this; go on.

11. **Grass and shrub.** Grass, scrub or bushes with no visible crowns cover more than half the patch, in a park, garden, verge, cemetery plot or open rough ground: RANGE. A dense bushy green with no crown shadow is RANGE, not TREE.

12. **Bare ground.** Sand, dust, salt crust, rock or loose earth with no vegetation covering more than half the patch, outside any enclosure and not a through-track: BARE. Dry ground with sparse shrubs that cover less than half is BARE.

13. **Split patches.** If a patch straddles two codes, code the one that covers more of it. If a sliver at a tile edge is split evenly, code the object at the patch centre by the tests above.

14. **UNSURE.** Only when, after tests 1 to 13, no single code covers more than half the patch. A patch that is hard to split between two codes you can name is not UNSURE; use test 13.
