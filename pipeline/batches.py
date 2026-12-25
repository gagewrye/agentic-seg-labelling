"""Step 4, batches: group tiles into one batch file per labeller subagent.

  python -m pipeline batches -c config.yaml [--per 450] [--n-agents N] [--prefix B]

Default: tiles in index order, a new batch once about --per patches to label are reached (the public test used 450,
about 3-4 tiles a batch; the private production runs about 380, about 6 tiles). With --n-agents, the tiles are instead
spread over that many batches with balanced patch counts. Tiles with nothing to label are left out.
Writes <output>/tiles/batches/<prefix><k>.txt, one tile name per line. Refuses to overwrite a batch file."""
import json

from .common import tiles


def run(cfg, args):
    d = cfg.tiles_dir; b = d / "batches"; b.mkdir(exist_ok=True); pre = args.prefix or "B"
    items = [(t, len(json.loads((d / f"{t}.json").read_text())["patches"])) for t in tiles(d)]
    items = [it for it in items if it[1] > 0]
    if args.n_agents:
        bins = [[] for _ in range(args.n_agents)]; size = [0] * args.n_agents
        for t, n in sorted(items, key=lambda it: (-it[1], it[0])):
            i = size.index(min(size)); bins[i].append(t); size[i] += n
    else:
        per = args.per or cfg.get("batches.patches_per_batch", 450); bins, cur, n = [], [], 0
        for t, k in items:
            cur.append(t); n += k
            if n >= per:
                bins.append(cur); cur, n = [], 0
        if cur:
            bins.append(cur)
    for k, bt in enumerate(bins):
        p = b / f"{pre}{k}.txt"
        if p.exists() and not args.overwrite:
            raise SystemExit(f"refusing to overwrite {p}")
        p.write_text("\n".join(bt))
        print(p.name, len(bt), "tiles", sum(n for t, n in items if t in bt), "patches")
