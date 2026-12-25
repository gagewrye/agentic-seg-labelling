Version sC1
Revised from GUIDE_v0 using round-0 notes and the agreement table of labellers s0a and s0b, plus 8 gold tiles with true labels (the dataset's own annotation).

# Labelling guideline, version sC1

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

The dataset's annotators treat DEV as the general class for ground that people use or have altered, and keep BARE, ROAD,
TREE and BUILD for clear, distinctive cases. Where a patch could be two classes, the rules below decide. Take the rules
in order and stop at the first that applies to the patch.

## A. Patches that are mostly not vegetation

**Rule 1. Is it a field? (AGRI)**
Look at the patch together with its neighbours. If it is one of a mosaic of regular parcels (rectangles or terraces
bounded by bunds, ditches, hedges or tracks), or it shows crop rows, furrows or orchard/tree-crop rows, it is AGRI. Do
this whatever the colour of the ground: brown mud, pale dried paddy, stubble, ploughed soil and dry grass inside a
parcel are all AGRI. Do not call a parcel BARE or RANGE because it is fallow, dry or pale. Tracks between crop rows are
part of the field. Only the weedy strips, ditches and tree lines between parcels are RANGE or TREE.
A small cleared patch inside forest or scrub (a clearing, young plantation rows, a glade) is RANGE, not AGRI, unless it
sits next to farmland.

**Rule 2. Is there a roof? (BUILD)**
BUILD needs a visible roof covering more than half of the patch: a pitched roof with a ridge, sheet-metal or tile
texture, or a flat roof whose edge or parapet is clearly separate from the ground around it and whose surface differs
from that ground. Everything else that looks like a building footprint is DEV: roofless walls and unfinished
shells, foundations, rubble, flat dusty or beige concrete tops that match the colour of the yard or street beside them, walled
courtyards, terraces, slabs, and thin shadow slivers beside a roof. When you are unsure whether a flat top is a roof or
a yard, choose DEV.

**Rule 3. Is it water? (WATER)**
WATER only if clear blue, dark or reflective water covers more than half the patch. A swimming-pool patch that is
mostly pool deck, edge or surrounding paving is DEV. Green, murky or algae-covered pools and garden ponds ringed by
stones or lawn are not WATER unless the open water is more than half the patch.

**Rule 4. Is it a through road? (ROAD)**
ROAD needs a defined strip of carriageway (asphalt, concrete, or a wide well-worn dirt road) with visible edges, in
which the carriageway itself is more than about two thirds of the patch. Patches that mix carriageway with
sidewalks, kerbs, gravel shoulders, verges, parking aprons, driveways or open dirt beside the road go to the larger part,
and when close, DEV. Narrow dirt lanes, paths and footpaths, forest or farm tracks, and tracks that fade into scrub or
grass are not ROAD. Give them DEV if the patch is mostly the worn track, or the surrounding vegetation class if the
track is under half. A track under canopy that hides more than half of it is TREE. A vehicle (car, truck) takes the surface it
stands on: street = ROAD, yard, lot, driveway or verge = DEV.

**Rule 5. Developed ground or bare ground? (DEV vs BARE)**
Ask whether people use or have altered the ground. If any of these is true the patch is DEV: it is inside or beside a
settlement, fence, wall, road, building or plot boundary; it is a yard, courtyard, lot, plaza, open dirt square,
playground, sand arena, sports field or clay court; it is a construction site, quarry spoil, dump, rubble, or levelled
or compacted earth; it is gravel, packed dirt or sand used as a work yard. This holds for brown or pale dirt and
sand, and also for a large open dirt area in a settlement.
BARE is only for natural exposed ground away from such use: an eroded slope or landslide scar, a rock outcrop,
a dune, or a river bar or patch of soil inside natural vegetation, with no edges, tracks or structures. If you are
choosing between DEV and BARE and the ground has any sign of use, choose DEV.

**Rule 6. Soil with plants (RANGE vs BARE vs DEV)**
Ground that has visible plant texture (dry tufts, weeds, sparse bushes, grass between dirt) across more than a third of
the patch is RANGE, even if it looks tan or brown. This applies to slopes, field margins and open ground at the edge
of a settlement. A smooth surface with no plants, and no sign of use, is BARE. A smooth surface with signs of use is DEV
(Rule 5). Mown lawns, grass beside paths and shadowed grass beside buildings are RANGE, not DEV, even when a
narrow footpath crosses them.

## B. Patches that are mostly vegetation

**Rule 7. Tree crowns or low vegetation? (TREE vs RANGE)**
TREE: you can see individual rounded crowns with their own edges, cast shadows or a bumpy canopy surface, or the patch is
part of a continuous woodland canopy. Inside a forest or dense woodland, every vegetated patch is TREE, including
smoother, lighter, shrubby-looking canopy, and gaps in shadow.
RANGE: low vegetation with a flat, smooth or finely speckled texture and no individual crown outlines or crown shadows:
lawns, weeds, tall grass, reeds, low thickets, shrub mosaics, regrowth, scrub, hedges and garden planting between
houses. Darkness alone does not make a patch TREE: shaded lawn and shrubs are still RANGE.
Where a patch is half crowns and half low growth, and neither is clearly larger, choose RANGE. Tall isolated trees,
tree rows and clumps with clear crowns stay TREE.

**Rule 8. Trees over developed ground (TREE vs DEV)**
In house plots, yards and street edges, the ground under and between trees counts as DEV. Choose TREE only if foliage
fills more than half of the patch with a continuous crown surface. A shaded patch of paving, gravel, driveway or yard
floor with a few small crowns on it, or dark shade whose ground you cannot see but which sits among
paved or built surfaces, is DEV.

## C. Ties and leftovers

- Shadow: label the surface the shadow falls on (Rules 1 to 8), not the object that casts it. Black no-data areas are UNSURE.
- Use UNSURE rarely: only when the patch is unreadable (no-data, full black, or blur), not when two classes are close.
- When two rules seem to apply, the earlier rule wins.
