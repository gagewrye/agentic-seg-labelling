"""End-to-end smoke test of every non-agent step on a small synthetic GeoTIFF, without SAM, a GPU or a language model.

  python -m pytest tests -q

The scene has grass, a road, buildings, a pond and trees, with an exact reference raster and a canopy-height raster for
the hint and auto-rule path. Patches come from the Felzenszwalb stand-in segmenter (not the SAM path, which needs SAM
weights and a GPU). Two mock labellers give each patch its majority reference class; the second changes 10% of its
answers at random, and one of its files gets a stray bracket so the validator and its fixer are exercised."""
import csv
import json
import sys
from pathlib import Path

import numpy as np
import pytest
import rasterio
from rasterio.transform import from_origin

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline.__main__ import main  # noqa: E402

CODES = ["GRASS", "ROAD", "BUILD", "WATER", "TREE"]
COLOURS = [(120, 170, 70), (110, 110, 115), (200, 60, 50), (40, 80, 170), (30, 90, 40)]


def scene(n=512, seed=0):
    rng = np.random.default_rng(seed); ref = np.ones((n, n), np.uint8)
    ref[230:262, :] = 2                                             # road
    for y, x in ((40, 40), (40, 300), (320, 60), (330, 330), (420, 200)):
        ref[y:y + 50, x:x + 70] = 3                                 # buildings
    yy, xx = np.mgrid[0:n, 0:n]
    ref[(yy - 120) ** 2 + (xx - 180) ** 2 < 45 ** 2] = 4            # pond
    for cy, cx in ((400, 420), (150, 420), (450, 40)):
        ref[(yy - cy) ** 2 + (xx - cx) ** 2 < 30 ** 2] = 5          # trees
    rgb = np.array(COLOURS, np.float32)[ref - 1] + rng.normal(0, 8, (n, n, 3))
    height = np.where(ref == 5, 12.0, np.where(ref == 3, 6.0, 0.3)).astype(np.float32)
    return np.clip(rgb, 0, 255).astype(np.uint8), ref, height


def write_tif(path, arr, dtype):
    arr = arr if arr.ndim == 3 else arr[..., None]
    with rasterio.open(path, "w", driver="GTiff", height=arr.shape[0], width=arr.shape[1], count=arr.shape[2], dtype=dtype,
                       crs="EPSG:32633", transform=from_origin(500000, 4000000, 0.3, 0.3)) as d:
        d.write(np.moveaxis(arr, -1, 0).astype(dtype))


def mock_labels(work, suffix, flip, rng):
    d = work / "tiles"
    for e in json.loads((d / "index.json").read_text()):
        t = e["tile"]; pm = np.load(d / f"{t}_patches.npy"); g = np.load(work / "reference" / f"{t}.npy")
        lab = {}
        for q in json.loads((d / f"{t}.json").read_text())["patches"]:
            code = CODES[np.bincount(g[pm == q["id"]], minlength=6)[1:].argmax()]
            if rng.random() < flip:
                code = CODES[rng.integers(len(CODES))]
            lab[str(q["id"])] = code
        (d / f"{t}_labels_{suffix}.json").write_text(json.dumps(dict(tile=t, labels=lab, notes="")))


@pytest.fixture(scope="module")
def work(tmp_path_factory):
    root = tmp_path_factory.mktemp("smoke"); (root / "img").mkdir(); (root / "ref").mkdir()
    rgb, ref, height = scene()
    write_tif(root / "img" / "scene.tif", rgb, "uint8"); write_tif(root / "ref" / "scene.tif", ref, "uint8"); write_tif(root / "height.tif", height, "float32")
    cfg = dict(name="smoke", imagery=dict(folder="img", pattern="*.tif", bands=[1, 2, 3]), reference=dict(folder="ref"), output="work",
               tiles=dict(size=256, mode="grid", max_nodata=0.01, names="neutral"),
               patches=dict(segmenter="felzenszwalb", felzenszwalb=dict(scale=300, sigma=0.8, min_size=60), min_px=60, max_patches=80, sam3=dict(enabled=False)),
               render=dict(enlarge=2, context="image", context_out=384),
               hints=[dict(name="height_m", path="height.tif", band=1, stat="median")],
               auto_rules=[dict(code="TREE", when=[["height_m", ">=", 10]])],
               batches=dict(patches_per_batch=60),
               codes=[dict(code=c, parent=p, colour="#%02x%02x%02x" % col, reference_value=i + 1)
                      for i, (c, p, col) in enumerate(zip(CODES, ["vegetation", "built", "built", "water", "vegetation"], COLOURS))] + [dict(code="UNSURE")],
               parents=["vegetation", "built", "water"], ignore_codes=["UNSURE"],
               regularise=dict(buildings=["BUILD"], linear=["ROAD"], vehicles=[]),
               cost=dict(match="smoke-test-folder", prices={"claude-test": dict(input=1, w5=1.25, w1h=2, read=0.1, output=5)}))
    (root / "config.json").write_text(json.dumps(cfg)); return root


def run(work, *args):
    main([args[0], "-c", str(work / "config.json"), *args[1:]])


def test_build_steps(work):
    run(work, "tiles"); run(work, "patches"); run(work, "render"); run(work, "batches")
    d = work / "work" / "tiles"; idx = json.loads((d / "index.json").read_text())
    assert len(idx) == 4 and all(e["n_patches"] > 5 for e in idx)
    m = json.loads((d / "T001.json").read_text())
    assert {"id", "x", "y", "area_px", "area_m2", "height_m"} <= set(m["patches"][0])
    assert any(json.loads((d / f"{e['tile']}.json").read_text())["auto"] for e in idx), "the tree auto rule should fire somewhere"
    for s in ("_rgb.png", "_patches.png", "_context.png", "_patches.npy", "_all.json"):
        assert (d / f"T001{s}").exists()
    assert list((d / "batches").glob("B*.txt"))
    assert not (d / "T001.npy").exists(), "reference crops must stay outside the labellers folder"
    assert (work / "work" / "reference" / "T001.npy").exists()


def test_label_steps(work):
    rng = np.random.default_rng(1); w = work / "work"; d = w / "tiles"
    mock_labels(w, "ma", 0.0, rng); mock_labels(w, "mb", 0.1, rng)
    p = d / "T002_labels_mb.json"; p.write_text(p.read_text()[:-1] + "]}")          # stray bracket, as seen in the public test
    with pytest.raises(SystemExit):
        run(work, "validate", "mb")
    run(work, "validate", "mb", "--fix")
    assert (d / "malformed_mb" / "T002_labels_mb.json").exists()
    run(work, "validate", "ma")
    run(work, "agree", "ma", "mb")
    rows = list(csv.reader(open(d / "agree_ma_mb.csv")))
    assert rows[1][0] == "ALL" and 0.8 < float(rows[1][2]) < 1.0
    run(work, "score", "ma", "mb", "ma+mb", "--name", "smoke")
    sc = {r[0]: r for r in csv.reader(open(w / "scores" / "score_smoke.csv"))}
    ceiling, ma = float(sc["patch ceiling (majority true class per patch)"][1]), float(sc["ma"][1])
    assert ma == pytest.approx(ceiling, abs=1e-4), "a labeller that gives every patch its majority class reaches the ceiling"
    run(work, "residual", "ma", "mb", "--name", "smoke")
    run(work, "gold", "ma", "mb", "--n", "2", "--name", "gold_smoke")
    assert len((d / "gold_smoke" / "tiles.txt").read_text().split()) == 2


def test_output_steps(work):
    w = work / "work"; d = w / "tiles"
    run(work, "finalize", "ma", "--guideline", "smoke v1"); run(work, "regularise"); run(work, "rasters", "--tag", "smoke test")
    with rasterio.open(w / "rasters" / "scene_labels.tif") as s:
        a = s.read(1); assert set(np.unique(a)) <= {0, 1, 2, 3} and (a > 0).mean() > 0.9
    with rasterio.open(w / "rasters" / "scene_fine.tif") as s:
        f = s.read(1); _, ref, _ = scene()
        assert (f == ref).mean() > 0.8, "painted codes should match the scene"
    assert json.loads((w / "rasters" / "tiles.geojson").read_text())["features"]


def test_cost(work, tmp_path):
    tr = tmp_path / "transcripts"; tr.mkdir()
    lines = [dict(message=dict(role="user", content="Read TASK.md. F = smoke-test-folder, suffix S = `ma`.")),
             dict(message=dict(role="assistant", id="m1", model="claude-test-1", usage=dict(input_tokens=10, cache_creation_input_tokens=1000, cache_read_input_tokens=5000, output_tokens=200))),
             dict(message=dict(role="assistant", id="m1", model="claude-test-1", usage=dict(input_tokens=10, cache_creation_input_tokens=1000, cache_read_input_tokens=5000, output_tokens=200)))]
    (tr / "agent-1.jsonl").write_text("\n".join(json.dumps(l) for l in lines))
    run(work, "cost", "--transcripts", str(tr))
    r = list(csv.DictReader(open(work / "work" / "cost" / "cost_usd.csv")))
    assert len(r) == 1 and r[0]["pass"] == "ma" and float(r[0]["usd"]) == pytest.approx((10 + 1250 + 500 + 1000) / 1e6, abs=0.01)
