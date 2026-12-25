# Labelling task: blind second labeller (read fully before starting)

You are labelling image tiles for a segmentation dataset. The work is local file reading and writing only: do not use
the web, do not send anything anywhere, and do not modify or create any file other than your own output files named
below. Another labeller is doing the same tiles separately: do not read any `_labels_` file, any `.csv` file, any file
in a `notes` or `gold` folder, or any file or folder other than the ones named here.

Your prompt gives you a folder F, a batch file, a guideline file G and a suffix S, as absolute paths.

1. Read the guideline G in full. It defines the codes, the hints and the rules. Follow it exactly: the rules are ordered
   tests, take them in order. Differences for this task: there is **no model prior** (`prior`, `prior_conf` are absent)
   and there are **no auto patches**: every numbered patch is yours to label, whatever colour its number is drawn in.
   Some hints may be absent; then decide from the picture and the other hints.
2. For each tile T in the batch file: Read `F\T.json`, then look at ALL THREE pictures with the Read tool:
   `F\T_rgb.png` (plain), `F\T_patches.png` (numbered outlines), `F\T_context.png` (wider view).
3. Write `F\T_labels_S.json` (S = your suffix), exactly in this form:
   `{"tile": "T", "labels": {"1": "GRASS", "2": "TREE"}, "notes": "one line on anything odd"}`
   Every id in `patches` must appear exactly once as a string key; use only codes from the guideline table. Check the
   number of keys equals the number of entries in `patches` before writing.
4. One tile at a time: finish and write a tile's file before starting the next. Where patches are small, use the x, y
   centres to find them.
5. When done, write `F\notes\S_<batch file name without .txt>.txt`: at most 4 short bullet points on cases the
   guideline's ordered tests did not settle, each naming the rule, the two codes you were torn between and what the
   thing looked like. Then reply with the number of tiles written and nothing else.
