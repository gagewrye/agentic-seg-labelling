"""Step 8a, regularise: paint the final labels to pixels and straighten man-made shapes.

  python -m pipeline regularise -c config.yaml

Codes are grouped by the config (regularise.buildings, regularise.linear, regularise.vehicles; any group may be empty):
  buildings  each patch becomes its minimum rotated rectangle when that rectangle matches the patch (IoU 0.8 or more),
             otherwise its outline simplified to straight segments (2.5 px tolerance)
  linear     each connected region (roads, paved strips) is closed (3 px) and its outline, holes included, simplified
             to straight segments (4 px tolerance)
  vehicles   kept exactly as painted, on top
Pixels a shape gave up take the nearest label that is not a building or linear code.
Writes per tile <tile>_fine.npy (code index + 1 as painted, 0 = no patch) and <tile>_fine_reg.npy (after), and
<tiles>/regularise.csv (rectangles, polygons, share of pixels changed). Code indices follow the config's code list."""
import json

import numpy as np
from scipy import ndimage as ndi
from shapely.geometry import Polygon
from skimage import draw, measure, morphology

from .common import tiles, write_csv


def fill(coords, shape):
    m = np.zeros(shape, bool); rr, cc = draw.polygon(coords[:, 0], coords[:, 1], shape); m[rr, cc] = True; return m


def outline(mask, tol):
    """mask -> simplified mask: outer rings filled, holes over 80 px cut out again"""
    pad = np.pad(mask, 1); out = np.zeros(mask.shape, bool); holes = []; rings = []
    for c in measure.find_contours(pad.astype(float), 0.5):
        c = c - 1
        if len(c) < 4:
            continue
        p = measure.approximate_polygon(c, tol)
        if len(p) < 4:
            continue
        area2 = np.sum(c[:-1, 1] * c[1:, 0] - c[1:, 1] * c[:-1, 0]); rings.append((abs(area2), p))
    rings.sort(key=lambda r: -r[0])                 # largest first: a ring inside an already filled area is a hole
    for _, p in rings:
        f = fill(p, mask.shape)
        if not f.any():
            continue
        if out[f].mean() > 0.5: holes.append(p)
        else: out |= f
    for p in holes:
        h = fill(p, mask.shape)
        if h.sum() > 80:
            out &= ~h
    return out


def run(cfg, args):
    d = cfg.tiles_dir; IX = {c: i + 1 for i, c in enumerate(cfg.codes)}; rg = cfg.get("regularise", {}) or {}
    BLD = [IX[c] for c in rg.get("buildings", [])]; LIN = [IX[c] for c in rg.get("linear", [])]; VEH = [IX[c] for c in rg.get("vehicles", [])]
    unsure = IX.get("UNSURE", 0); rows = [["tile", "buildings_to_rectangle", "buildings_to_polygon", "pixels_changed_pct"]]
    for n in tiles(d):
        lab = json.loads((d / f"{n}_labels.json").read_text())["labels"]; pm = np.load(d / f"{n}_patches.npy")
        lut = np.full(int(pm.max()) + 1, unsure, np.uint16); lut[0] = 0
        for k, c in lab.items():
            if int(k) < len(lut):
                lut[int(k)] = IX.get(c, unsure)
        F = lut[pm]; np.save(d / f"{n}_fine.npy", F)
        man = np.isin(F, BLD + LIN)
        _, (iy, ix) = ndi.distance_transform_edt(man, return_indices=True); G = F[iy, ix].copy() if (~man).any() else F.copy()
        for code in LIN:
            cc, k = ndi.label(morphology.binary_closing(F == code, morphology.disk(3)))
            for j in range(1, k + 1):
                m = cc == j
                if m.sum() < 60:
                    G[m & (F == code)] = code; continue
                G[outline(m, 4.0)] = code
        n_rect = n_poly = 0
        for v in np.unique(pm[np.isin(F, BLD)]):
            m = pm == v; code = F[m][0]
            if m.sum() < 30:
                G[m] = code; continue
            c = max(measure.find_contours(np.pad(m, 1).astype(float), 0.5), key=len) - 1
            try:
                r = np.array(Polygon(c).minimum_rotated_rectangle.exterior.coords); rm = fill(r, m.shape)
            except Exception:
                rm = np.zeros_like(m)
            if rm.any() and (rm & m).sum() / (rm | m).sum() >= 0.8: G[rm] = code; n_rect += 1
            else: G[outline(m, 2.5)] = code; n_poly += 1
        for code in VEH:
            G[F == code] = code
        np.save(d / f"{n}_fine_reg.npy", G)
        rows.append([n, n_rect, n_poly, round(100 * float((G != F).mean()), 2)])
    write_csv(d / "regularise.csv", rows, overwrite=True)
