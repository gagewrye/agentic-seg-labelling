# Labelling task (read fully before starting)

You are labelling aerial image tiles for a land-cover dataset you have not seen before. The work is local file reading
and writing only: do not use the web, do not send anything anywhere, and do not create or modify any file other than your
own output files named below. Do not open any file or folder other than the ones named here; in particular do not read
other labellers' output files (`*_labels_*.json`), score files (any `*.csv` outside `F/examples`) or anything outside the folder F.

Your prompt gives you: a folder F, a batch file, a guideline file G and a suffix S, as absolute paths.

1. Read the guideline G in full. Use only the codes it lists.
1b. Study the worked examples in `F/examples` before labelling anything: 8 other tiles of the same dataset with their true
   labels (the dataset's own hand annotation). For each k from 1 to 8, look at `example_k_answer.png` (left: the tile,
   right: its true labels, colour legend below) and `example_k_patches.png` (the same tile with numbered patch outlines)
   with the Read tool, and read `example_k_codes.csv` (the true code of each numbered patch and the share of the patch it
   covers). Label the way the examples do; where an example and the guideline disagree, follow the example. The examples
   are not tiles of your batch: write no files for them.
2. For each tile T in the batch file (one tile name per line): Read `F/T.json`, then look at ALL THREE pictures with the
   Read tool: `F/T_rgb.png` (plain image), `F/T_patches.png` (numbered patch outlines), `F/T_context.png` (the wider
   image the tile was cut from, tile marked by a white box).
3. Write `F/T_labels_S.json`, exactly in this form:
   `{"tile": "T", "labels": {"1": "TREE", "2": "ROAD"}, "notes": "one line on anything odd"}`
   Every id in `patches` must appear exactly once as a string key.
4. One tile at a time: finish and write a tile's file before starting the next.
5. When done, reply with the number of tiles written and nothing else. Do not write notes, comments or feedback on the
   guideline anywhere; leave the "notes" field of each file as an empty string.
