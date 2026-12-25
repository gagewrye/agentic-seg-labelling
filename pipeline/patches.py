"""Step 2, patches: cut every tile into numbered patches that each hold one class.

  python -m pipeline patches -c config.yaml

How (the settings of the public test are the defaults):
1. Class-agnostic masks, largest first (patches.segmenter):
   sam2          SAM 2.1 automatic masks on the tile enlarged 2x (the public test used sam2.1_hiera_large,
                 32 points a side, iou 0.7, stability 0.9, box nms 0.7, no crop layers). Needs a GPU, torch and sam2.
   felzenszwalb  scikit-image Felzenszwalb segments. A stand-in for tests and installs without SAM; not evaluated.
   grid          square blocks. A stand-in for tests only.
2. Pixels no mask covers, and masks over patches.big_share of the tile, are cut into colour superpixels (SLIC on RGB,
   then merged by mean Lab colour); a joined region over patches.recut_share is cut again by coarse superpixels.
3. Every connected piece becomes a patch; slivers at most 3 px thick join a neighbour; patches under patches.min_px join
   a neighbour; then the smallest patches are merged until at most patches.max_patches remain.
4. Objects with clear outlines (SAM 3 text prompts, patches.sam3.objects) are laid on top as their own patches, largest
   first. SAM 3 water masks only give the water hint. Optional; needs sam3.
Writes <tile>_patches.npy (uint16, 0 = no patch) and <tile>_objects.json (object kind per patch, water share per patch)."""
import json

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage import color, graph
from skimage.segmentation import felzenszwalb, slic



def merge_small(pm, min_px, max_n):
    while True:
        ids, cnt = np.unique(pm[pm > 0], return_counts=True)
        small = ids[cnt < min_px]
        if len(small) == 0 and len(ids) <= max_n:
            return pm
        victim = small[0] if len(small) else ids[np.argmin(cnt)]
        m = pm == victim; ring = ndi.binary_dilation(m, iterations=2) & ~m; nb = pm[ring]; nb = nb[nb > 0]
        pm[m] = np.bincount(nb).argmax() if len(nb) else 0
        if len(nb) == 0 and len(ids) <= 1:
            return pm


class Sam:
    """SAM 2.1 masks and SAM 3 text-prompted masks, loaded once."""

    def __init__(self, cfg):
        import torch
        self.torch = torch; self.cfg = cfg; pc = cfg["patches"]; self.gen = self.s3 = None
        if pc.get("segmenter") == "sam2":
            from sam2.build_sam import build_sam2
            from sam2.automatic_mask_generator import SAM2AutomaticMaskGenerator
            s = pc["sam2"]
            sam = build_sam2(s["model_config"], str(cfg.path(s["checkpoint"])), device=s.get("device", "cuda"), apply_postprocessing=False)
            self.gen = SAM2AutomaticMaskGenerator(sam, points_per_side=s.get("points_per_side", 32), points_per_batch=s.get("points_per_batch", 128),
                                                  pred_iou_thresh=s.get("pred_iou_thresh", 0.7), stability_score_thresh=s.get("stability_score_thresh", 0.9),
                                                  box_nms_thresh=s.get("box_nms_thresh", 0.7), min_mask_region_area=0, crop_n_layers=s.get("crop_n_layers", 0))
        if pc.get("sam3", {}).get("enabled"):
            from sam3.model_builder import build_sam3_image_model
            from sam3.model.sam3_image_processor import Sam3Processor
            s = pc["sam3"]
            self.s3 = Sam3Processor(build_sam3_image_model(bpe_path=str(cfg.path(s["bpe"])), checkpoint_path=str(cfg.path(s["checkpoint"])), load_from_HF=False))

    def masks(self, rgb):
        T = rgb.shape[0]; up = Image.fromarray(rgb).resize((2 * T, 2 * T), Image.BICUBIC)
        with self.torch.inference_mode(), self.torch.autocast("cuda", dtype=self.torch.bfloat16):
            ms = self.gen.generate(np.array(up))
        return [m["segmentation"][::2, ::2] for m in sorted(ms, key=lambda m: -m["area"])]

    def objects(self, rgb, enlarge):
        """[(kind, mask)], water mask, from SAM 3 word prompts on the enlarged tile."""
        T = rgb.shape[0]; s = self.cfg["patches"]["sam3"]; up = Image.fromarray(rgb).resize((T * enlarge, T * enlarge), Image.LANCZOS)
        F = self.torch.nn.functional

        def run(st, word):
            o = self.s3.set_text_prompt(state=st, prompt=word)
            return [F.interpolate(m.float()[None], size=(T, T), mode="bilinear")[0, 0].cpu().numpy() > 0.5 for m in o["masks"]]
        with self.torch.inference_mode(), self.torch.autocast("cuda", dtype=self.torch.bfloat16):
            st = self.s3.set_image(up)
            obj = [(kind, m) for kind, words in s.get("objects", {}).items() for w in words for m in run(st, w)]
            wat = np.zeros((T, T), bool)
            for w in s.get("water_words", []):
                for m in run(st, w):
                    wat |= m
        return obj, wat


def stand_in_masks(rgb, kind, pc):
    """Masks from a simple segmenter, largest first: for the smoke test and installs without SAM."""
    if kind == "felzenszwalb":
        f = pc.get("felzenszwalb", {})
        seg = felzenszwalb(rgb, scale=f.get("scale", 200), sigma=f.get("sigma", 0.8), min_size=f.get("min_size", 60))
    elif kind == "grid":
        T = rgb.shape[0]; g = pc.get("grid_px", 64); yy, xx = np.mgrid[0:T, 0:T]; seg = (yy // g) * (T // g + 1) + xx // g
    else:
        raise SystemExit(f"unknown segmenter {kind}")
    ids, cnt = np.unique(seg, return_counts=True)
    return [seg == i for i in ids[np.argsort(-cnt)]]


def patch_map(rgb, masks, obj, pc):
    """The patch map of one tile, from masks (largest first) and objects [(kind, mask)] -> (patch map, {id: kind})."""
    T = rgb.shape[0]; MINPX, MAXP = pc.get("min_px", 60), pc.get("max_patches", 120); sp_ = pc.get("superpixels", {})
    pm = np.zeros((T, T), np.int32); nid = 0
    for seg in masks:
        if seg.sum() < MINPX or seg.mean() > 0.9:
            continue
        nid += 1; pm[seg] = nid
    big_ids = [v for v in np.unique(pm[pm > 0]) if (pm == v).mean() > pc.get("big_share", 0.15)]
    todo = (pm == 0) | np.isin(pm, big_ids)
    sp = slic(rgb, n_segments=sp_.get("n_segments", 110), compactness=sp_.get("compactness", 12), sigma=1, start_label=1)
    sp = graph.cut_threshold(sp, graph.rag_mean_color(color.rgb2lab(rgb), sp), sp_.get("rag_threshold", 4.5)) + 1
    # a joined region over recut_share of the tile is cut again by coarse superpixels, so no patch swallows a mixed area
    spc = slic(rgb, n_segments=sp_.get("coarse_n_segments", 36), compactness=sp_.get("compactness", 12), sigma=1, start_label=1)
    for v in np.unique(sp):
        if (sp == v).mean() > sp_.get("recut_share", 0.10):
            sp = np.where(sp == v, sp.max() + spc, sp)
    pm = np.where(todo, pm.max() + 1 + sp + np.where(pm > 0, pm * (sp.max() + 1), 0), pm)
    new = np.zeros_like(pm); nid = 0
    for v in np.unique(pm):
        cc, n = ndi.label(pm == v)
        for j in range(1, n + 1):
            nid += 1; new[cc == j] = nid
    for v in range(1, nid + 1):
        m = new == v
        if ndi.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1].max() <= 3:
            ring = ndi.binary_dilation(m, iterations=2) & ~m; nb = new[ring]; nb = nb[nb != v]
            if len(nb):
                new[m] = np.bincount(nb).argmax()
    pm = merge_small(new, MINPX, MAXP)
    # objects on top: largest first so small ones (cars) stay; a mask mostly covered by an earlier object is dropped
    objmap = np.zeros((T, T), np.int32); kinds = {}; base = int(pm.max())
    for kind, m in sorted(obj, key=lambda o: -o[1].sum()):
        if m.sum() < 25 or m.mean() > 0.3 or (objmap[m] > 0).mean() > 0.5:
            continue
        base += 1; objmap[m & (objmap == 0)] = base; kinds[base] = kind
    pm = np.where(objmap > 0, objmap, pm)
    # leftovers of cut patches under 25 px go to a neighbour, else stay
    for v in np.unique(pm):
        m = pm == v
        if v not in kinds and m.sum() < 25:
            ring = ndi.binary_dilation(m, iterations=2) & ~m; nb = pm[ring]
            if len(nb):
                pm[m] = np.bincount(nb).argmax()
    ids = np.unique(pm[pm > 0]); lut = np.zeros(pm.max() + 1, np.uint16); lut[ids] = np.arange(1, len(ids) + 1)
    return lut[pm], {int(lut[k]): v for k, v in kinds.items() if lut[k]}


def run(cfg, args):
    d = cfg.tiles_dir; pc = cfg["patches"]; seg = pc.get("segmenter", "sam2"); E = cfg.get("render.enlarge", 3)
    sam = Sam(cfg) if seg == "sam2" or pc.get("sam3", {}).get("enabled") else None
    names = sorted(p.name[:-9] for p in d.glob("*_crop.png"))
    for t in names:
        if (d / f"{t}_patches.npy").exists() and not args.overwrite:
            continue
        rgb = np.asarray(Image.open(d / f"{t}_crop.png").convert("RGB"))
        masks = sam.masks(rgb) if seg == "sam2" else stand_in_masks(rgb, seg, pc)
        obj, wat = sam.objects(rgb, E) if sam is not None and sam.s3 is not None else ([], None)
        pm, kinds = patch_map(rgb, masks, obj, pc)
        np.save(d / f"{t}_patches.npy", pm)
        water = {} if wat is None else {int(v): int(round(100 * float(wat[pm == v].mean()))) for v in range(1, int(pm.max()) + 1)}
        (d / f"{t}_objects.json").write_text(json.dumps(dict(kinds={str(k): v for k, v in kinds.items()}, water_pct={str(k): v for k, v in water.items()})))
        print(t, int(pm.max()), "patches", len(kinds), "objects", flush=True)
