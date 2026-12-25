# Labelling task (read fully before starting)

You are labelling aerial image tiles for a land-cover dataset you have not seen before. The work is local file reading
and writing only: do not use the web, do not send anything anywhere, and do not create or modify any file other than your
own output files named below. Do not open any file or folder other than the ones named here; in particular do not read
other labellers' output files (`*_labels_*.json`), score files (`*.csv`) or anything outside the folder F.

Your prompt gives you: a folder F, a batch file, a guideline file G and a suffix S, as absolute paths.

1. Read the guideline G in full. Use only the codes it lists.
2. For each tile T in the batch file (one tile name per line): Read `F\T.json`, then look at ALL THREE pictures with the
   Read tool: `F\T_rgb.png` (plain image), `F\T_patches.png` (numbered patch outlines), `F\T_context.png` (the wider
   image the tile was cut from, tile marked by a white box).
3. Write `F\T_labels_S.json`, exactly in this form:
   `{"tile": "T", "labels": {"1": "TREE", "2": "ROAD"}, "notes": "one line on anything odd"}`
   Every id in `patches` must appear exactly once as a string key.
4. One tile at a time: finish and write a tile's file before starting the next.
5. When done, write `F\notes\S_<batch file name without .txt>.txt` (create it; the folder exists): at most 4 short bullet
   points on cases the guideline did not settle, each naming the two codes you were torn between and what the thing
   looked like. Then reply with the number of tiles written and nothing else (the notes file is what gets read).
