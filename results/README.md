# results/

Aggregate tables behind every number in the README and the write-up. No imagery, no label files.

## public_test/: OpenEarthMap, 47 development tiles (set A) and 48 held-out tiles (set B)

Label-pass names: the first letter or two give the labeller model and set (`r` Opus on set A, `b` Opus on set B, `s`/`sb`
Sonnet, `h`/`hb` Haiku); then the guideline (`0` or `v0` first draft; `1D`, `2T`, ... round and arm; `o` = an Opus
guideline used by another model, or an Opus editor for Haiku labellers: `h1oD`, `hboD1`; `G1` random gold set, `C1`
mistake-driven gold set); a trailing `a` or `b` is the first or second labeller of a pair.

| File | What it is | Written by |
|---|---|---|
| `scores/setA_gt_scores_{opus,sonnet,haiku}.csv` | development tiles: pixel accuracy, mean IoU, IoU per class for every pass; the patch ceiling; `X where X and Y agree` / `X where they differ` split by whether the pair agreed | `python -m pipeline score` (the test's `rounds.py gt`) |
| `scores/setB_gt_scores_{opus,sonnet,haiku}.csv` | held-out tiles, one pass per final guideline | same |
| `scores/setB_gt_scores_sonnet_gold.csv`, `..._gold_confused.csv` | held-out tiles, Sonnet with the random and the mistake-driven gold-set guidelines (two passes each) | same |
| `scores/setB_residual_sonnet.csv` | held-out tiles: share of labelled area in patches given a code other than their majority reference class, clear (60%+ one class) and mixed patches, and the largest (reference -> given) groups | `python -m pipeline residual` (the test's `residual.py`) |
| `scores/setB_scores_no_shared_image.csv` | held-out scores again on the 38 held-out tiles that share no source image with a development tile (list in `setB_tiles_no_shared_image.txt`) | `python -m pipeline score --tiles-file`, run when this repository was prepared; not in the original test report |
| `agreement_dev/agree_<S1>_<S2>.csv` | development tiles: two passes give the same code, by patch and by area, per code; then the 15 most frequent disagreeing pairs. Pairs from one round are the two blind labellers; pairs across rounds (`r0a_r2Da`) measure drift | `python -m pipeline agree` (the test's `rounds.py agree`) |
| `agreement_heldout/agree_<S1>_<S2>.csv` | held-out tiles, the two passes of each gold-set guideline | same |
| `cost/tokens.csv` | tokens per labelling pass and per guideline edit: subagents, fresh input, cache writes, cache reads, output | `python -m pipeline cost` (the test's `cost.py`) |
| `cost/cost_usd.csv` | the same tokens at API list prices read on 2026-12-24, in USD, split by token type. The test ran on a subscription; this is what the tokens would cost on the API | `python -m pipeline cost` (the test's `cost_usd.py`) |

The pipeline commands reproduce every file above byte for byte from the test's label files (checked while preparing
this repository: 8 score files, the residual file, 29 agreement files, both cost files, and both gold-set tile draws).

## case_study/: private 0.3 m coastal aerial mosaics (aggregates only)

The imagery and labels belong to a partner and are not public. These tables were copied from the project's aggregate
outputs with site names removed. Codes and parent classes are those of that dataset's guideline.

| File | What it is |
|---|---|
| `blind_agreement_by_guideline.csv` | two blind Opus labellers on fresh tiles for guideline versions 4.0, 4.1 (reproducibility tests, 24 tiles each, with version 3.3 on the same tiles) and for the 4.1 calibration and 4.2 validation rounds; same code and same parent class, by patch and by area. The area measure differs between the two kinds of test and is named in the last column |
| `code_agreement_v42.csv` | per code and confused pairs for guideline 4.2 on 24 tiles not used before |
| `blind_relabel_v33_parent.csv` | an earlier blind relabel (guideline 3.3, model prior and auto pre-labels hidden): same parent class per class, with Wilson 95% intervals, on test tiles of one site and audit tiles of three others |
| `production_v42.csv` | the production run with guideline 4.2: sites, tiles, patches, auto pre-labels, overrides, missing and unsure patches, labelled area; class shares of the labelled area |
| `production_vs_blind.csv` | production labeller (saw the model prior and the auto pre-labels) against two blind labellers on the 48 tiles they share |
| `v42_vs_v33.csv` | guideline 4.2 run against the earlier 3.3 run on the same tiles and patches: same class overall, class shares, classes kept |

Numbers in the write-up that are not in these files (downstream model scores, the drone-imagery transfer runs, auto
pre-label spot-checks) are taken from the project log and are marked as such.
