"""Routing eval: does the authoring standard (trigger clause + 'Not for' boundaries) make skills easier to pick?

Conditions: v0 = typical one-line descriptions (descriptions_v0.yaml); v1 = lint-compliant descriptions (the SKILL.md files).
Routers: a lexical TF-IDF router (reproducible, no model), and saved Claude routing decisions (preview, see README).
Run from the repo root: python evals/routing/run_eval.py
"""
import json
import math
import pathlib
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from skilllib.core import cosine, load_library, tfidf  # noqa: E402

HERE = ROOT / "evals" / "routing"
REQ = json.load(open(HERE / "requests.json"))


def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def lexical(desc: dict, threshold: float) -> dict:
    names = list(desc)
    out = {}
    for x in REQ:
        vecs = tfidf([desc[n] for n in names] + [x["text"]])
        sims = [cosine(vecs[-1], v) for v in vecs[:-1]]
        best = max(range(len(names)), key=lambda i: sims[i])
        out[x["id"]] = names[best] if sims[best] >= threshold else "none"
    return out


def score(pred: dict) -> dict:
    def acc(rows):
        k = sum(pred.get(x["id"]) == x["gold"] for x in rows); return k, len(rows)
    inscope = [x for x in REQ if x["gold"] != "none"]
    return {"all": acc(REQ), "in_scope": acc(inscope), "tricky": acc([x for x in REQ if x["tricky"]]),
            "none_correct": acc([x for x in REQ if x["gold"] == "none"]),
            "wrong_skill": sum(pred.get(x["id"]) not in (x["gold"], "none") for x in REQ)}


def mcnemar(p1, p2):
    b = sum(p1[x["id"]] == x["gold"] and p2[x["id"]] != x["gold"] for x in REQ)
    c = sum(p1[x["id"]] != x["gold"] and p2[x["id"]] == x["gold"] for x in REQ)
    n = b + c
    p = min(1.0, 2 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n) if n else 1.0
    return b, c, p


if __name__ == "__main__":
    v0 = yaml.safe_load(open(HERE / "descriptions_v0.yaml"))
    v1 = {s.name: s.description for s in load_library(ROOT)}
    runs = {
        "lexical, v0": lexical(v0, 0.10), "lexical, v1": lexical(v1, 0.10),
        "Claude, v0 (preview)": json.load(open(HERE / "preds" / "claude_v0.json")),
        "Claude, v1 (preview)": json.load(open(HERE / "preds" / "claude_v1.json")),
    }
    print("| Router, descriptions | All 60 | 95% CI | In scope (45) | Tricky (30) | Correct 'none' (15) | Wrong skill loaded |")
    print("|---|---|---|---|---|---|---|")
    res = {}
    for k, p in runs.items():
        s = score(p); res[k] = s
        a, n = s["all"]; lo, hi = wilson(a, n)
        print(f"| {k} | {a}/{n} | {lo:.0%} to {hi:.0%} | {s['in_scope'][0]}/45 | {s['tricky'][0]}/{s['tricky'][1]} "
              f"| {s['none_correct'][0]}/15 | {s['wrong_skill']} |")
    for a, b in [("Claude, v0 (preview)", "Claude, v1 (preview)"), ("lexical, v0", "lexical, v1")]:
        x, y, p = mcnemar(runs[b], runs[a])
        print(f"\n{b} vs {a}: v1 right only {x}, v0 right only {y}, exact McNemar p = {p:.3f}")
    print("\nClaude misses with v1 descriptions:")
    for x in REQ:
        g = runs["Claude, v1 (preview)"][x["id"]]
        if g != x["gold"]:
            print(f"- {x['id']} gold={x['gold']} got={g}: {x['text'][:110]}")
    json.dump(res, open(HERE / "results.json", "w"), indent=1)
