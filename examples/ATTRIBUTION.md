# Attribution of the example imagery and labels

The eight example tiles in `openearthmap/tiles/` and the figures `docs/figures/examples_1.png` and
`docs/figures/examples_2.png` are derived from the OpenEarthMap dataset:

> Junshi Xia, Naoto Yokoya, Bruno Adriano, Clifford Broni-Bediako. OpenEarthMap: A Benchmark Dataset for Global
> High-Resolution Land Cover Mapping. Proceedings of the IEEE/CVF Winter Conference on Applications of Computer Vision
> (WACV), 2023, pp. 6254-6264. Data: Zenodo record 7223446 (https://zenodo.org/records/7223446).

## Licences

OpenEarthMap states that its label data "are provided under the same license as the original RGB images, which varies
with each source dataset", and that labels for regions whose images are in the public domain or carry no stated licence
are licensed CC BY-NC-SA 4.0. The source and licence of each region are listed on the dataset's attribution page
(https://open-earth-map.org/attribution.html, read 2026-12-24).

Only tiles whose region has a single listed source under CC BY 4.0 were used, so that image and reference labels are
both CC BY 4.0. Regions with a CC BY-NC-SA 4.0, CC BY-SA 4.0, DL-DE-BY-2.0, public-domain or unstated licence, and
regions listed with more than one provider of different names, were left out.

| Tile | Region | Source image | Crop (x, y, 512 px) | Imagery provider (as listed by OpenEarthMap) | Licence |
|---|---|---|---|---|---|
| T029 | Melbourne, Australia | melbourne_19.tif | 366, 155 | City of Melbourne, open data | CC BY 4.0 |
| T041 | Baybay, Philippines | baybay_33.tif | 89, 340 | SkyEye, open data | CC BY 4.0 |
| T033 | Mahe, Seychelles | mahe_7.tif | 252, 319 | Global Facility for Disaster Reduction and Recovery, Open Cities AI | CC BY 4.0 |
| T015 | Chiang Mai, Thailand | chiangmai_17.tif | 180, 426 | UR Field Lab Chiang Mai, open data | CC BY 4.0 |
| T040 | Dar es Salaam, Tanzania | daressalaam_3.tif | 85, 474 | Global Facility for Disaster Reduction and Recovery, Open Cities AI | CC BY 4.0 |
| T042 | Western Region, Ghana | western_19.tif | 229, 82 | UMaT YouthMappers, open data | CC BY 4.0 |
| T034 | Christchurch, New Zealand | christchurch_36.tif | 381, 255 | Land Information New Zealand, via the AIRS dataset | CC BY 4.0 |
| T045 | Kagera, Tanzania | kagera_38.tif | 62, 324 | WeRobotics, open data | CC BY 4.0 |

## Changes made

Each tile is a 512 x 512 px crop of the named image (`<tile>_image.png`), with the matching crop of its OpenEarthMap
label raster (`<tile>_reference.png`, values 1-8 as in OpenEarthMap, 0 unlabelled). Added by this project: the patch map
(`<tile>_patches.png`, 16-bit patch numbers made with SAM 2.1, colour superpixels and SAM 3), the tile file given to
labellers (`<tile>.json`), and the label files written by Claude subagents (`<tile>_labels_<pass>.json`). The figures
overlay patch outlines and paint the agent labels and the reference labels in colours of this project.

CC BY 4.0 asks for credit, a link to the licence (https://creativecommons.org/licenses/by/4.0/) and an indication of
changes; this file gives all three. The licence of the rest of this repository has not been chosen yet (see the README).
