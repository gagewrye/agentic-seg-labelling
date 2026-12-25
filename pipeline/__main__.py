"""Command line: python -m pipeline <step> -c config.yaml [options]. Steps, in order:

  tiles       cut tiles from the imagery (and the reference, kept apart)
  patches     numbered patches per tile (SAM 2.1 + superpixels [+ SAM 3 objects], or a stand-in segmenter)
  render      labeller pictures and tile files (hints, auto pre-labels)
  batches     batch files, one per labeller subagent
  validate    check one pass of label files                      <suffix>
  agree       agreement and disagreement table of two passes     <S1> <S2>
  gold        optional gold set for the guideline editor          <S1> <S2>
  finalize    final code per patch                               <suffix>
  regularise  paint pixels, straighten buildings and roads
  rasters     label GeoTIFFs (or PNGs)
  score       against the reference, when there is one           <S> [<S> ...]
  residual    what is still wrong, by patch                      <S> [<S> ...]
  cost        tokens and list-price cost from transcripts        --transcripts DIR
Labelling itself is done by Claude Code subagents with the task sheets in prompts/; see ORCHESTRATION.md."""
import argparse
import importlib

from .common import Config

STEPS = dict(tiles="tiles", patches="patches", render="render", batches="batches", validate="validate", agree="agree", gold="gold",
             finalize="finalize", regularise="regularise", rasters="rasters", score="score", residual="score", cost="cost")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m pipeline", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=list(STEPS))
    ap.add_argument("args", nargs="*", help="suffixes, where the step takes them")
    ap.add_argument("-c", "--config", required=True)
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--per", type=int, help="batches: patches per batch")
    ap.add_argument("--n-agents", type=int, help="batches: this many balanced batches instead")
    ap.add_argument("--prefix", help="batches: batch file prefix (default B)")
    ap.add_argument("--batch", help="validate: only the tiles of this batch file (relative to the tiles folder)")
    ap.add_argument("--fix", action="store_true", help="validate: repair text after the JSON object")
    ap.add_argument("--review", help="finalize: suffix of a review pass for unsure patches")
    ap.add_argument("--guideline", help="finalize: guideline version, recorded in the final label files")
    ap.add_argument("--n", type=int, default=8, help="gold: number of tiles")
    ap.add_argument("--mode", default="random", choices=["random", "confused"], help="gold: how to choose")
    ap.add_argument("--name", help="gold: output folder; score / residual: output name")
    ap.add_argument("--tiles-file", help="score / residual: only these tiles (one name per line)")
    ap.add_argument("--reference", help="score / residual: folder of reference crops (default <output>/reference)")
    ap.add_argument("--tag", help="rasters: version note written into the rasters")
    ap.add_argument("--transcripts", help="cost: folder of subagent transcripts (*.jsonl)")
    a = ap.parse_intermixed_args(argv); cfg = Config(a.config)
    a.suffix = a.args[0] if a.args else None
    a.s1, a.s2 = (a.args + [None, None])[:2]
    a.suffixes = a.args
    need = dict(validate=1, finalize=1, agree=2, gold=2, score=1, residual=1)
    if len(a.args) < need.get(a.step, 0):
        ap.error(f"{a.step} needs {need[a.step]} suffix argument(s)")
    if a.step == "cost" and not a.transcripts:
        ap.error("cost needs --transcripts")
    mod = importlib.import_module(f".{STEPS[a.step]}", __package__)
    (mod.residual if a.step == "residual" else mod.run)(cfg, a)


if __name__ == "__main__":
    main()
