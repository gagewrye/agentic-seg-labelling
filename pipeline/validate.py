"""Step 5, validate: check the label files of one pass before anything reads them.

  python -m pipeline validate -c config.yaml <suffix> [--batch batches/B3.txt] [--fix]

A label file <tile>_labels_<suffix>.json passes when it is valid JSON with no repeated key, names its own tile, has a
"labels" object that gives every patch listed in <tile>.json exactly one code, gives no id that is neither a patch nor
an auto patch (labellers may override an auto patch), and uses only codes from the config. "notes" must be a string
if present.
--fix repairs only one kind of fault: a stray closing bracket where parsing fails, or text after the object (three
Haiku files of the public test had `"notes": "..."]}`). The repaired object is then checked like any other file, and
the original is moved to <tiles>/malformed_<suffix>/. Labels are never changed by the fixer; anything else is reported
for the labeller to redo.
Prints one line per problem and writes <tiles>/validate_<suffix>.csv. Exit status 1 if any file fails."""
import json
import shutil
import sys

from .common import tiles


def dup_check(pairs):
    keys = [k for k, _ in pairs]
    dup = {k for k in keys if keys.count(k) > 1}
    if dup:
        raise ValueError(f"repeated keys {sorted(dup)}")
    return dict(pairs)


def repair(text):
    """Drop up to two stray closing brackets where parsing fails, then any text after the object; None if that fails."""
    text = text.strip()
    for _ in range(3):
        try:
            return json.JSONDecoder(object_pairs_hook=dup_check).raw_decode(text)[0]
        except json.JSONDecodeError as e:
            if e.pos < len(text) and text[e.pos] in "]}":
                text = text[:e.pos] + text[e.pos + 1:]
            else:
                return None
        except ValueError:
            return None
    return None


def check(cfg, d, t, s, fix):
    p = d / f"{t}_labels_{s}.json"
    if not p.exists():
        return ["missing file"]
    text = p.read_text(encoding="utf-8")
    try:
        lab = json.loads(text, object_pairs_hook=dup_check)
    except ValueError as e:
        lab = repair(text)
        if lab is None:
            return [f"not valid JSON: {e}"]
        if not fix:
            return [f"not valid JSON ({e}); a stray bracket or trailing text, --fix can repair"]
        bad = d / f"malformed_{s}"; bad.mkdir(exist_ok=True); shutil.copy(p, bad / p.name)
        p.write_text(json.dumps(lab), encoding="utf-8"); print(t, "repaired: stray bracket or trailing text removed, original in", bad.name)
    meta = json.loads((d / f"{t}.json").read_text()); prob = []
    if lab.get("tile") != t:
        prob.append(f"tile field is {lab.get('tile')!r}")
    L = lab.get("labels")
    if not isinstance(L, dict):
        return prob + ["no labels object"]
    want = {str(q["id"]) for q in meta["patches"]}; auto = set(meta.get("auto", {}))
    miss = sorted(want - set(L), key=int); extra = sorted(set(L) - want - auto, key=lambda k: (not k.isdigit(), k))
    bad = sorted({c for c in L.values() if c not in cfg.codes}, key=str)
    if miss: prob.append(f"{len(miss)} patches missing: {miss[:10]}")
    if extra: prob.append(f"{len(extra)} unknown ids: {extra[:10]}")
    if bad: prob.append(f"codes not in the code list: {bad}")
    if "notes" in lab and not isinstance(lab["notes"], str): prob.append("notes is not a string")
    return prob


def run(cfg, args):
    d = cfg.tiles_dir; s = args.suffix
    names = (d / args.batch).read_text().split() if args.batch else [t for t in tiles(d) if json.loads((d / f"{t}.json").read_text())["patches"]]
    rows, n_bad = [["tile", "suffix", "ok", "problems"]], 0
    for t in names:
        prob = check(cfg, d, t, s, args.fix)
        n_bad += bool(prob); rows.append([t, s, int(not prob), "; ".join(prob)])
        for q in prob:
            print(f"{t}_labels_{s}.json: {q}")
    import csv
    with open(d / f"validate_{s}.csv", "w", newline="") as f:
        csv.writer(f).writerows(rows)
    print(f"{len(names) - n_bad} of {len(names)} label files pass")
    if n_bad:
        sys.exit(1)
