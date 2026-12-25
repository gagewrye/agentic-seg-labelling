"""Step 10, cost: tokens and list-price cost per labelling pass and per guideline edit, from Claude Code transcripts.

  python -m pipeline cost -c config.yaml --transcripts <folder of subagent *.jsonl transcripts>

Claude Code stores each subagent's transcript as a .jsonl file (under ~/.claude/projects/<project>/<session>/subagents/
at the time of the test). For every transcript whose first prompt contains cost.match (for example the name of the
labelling folder), the pass is read from the prompt: the labeller suffix (cost.suffix_regex, default: suffix S = `r0a`)
or the output guideline of an edit (cost.edit_regex). The usage the API reported for each model reply is summed, each
reply counted once: fresh input, cache writes (5-minute and 1-hour), cache reads, output.

Prices come from cost.prices (USD per million tokens per model id prefix; a model may have a `long_prompt` tier with a
`threshold`, applied per reply to every token of a reply whose prompt is longer, as Haiku 5.5 was priced on 2026-12-24).
Check the current price list before relying on the result. Writes <output>/cost/tokens.csv and cost_usd.csv."""
import collections
import csv
import json
import re
from pathlib import Path

COLS = ["input", "w5", "w1h", "read", "output"]


def price(prices, model, prompt):
    k = next((k for k in prices if model.startswith(k)), None)
    if k is None:
        return None
    p = prices[k]; lp = p.get("long_prompt")
    return lp if lp and prompt > lp["threshold"] else p


def run(cfg, args):
    c = cfg.get("cost", {}) or {}; match = c.get("match", ""); prices = c.get("prices", {})
    sre = re.compile(c.get("suffix_regex", r"suffix S = `(\w+)`")); ere = re.compile(c.get("edit_regex", r"Output guideline: `[^`]*?([\w.-]+)\.md`"))
    rows = collections.defaultdict(collections.Counter)
    for p in sorted(Path(args.transcripts).glob("*.jsonl")):
        key, seen, use, model = None, set(), collections.Counter(), ""
        for line in open(p, encoding="utf-8"):
            try:
                l = json.loads(line)
            except ValueError:
                continue
            m = l.get("message")
            if not isinstance(m, dict):
                continue
            if key is None and m.get("role") == "user":
                t = json.dumps(m.get("content"))
                if match not in t:
                    break
                s, e = sre.search(t), ere.search(t)
                key = s.group(1) if s else ("edit " + e.group(1) if e else None)
                if key is None:
                    break
            u = m.get("usage")
            if u and m.get("id") not in seen:
                seen.add(m.get("id")); model = m.get("model", model)
                w1h = (u.get("cache_creation") or {}).get("ephemeral_1h_input_tokens", 0)
                one = dict(input=u.get("input_tokens", 0), w5=u.get("cache_creation_input_tokens", 0) - w1h, w1h=w1h,
                           read=u.get("cache_read_input_tokens", 0), output=u.get("output_tokens", 0))
                pr = price(prices, model, sum(one[k] for k in ("input", "w5", "w1h", "read")))
                for k, v in one.items():
                    use[k] += v
                    if pr:
                        use["usd_" + k] += v * pr[k] / 1e6
                use["replies"] += 1
        if key and use:
            r = rows[(key, model)]; r.update(use); r["agents"] += 1
    out = cfg.out / "cost"; out.mkdir(parents=True, exist_ok=True)
    with open(out / "tokens.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["pass", "model", "agents", "input", "cache_write", "cache_read", "output", "total"])
        for (k, mdl), r in sorted(rows.items()):
            w.writerow([k, mdl, r["agents"], r["input"], r["w5"] + r["w1h"], r["read"], r["output"], sum(r[c] for c in COLS)])
    with open(out / "cost_usd.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["pass", "model"] + COLS + ["usd"] + ["usd_" + c for c in COLS])
        for (k, mdl), r in sorted(rows.items()):
            part = [r["usd_" + c] for c in COLS]
            w.writerow([k, mdl] + [r[c] for c in COLS] + [round(sum(part), 2)] + [round(v, 2) for v in part])
    print((out / "tokens.csv").read_text()); print((out / "cost_usd.csv").read_text())
