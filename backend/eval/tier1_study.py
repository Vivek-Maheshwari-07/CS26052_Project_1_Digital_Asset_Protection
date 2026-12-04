"""Phase 2, step 1 (flaw F1): offline study of the Tier 1 rule on every stored gate result.

    python -m eval.tier1_study --out docs/evidence/20261028_day9/tier1_study.md

The classification is a pure function of metrics that every run already stores (per candidate: residual, flow, changed
fraction, pixel correlation, ...), so rules can be compared on all stored results without re-running any model.

Pool (one row per candidate of every check):
  label TRUE   the candidate is the work the suspect was made from (copies, scripted edits, platform copies, ladder,
               stacked, overlay) -- AI edits and collage checks are left out of the pool
  label FALSE  any other candidate (leave-one-out, siblings, unrelated photographs, and the other candidates of positive checks)
Sources: main dataset final run (1,399 suspects), platform + Copydays, degradation ladder, stacked edits, overlay (without the
three collage recipes), originals leave-one-out, same-scene run on three more phones, distractor leave-one-out, COCO photographs.

Parts: (1) reproduce v1.3.0 from the stored metrics (sanity check), (2) the rule's behaviour per source, (3) a grid of stricter
Tier 1 rules, (4) a check-level dominance rule, (5) grouped cross-validation (groups = source photo, joined with the photos it was
falsely matched to), selection rule fixed in advance: fewest false evidence checks with at most 3 % of the true Tier 1 results lost.
"""
import argparse
import csv
import json
import os
import sys
from collections import Counter, defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_gate")
DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "dataset")

# (folder, source label, treat relation)  positive = true candidate is the original; negative = every candidate is false
SOURCES = [
    ("20261011_final", "main dataset", "mixed"),
    ("20261028_platform", "platform + Copydays", "positive"),
    ("20261029_ladder", "degradation ladder", "positive"),
    ("20261029_stacked", "stacked edits", "positive"),
    ("20261031_overlay", "overlay (no collage)", "positive"),
    ("20261028_platform_loo", "originals leave-one-out", "negative"),
    ("20261101_f1_loo", "same-scene, 3 more phones", "negative"),
    ("20261027_loo", "distractor leave-one-out", "negative"),
    ("20261027_negs", "COCO photographs", "negative"),
]
COLLAGE = {"o07_collage_2up", "o08_collage_4grid", "o09_picture_in_pic"}
POS_REL = {"copy", "classical", "platform"}


def canon_map():
    m = {}
    p = os.path.join(DATA, "work_aliases.csv")
    if os.path.exists(p):
        with open(p, newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                m[r["work_id"]] = r["same_as"]
    return m


def load_pool():
    alias = canon_map()
    canon = lambda w: alias.get(w, w)  # noqa: E731
    rows = []
    for folder, label, mode in SOURCES:
        path = os.path.join(R, folder, "runs.jsonl")
        if not os.path.exists(path):
            print("missing", folder)
            continue
        for line in open(path, encoding="utf-8"):
            if not line.strip():
                continue
            r = json.loads(line)
            if "error" in r or "gate" not in r:
                continue
            rel = r.get("relation", "")
            if rel.startswith("ai_") or r.get("edit") in COLLAGE:
                continue
            positive = mode == "positive" or (mode == "mixed" and rel in POS_REL)
            if mode == "mixed" and not positive and rel not in {"sibling", "unrelated", "hard_negative", "same_template"}:
                continue
            photo = canon(r["original_id"]) if r.get("original_id") else os.path.splitext(os.path.basename(r["file"]))[0]
            for c in r["gate"]["candidates"]:
                m = c["metrics"]
                if not positive and canon(c["work_id"]) == photo:
                    continue  # a genuine duplicate of the suspect (work_aliases.csv): a claim on it is correct
                is_true = bool(positive and canon(c["work_id"]) == photo)
                rows.append(dict(src=label, photo=photo, cand=canon(c["work_id"]), check=f"{folder}:{r['file']}", true=is_true,
                                 positive=positive, edit=r.get("edit", ""), cls=c["classification"], m=m))
    return rows


def get(m, k):
    v = m.get(k)
    return None if v is None else float(v)


# ---- the v1.3.0 rule, as parametrised thresholds (config.yaml) ----
V13 = dict(A_p90=20.0, A_med=4.0, A_chg=0.15, A_hp=0.1, A_flow=3.0, B_p90=45.0, B_med=3.0, B_flow=1.0, B_chg=0.05, B_hp=0.5,
           EDGE_FLAT=None, NOISE=None)  # extra conditions of the candidate rules (None = not applied, as in v1.3.0)


PARAMS = [(F, H, BH, E, N) for F in (0.25, 0.35, 0.5, 1.0) for H in (0.1, 0.5, 0.8) for BH in (0.5, 0.9)
          for E in (None, 0.9, 0.95) for N in (None, 0.1)]


def prm_dict(t):
    return dict(V13, A_flow=t[0], A_hp=t[1], B_hp=t[2], EDGE_FLAT=t[3], NOISE=t[4])


def tier1(m, p):
    if not m.get("credible") or m.get("low_information"):
        return False
    p90, flow, med, chg, hp = get(m, "residual_p90"), get(m, "flow_median_px"), get(m, "residual_median"), get(m, "changed_frac"), get(m, "hp_ncc")
    if p90 is None or flow is None or m.get("edge_corr_fine") is None:
        return False
    a = (p90 <= p["A_p90"] and flow <= p["A_flow"] and (med is None or med <= p["A_med"])
         and (chg is None or chg <= p["A_chg"]) and (hp is None or hp >= p["A_hp"]))
    b = (med is not None and chg is not None and p90 <= p["B_p90"] and med <= p["B_med"] and flow <= p["B_flow"]
         and chg <= p["B_chg"] and (hp is None or hp >= p["B_hp"]))
    ok = a or b
    edge, noise = get(m, "edge_corr_fine"), get(m, "noise_ncc")
    if ok and p.get("EDGE_FLAT") is not None and get(m, "hp_ncc") is None:
        ok = edge is not None and edge >= p["EDGE_FLAT"]  # flat art / transparency: no pixel-correlation measure, so demand structural agreement
    if ok and p.get("NOISE") is not None:
        ok = noise is None or noise >= p["NOISE"]  # applied only where the sensor-noise agreement could be measured
    return ok


def summarise(rows, flags):
    """True Tier 1 results (positive checks whose true candidate is Tier 1) and checks with a false evidence claim."""
    true_ok = Counter()
    true_n = Counter()
    false_checks = defaultdict(set)
    checks = defaultdict(set)
    for r, f in zip(rows, flags):
        checks[r["src"]].add(r["check"])
        if r["true"]:
            true_n[r["src"]] += 1
            true_ok[r["src"]] += bool(f)
        elif f:
            false_checks[r["src"]].add(r["check"])
    return true_ok, true_n, false_checks, checks


def cp_upper(k, n, alpha=0.05):
    from scipy.stats import beta
    return 1.0 if k >= n else float(beta.ppf(1 - alpha, k + 1, n - k)) if n else 1.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = load_pool()
    out = []
    P = out.append
    n_true = sum(r["true"] for r in rows)
    P("# Tier 1 study (Phase 2, step 1)\n")
    P(f"Pool: {len(rows)} candidate rows from {len({r['check'] for r in rows})} checks; {n_true} true candidates, {len(rows) - n_true} false candidates.\n")

    # (1) reproduce v1.3.0
    flags13 = [tier1(r["m"], V13) for r in rows]
    rec = [r["cls"] == "TIER1" for r in rows]
    mism = sum(x != y for x, y in zip(flags13, rec))
    P(f"## 1. Reproduction of v1.3.0 from stored metrics\n\nTier 1 recomputed from the stored metrics against the recorded classification: {mism} mismatches of {len(rows)} candidates.\n")

    # (2) per source
    t_ok, t_n, f_checks, checks = summarise(rows, flags13)
    P("## 2. v1.3.0 per source\n\n| source | checks | true candidates | true Tier 1 | checks with false evidence |\n|---|---|---|---|---|")
    for _, label, _m in SOURCES:
        if label in checks:
            tn = t_n[label]
            P(f"| {label} | {len(checks[label])} | {tn} | {t_ok[label]} ({100 * t_ok[label] / tn:.0f}%) | {len(f_checks[label])} |" if tn
              else f"| {label} | {len(checks[label])} | 0 | - | {len(f_checks[label])} |")
    tot_true = sum(t_ok.values())
    tot_false_checks = sum(len(v) for v in f_checks.values())
    tot_checks = sum(len(v) for v in checks.values())
    P(f"\nAll: {tot_true} true Tier 1 of {sum(t_n.values())}; {tot_false_checks} checks of {tot_checks} with a false evidence claim.\n")
    base_true = tot_true

    # (3) grid of stricter rules (changing route A's flow and hp_ncc limits, and route B's hp limit; the rest as v1.3.0)
    P("## 3. Stricter Tier 1 rules (grid; route A flow limit and pixel-correlation limit, route B pixel-correlation limit)\n")
    P("Each row: true Tier 1 kept (share of the v1.3.0 count), checks with false evidence (all pooled checks), by-source detail below the table for the shortlisted rules.\n")
    grid = []
    for prm in PARAMS:
        flags = [tier1(r["m"], prm_dict(prm)) for r in rows]
        t_ok2, _, f_c2, _ = summarise(rows, flags)
        grid.append((prm, sum(t_ok2.values()), sum(len(v) for v in f_c2.values())))
    P("| flow max | hp min (A) | hp min (B) | edge corr min (flat art only) | noise corr min | true Tier 1 kept | checks with false evidence |\n|---|---|---|---|---|---|---|")
    keep = [g for g in grid if g[1] >= 0.9 * base_true]
    keep.sort(key=lambda g: (g[2], -g[1]))
    for prm, tk, fc in keep[:16]:
        P(f"| {prm[0]} | {prm[1]} | {prm[2]} | {prm[3]} | {prm[4]} | {tk} ({100 * tk / base_true:.1f}%) | {fc} |")
    P("")

    # (4) check-level dominance rule on top of the best simple rule
    # (5) grouped CV
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for r, f in zip(rows, flags13):
        find(r["photo"])
        if f and not r["true"]:
            parent[find(r["photo"])] = find(r["cand"])
    groups = sorted({find(r["photo"]) for r in rows})
    rng = np.random.default_rng(20261102)
    perm = rng.permutation(len(groups))
    fold_of = {groups[i]: k % 5 for k, i in enumerate(perm)}
    fold = np.array([fold_of[find(r["photo"])] for r in rows])
    P(f"## 4. Grouped cross-validation\n\nGroups: {len(groups)} (source photo joined with the photos it was falsely matched to); 5 folds. Selection rule fixed in advance: on the training folds, the grid rule with the fewest checks with false evidence among those keeping at least 97% of the v1.3.0 true Tier 1 count.\n")
    sel_flags = np.zeros(len(rows), bool)
    chosen = []
    cache = {}
    for prm in PARAMS:
        cache[prm] = np.array([tier1(r["m"], prm_dict(prm)) for r in rows])
    f13 = np.array(flags13)
    is_true = np.array([r["true"] for r in rows])
    check_ids = np.array([r["check"] for r in rows])
    for k in range(5):
        tr, te = fold != k, fold == k
        best, best_key = None, None
        base_tr = (f13 & is_true & tr).sum()
        for prm, fl in cache.items():
            kept = (fl & is_true & tr).sum()
            if kept < 0.97 * base_tr:
                continue
            fc = len(set(check_ids[fl & ~is_true & tr]))
            key = (fc, -kept)
            if best_key is None or key < best_key:
                best, best_key = prm, key
        chosen.append(best)
        sel_flags[te] = cache[best][te]
    P("Rules chosen per fold (flow max, hp min A, hp min B, edge corr min on flat art, noise corr min): " + "; ".join(str(c) for c in chosen) + "\n")
    # the rule the same selection picks on ALL the data (this is the candidate for the pipeline; its own numbers are in-sample)
    best_all, key_all = None, None
    for prm, fl in cache.items():
        kept = (fl & is_true).sum()
        if kept < 0.97 * (f13 & is_true).sum():
            continue
        key = (len(set(check_ids[fl & ~is_true])), -kept)
        if key_all is None or key < key_all:
            best_all, key_all = prm, key
    P(f"Rule picked on all the data by the same selection: {best_all} (in-sample: {-key_all[1]} true Tier 1 kept, {key_all[0]} checks with false evidence)\n")
    t_ok3, t_n3, f_c3, checks3 = summarise(rows, list(sel_flags))
    t_ok0, _, f_c0, _ = summarise(rows, flags13)
    P("| | v1.3.0 | cross-validated stricter rule |\n|---|---|---|")
    P(f"| true Tier 1 | {sum(t_ok0.values())} of {sum(t_n3.values())} | {sum(t_ok3.values())} of {sum(t_n3.values())} |")
    f0, f1 = sum(len(v) for v in f_c0.values()), sum(len(v) for v in f_c3.values())
    P(f"| checks with false evidence | {f0} of {tot_checks} | {f1} of {tot_checks} |")
    neg_checks = {s: len(checks[s]) for s in ("originals leave-one-out", "same-scene, 3 more phones") if s in checks}
    for s, n in neg_checks.items():
        P(f"| false evidence, {s} | {len(f_c0[s])} of {n} ({100 * len(f_c0[s]) / n:.1f}%) | {len(f_c3[s])} of {n} ({100 * len(f_c3[s]) / n:.1f}%; 95% upper {100 * cp_upper(len(f_c3[s]), n):.1f}%) |")
    P("\nPer source with the cross-validated rule:\n\n| source | true Tier 1 (v1.3.0) | true Tier 1 (cv rule) | false-evidence checks (v1.3.0) | false-evidence checks (cv rule) |\n|---|---|---|---|---|")
    for _, label, _m in SOURCES:
        if label in checks3:
            P(f"| {label} | {t_ok0[label]} of {t_n3[label]} | {t_ok3[label]} of {t_n3[label]} | {len(f_c0[label])} | {len(f_c3[label])} |")
    open(a.out, "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()

