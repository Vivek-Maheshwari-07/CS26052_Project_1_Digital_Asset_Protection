"""Full main-dataset regression (sprint D2): v1.3.0 (20261011_final) against the final candidate config (20261109_final_main), check by check.

Uses the evaluation's own definitions (eval/gate_eval.py: label fixes and aliases, claim_on_true, evidence grades) so the numbers
match the two summaries.  Reports transitions of the claim on the TRUE work for every positive check, per edit, what the lost
evidence turned into, false evidence on negatives, and any check that lost its claim altogether."""
import os
import sys
from collections import Counter, defaultdict

BACKEND = r"C:\Users\Anisha\Desktop\Aayush\24CS051\DigitalAsset\backend"
sys.path.insert(0, BACKEND)
from eval import gate_eval as G  # noqa: E402

ROOT = r"C:\Users\Anisha\Desktop\Aayush\24CS051\DigitalAsset\dataset"
RUNS = BACKEND + r"\eval\results_gate"


def load(folder):
    recs = [r for r in G.load_runs(os.path.join(RUNS, folder)) if "error" not in r]
    overrides, aliases = G.load_label_fixes(ROOT)
    G.apply_label_fixes(recs, overrides, aliases)
    return {r["file"]: r for r in recs}


old, new = load("20261011_final"), load("20261109_final_main")
files = [f for f in old if f in new]
print(f"{len(files)} checks paired (old {len(old)}, new {len(new)})\n")


def grade(rec):
    c = G.claim_on_true(rec)
    return "evidence" if c in G.EVIDENCE else "lead" if c is not None else "none"


pos = [f for f in files if old[f]["relation"] in G.POSITIVE]
tr = Counter((grade(old[f]), grade(new[f])) for f in pos)
print("## Positive checks (copy, classical, platform): the claim on the true work, v1.3.0 -> final\n")
print("| v1.3.0 | final | checks |\n|---|---|---|")
for (a, b), n in sorted(tr.items(), key=lambda kv: -kv[1]):
    print(f"| {a} | {b} | {n} |")
print(f"\nevidence kept: {sum(1 for f in pos if grade(old[f]) == 'evidence' and grade(new[f]) == 'evidence')} of "
      f"{sum(1 for f in pos if grade(old[f]) == 'evidence')} v1.3.0 evidence results; claims on the true work lost altogether: "
      f"{sum(1 for f in pos if grade(old[f]) != 'none' and grade(new[f]) == 'none')}; "
      f"claims gained: {sum(1 for f in pos if grade(old[f]) == 'none' and grade(new[f]) != 'none')}\n")

print("## Evidence (Tier 1/2 claim on the true work) per edit\n")
print("| edit | n | v1.3.0 | final | lost -> lead | lost -> none | gained |\n|---|---|---|---|---|---|---|")
by = defaultdict(list)
for f in pos:
    by[old[f]["edit"] or old[f]["relation"]].append(f)
for e, fs in sorted(by.items(), key=lambda kv: sum(grade(new[f]) == "evidence" for f in kv[1]) - sum(grade(old[f]) == "evidence" for f in kv[1])):
    n0 = sum(grade(old[f]) == "evidence" for f in fs)
    n1 = sum(grade(new[f]) == "evidence" for f in fs)
    l_lead = sum(grade(old[f]) == "evidence" and grade(new[f]) == "lead" for f in fs)
    l_none = sum(grade(old[f]) == "evidence" and grade(new[f]) == "none" for f in fs)
    gain = sum(grade(old[f]) != "evidence" and grade(new[f]) == "evidence" for f in fs)
    print(f"| {e} | {len(fs)} | {n0} | {n1} | {l_lead} | {l_none} | {gain} |")

print("\n## What the lost evidence turned into (the true work's classification in the final run)\n")
lost = [f for f in pos if grade(old[f]) == "evidence" and grade(new[f]) != "evidence"]
print(dict(Counter((G.true_cand(new[f]) or {}).get("classification", "not retrieved") for f in lost)))

print("\n## Negatives: false evidence and leads (siblings, unrelated, other negatives)\n")
print("| relation | n | false evidence v1.3.0 | false evidence final | any lead v1.3.0 | any lead final |\n|---|---|---|---|---|---|")
for rel in ("sibling", "unrelated", "hard_negative", "same_template"):
    fs = [f for f in files if old[f]["relation"] == rel]
    if not fs:
        continue
    print(f"| {rel} | {len(fs)} | {sum(bool(G.evidence_claims(old[f])) for f in fs)} | {sum(bool(G.evidence_claims(new[f])) for f in fs)} | "
          f"{sum(bool(G.claims(old[f])) for f in fs)} | {sum(bool(G.claims(new[f])) for f in fs)} |")

wrong0 = sum(1 for f in pos if any(c["grade"] == "evidence" and c["work_id"] != old[f].get("original_id") for c in old[f]["gate"]["claims"]))
wrong1 = sum(1 for f in pos if any(c["grade"] == "evidence" and c["work_id"] != new[f].get("original_id") for c in new[f]["gate"]["claims"]))
print(f"\nPositive checks with evidence on ANOTHER work (wrong-work evidence): v1.3.0 {wrong0} -> final {wrong1}")
