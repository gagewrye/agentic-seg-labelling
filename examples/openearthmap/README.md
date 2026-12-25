# Reproducing the OpenEarthMap test

The public test of the README and `docs/writeup.md`: 47 development tiles and 48 held-out tiles from the OpenEarthMap
validation split, labelled by Claude subagents, scored against the dataset's labels only after all labelling.

## Files here

| File | What it is |
|---|---|
| `select_tiles.py` | draws the tiles: one random 512 px crop of one image per region. Seed 0 gives the development set, seed 1 the held-out set (checked against the test's own tile key: all 47 and 48 crops match) |
| `dev_tiles.csv`, `heldout_tiles.csv` | the output of `select_tiles.py` for seeds 0 and 1: tile name, source image, crop corner |
| `overlap.py` | lists held-out tiles cut from an image that also gave a development tile (10 of 48) |
| `config_dev.yaml`, `config_heldout.yaml` | pipeline configs for the two sets, with the settings of the test |
| `tiles.json`, `tiles/` | eight held-out tiles with a CC BY 4.0 source (see `../ATTRIBUTION.md`): image crop, patch map, reference crop, tile file, and six label passes (`bv0`, `bT2` Opus; `sbv0`, `sboT2` Sonnet; `hbv0`, `hboT2` Haiku; first draft and the Opus arm T guideline) |

The task sheets and every guideline version of the test are in `prompts/openearthmap/`; the result tables in
`results/public_test/`.

## Steps

1. Download `OpenEarthMap.zip` from Zenodo record 7223446 and unzip it so that `data/OpenEarthMap_wo_xBD/` sits at the
   repository root (or change `imagery.folder` and `reference.folder` in both configs). The xBD images are not needed:
   the validation regions used here are all in the zip.
2. Draw the tiles (or use the csv files already here):
   ```
   python examples/openearthmap/select_tiles.py data/OpenEarthMap_wo_xBD examples/openearthmap/dev_tiles.csv 48 0
   python examples/openearthmap/select_tiles.py data/OpenEarthMap_wo_xBD examples/openearthmap/heldout_tiles.csv 48 1
   ```
3. Get the SAM 2.1 large checkpoint (`sam2.1_hiera_large.pt`) and the SAM 3 checkpoint and BPE vocabulary, and point
   `patches.sam2.checkpoint`, `patches.sam3.checkpoint` and `patches.sam3.bpe` at them. A CUDA GPU is needed for these.
4. Build both sets:
   ```
   for c in examples/openearthmap/config_dev.yaml examples/openearthmap/config_heldout.yaml; do
     python -m pipeline tiles -c $c && python -m pipeline patches -c $c && python -m pipeline render -c $c && python -m pipeline batches -c $c
   done
   ```
   `work/dev/tiles/` and `work/heldout/tiles/` are the labellers' folders; the reference crops go to `work/*/reference/`.
   The picture files of the test (`_rgb.png`, `_context.png`) were rebuilt this way from the dataset and came out
   identical, and so did the patch maps of the 48 held-out tiles (same machine and library versions as the test). SAM on
   another GPU or library version may give slightly different patches.
5. Label, following `ORCHESTRATION.md`: round 0 with `prompts/openearthmap/guidelines/GUIDE_v0.md` (passes `r0a`,
   `r0b`), `python -m pipeline agree`, an editor per arm, the next round, and one held-out pass per final guideline.
6. Only when all labelling is done, score:
   ```
   python -m pipeline score -c examples/openearthmap/config_heldout.yaml bv0 bD2 bS2 bT2 --name opus
   python -m pipeline residual -c examples/openearthmap/config_heldout.yaml bv0 bT2 --name opus
   ```
7. Sensitivity check without the held-out tiles that share an image with a development tile:
   ```
   python examples/openearthmap/overlap.py examples/openearthmap/dev_tiles.csv examples/openearthmap/heldout_tiles.csv work/heldout_no_shared.txt
   python -m pipeline score -c examples/openearthmap/config_heldout.yaml bv0 bT2 --tiles-file work/heldout_no_shared.txt --name opus_no_shared
   ```

Expect differences from the published numbers: each cell of the test is one run of stochastic agents, and the
run-to-run spread was not measured. Two Sonnet passes with the same guideline differed by 0.35 and 0.58 points of accuracy (gold-set guidelines).
