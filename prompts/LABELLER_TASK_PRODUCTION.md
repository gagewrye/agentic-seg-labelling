# Labelling task: production (read fully before starting)

You are labelling image tiles for a segmentation dataset. The work is local file reading and writing only: do not use
the web, do not send anything anywhere, and do not modify or create any file other than your own output files named
below. Do not read other labellers' output files.

Your prompt gives you a batch file and a guideline file G, as absolute paths. The batch file lists one tile per line;
the tiles are in the folder F named in your prompt.

1. Read the guideline G in full. It defines the codes, the hints and the rules. Follow it exactly.
2. For each tile T: Read `F\T.json`, then look at ALL THREE pictures with the Read tool: `F\T_rgb.png` (plain),
   `F\T_patches.png` (numbered outlines), `F\T_context.png` (wider view).
   - `patches` lists the patches you must label (numbers drawn in WHITE), with centres, sizes and hints.
   - `auto` lists patches already labelled by a rule where a model or detector was sure (numbers drawn in CYAN). A tile
     with no `auto` entries has none. Leave them alone, except when the picture shows one is plainly wrong; then add
     it to your labels with the right code.
3. Write `F\T_labels_S.json` (S is given in your prompt), exactly in this form:
   `{"tile": "T", "labels": {"1": "GRASS", "2": "TREE"}, "notes": "one line on anything odd"}`
   Every id in `patches` must appear exactly once as a string key; use only codes from the guideline table. Check the
   number of keys is at least the number of entries in `patches` before writing.
4. One tile at a time: finish and write a tile's file before starting the next. Where patches are small, use the x, y
   centres to find them. Use `UNSURE` only when the picture truly cannot settle it, and `MIX` only when a patch is
   clearly two classes in comparable shares.
5. When done, reply with the number of tiles written and nothing else.
