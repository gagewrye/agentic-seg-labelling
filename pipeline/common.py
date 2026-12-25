"""Shared helpers: the config, the code list, tile lists and label files."""
import json
from pathlib import Path

import numpy as np

try:
    import yaml
except ImportError:          # JSON configs still work without PyYAML
    yaml = None


class Config(dict):
    """The config as a dict, with its own folder for resolving relative paths."""

    def __init__(self, path):
        path = Path(path)
        text = path.read_text(encoding="utf-8")
        data = json.loads(text) if path.suffix == ".json" or yaml is None else yaml.safe_load(text)
        super().__init__(data)
        self.root = path.parent.resolve()
        codes = data["codes"]
        self.codes = [c["code"] for c in codes]
        self.ignore = set(data.get("ignore_codes", []))          # painted as no label
        self.unsure = set(data.get("unsure_codes", ["UNSURE", "MIX"])) & set(self.codes)   # a reviewer may replace these
        par = data.get("parents") or sorted({c["parent"] for c in codes if c.get("parent")})
        self.parents = [q["name"] if isinstance(q, dict) else q for q in par]            # parent class names, in raster order
        self.parent_colour = {q["name"]: q["colour"] for q in par if isinstance(q, dict) and q.get("colour")}
        self.parent_of = {c["code"]: c.get("parent") for c in codes}
        self.ref_value = {c["reference_value"]: c["code"] for c in codes if c.get("reference_value") is not None}

    def path(self, key, *more):
        """A path from the config, relative to the config file."""
        p = Path(self[key]) if isinstance(key, str) and key in self else Path(key)
        p = p if p.is_absolute() else self.root / p
        return p.joinpath(*more) if more else p

    @property
    def out(self):
        return self.path(self["output"])

    @property
    def tiles_dir(self):
        """The labellers' folder: tile pictures, tile json files, label files, batches, notes. No reference labels."""
        return self.out / "tiles"

    @property
    def ref_dir(self):
        """Reference crops and the tile key. Kept outside the labellers' folder so they cannot open it."""
        return self.out / "reference"

    def get(self, dotted, default=None):
        cur = self
        for k in dotted.split("."):
            if not isinstance(cur, dict) or k not in cur:
                return default
            cur = cur[k]
        return cur

    @property
    def labelled_codes(self):
        """Codes that are painted as a class (not ignore, not unsure)."""
        return [c for c in self.codes if c not in self.ignore]


def tiles(d):
    """Tile names in index order."""
    return [e["tile"] for e in json.loads((Path(d) / "index.json").read_text())]


def tile_meta(d, t):
    return json.loads((Path(d) / f"{t}.json").read_text())


def labels(d, t, s):
    """The labels dict of a label file <tile>_labels_<suffix>.json."""
    return json.loads((Path(d) / f"{t}_labels_{s}.json").read_text())["labels"]


def all_patches(d, t):
    """Every patch of a tile, including the auto pre-labelled ones."""
    return json.loads((Path(d) / f"{t}_all.json").read_text())


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def colour_lut(cfg, codes):
    """RGB per code index, grey for codes without a colour."""
    col = {c["code"]: hex_rgb(c["colour"]) for c in cfg["codes"] if c.get("colour")}
    return np.array([col.get(c, (255, 120, 200)) for c in codes], np.uint8)


def write_csv(path, rows, overwrite=False):
    import csv
    path = Path(path)
    if path.exists() and not overwrite:
        raise SystemExit(f"refusing to overwrite {path} (pass --overwrite)")
    with open(path, "w", newline="") as f:
        csv.writer(f).writerows(rows)
    print(path.read_text())
