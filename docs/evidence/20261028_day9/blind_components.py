"""POST-HOC, exploratory (the blind set is spent for these questions): which part of v2.0.0 causes which effect?

v2.0.0 bundles (a) query tiles (retrieval) and (b) a stricter Tier 1 rule (classification).  Classification is a pure function of the stored
per-candidate measurements, so the exact outcome of 'v2.0.0 retrieval + the v1.3.0 Tier 1 rule' can be recomputed from the stored v2.0.0
blind run with no new run (the candidates, their geometry and dense measurements do not depend on the classification).
Also: are the paired differences between v1.3.0 and v2.0.0 larger than chance (exact sign test on discordant checks)?"""
import json
import os
import sys
from collections import defaultdict

BACKEND = r"C:\Users\Anisha\Desktop\Aayush\24CS051\DigitalAsset\backend"
os.environ.pop("GATE_CONFIG", None)          # default config.yaml = v1.3.0 classification rule
sys.path.insert(0, BACKEND)
from scipy.stats import binomtest  # noqa: E402

from app.gate.classify import classify_candidate  # noqa: E402
from app.gate.settings import config_hash  # noqa: E402
from app.gate.verdict import CLAIM_GRADE  # noqa: E402

assert config_hash.startswith("59d26cfa7b1c"), "this analysis must use the v1.3.0 classification rule"
R = BACKEND + r"\eval\results_gate"
DEG = {"resize_25", "resize_10", "jpeg_q15", "jpeg_q5", "blur_s1", "blur_s2", "noise_s2"}
COL = {"o07_collage_2up", "o08_collage_4grid", "o09_picture_in_pic"}


def load(folder):
    return {r["file"]: r for r in (json.loads(line) for line in open(f"{R}\\{folder}\\runs.jsonl", encoding="utf-8") if line.strip())}


v2, v1 = load("20261112_blind_v2"), load("20261112_blind_v130")


def regrade(rec):
    """Claims of a stored run if its candidates were classified by the v1.3.0 rule."""
    claims = []
    for c in rec["gate"]["candidates"]:
        m = c["metrics"]
        if not m.get("credible"):
            continue  # not credible: no claim under either rule (Tier 3 is shadow)
        res = classify_candidate(True, 0.0, 0.0, m.get("residual_p90"), m.get("flow_median_px"), m.get("edge_corr_fine"),
                                 residual_median=m.get("residual_median"), changed_frac=m.get("changed_frac"),
                                 low_information=bool(m.get("low_information")), hp_ncc=m.get("hp_ncc"))
        if res.active_grade != "NONE":
            claims.append({"work_id": c["work_id"], "grade": CLAIM_GRADE[res.active_grade]})
    return claims


def kind(r):
    if r["relation"] == "platform":
        return "platform"
    if r["relation"] == "unrelated":
        return "same_scene"
    return "collage" if r["edit"] in COL else "edit"


def score(claims, r):
    oid = r.get("original_id", "")
    on_true = [c for c in claims if c["work_id"] == oid]
    return dict(ev=any(c["grade"] == "evidence" for c in on_true), any=bool(on_true),
                wrong=any(c["grade"] == "evidence" and c["work_id"] != oid for c in claims), any_ev=any(c["grade"] == "evidence" for c in claims))


rows = {"v1.3.0 (stored)": {}, "v2.0.0 (stored)": {}, "v2.0.0 retrieval + v1.3.0 Tier 1 rule (recomputed)": {}}
for f, r in v2.items():
    rows["v2.0.0 (stored)"][f] = score(r["gate"]["claims"], r)
    rows["v1.3.0 (stored)"][f] = score(v1[f]["gate"]["claims"], v1[f])
    rows["v2.0.0 retrieval + v1.3.0 Tier 1 rule (recomputed)"][f] = score(regrade(r), r)
# sanity: the recomputation applied to the stored v1.3.0 run must reproduce its stored claims (validates the method)
bad = sum(score(regrade(v1[f]), v1[f]) != rows["v1.3.0 (stored)"][f] for f in v1)
print(f"method check: re-grading the stored v1.3.0 run with the v1.3.0 rule reproduces its claims for {len(v1) - bad} of {len(v1)} checks\n")

groups = defaultdict(list)
for f, r in v2.items():
    groups[kind(r)].append(f)
pos = groups["platform"] + groups["edit"] + groups["collage"]
print("| configuration | single-photo edits (960): evidence | collages (120): evidence / any claim | platform (160): evidence | same-scene (160): false evidence | wrong-work evidence checks (1,240) |")
print("|---|---|---|---|---|---|")
for name, o in rows.items():
    print(f"| {name} | {sum(o[f]['ev'] for f in groups['edit'])} ({100 * sum(o[f]['ev'] for f in groups['edit']) / len(groups['edit']):.1f}%) | "
          f"{sum(o[f]['ev'] for f in groups['collage'])} / {sum(o[f]['any'] for f in groups['collage'])} | {sum(o[f]['ev'] for f in groups['platform'])} | "
          f"{sum(o[f]['any_ev'] for f in groups['same_scene'])} | {sum(o[f]['wrong'] for f in pos)} |")

A, B = rows["v1.3.0 (stored)"], rows["v2.0.0 (stored)"]


def sign(label, fa, fb):
    only_a, only_b = sum(fa(f) and not fb(f) for f in pos), sum(fb(f) and not fa(f) for f in pos)
    p = binomtest(only_a, only_a + only_b, 0.5).pvalue if only_a + only_b else 1.0
    print(f"- {label}: v1.3.0 only {only_a}, v2.0.0 only {only_b}, exact sign test p = {p:.4f}")


print("\nPaired differences v1.3.0 against v2.0.0 on the true-copy checks (discordant checks only):")
sign("wrong-work evidence (checks that have it)", lambda f: A[f]["wrong"], lambda f: B[f]["wrong"])
edits = groups["edit"]
lost = sum(A[f]["ev"] and not B[f]["ev"] for f in edits)
gain = sum(B[f]["ev"] and not A[f]["ev"] for f in edits)
print(f"- single-photo edits: evidence lost by v2.0.0 {lost}, gained {gain} (net {gain - lost} of {len(edits)})")
fixed = sum(A[f]["wrong"] and not B[f]["wrong"] for f in pos)
intro = sum(B[f]["wrong"] and not A[f]["wrong"] for f in pos)
print(f"- trade on the single-photo edits and platform copies: {lost} true proofs became leads to avoid {fixed} wrong-work proofs (and {intro} were introduced): "
      f"break-even if one wrong proof is judged worse than {lost / max(1, fixed - intro):.1f} proofs downgraded to leads")
