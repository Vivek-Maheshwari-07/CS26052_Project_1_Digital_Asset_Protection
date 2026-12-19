"""Tables for the Round 3 unseen-input stress test, from runs.jsonl written by eval.gate_eval.

    python -m eval.stress.analyze_stress eval/results_gate/stress_r3 > ../docs/evaluation/STRESS_TEST_R3_tables.md

Outcome of a check on an edited registered work:
    evidence  an evidence-grade claim on the true work (and no claim on another work)
    lead      a lead-grade claim on the true work
    wrong     any claim (evidence or lead) on a different work          <- the dangerous failure
    miss      no claim at all                                             <- the safe failure
A decoy (held-back same-subject photo, or an edit of one) should get no claim: any claim on it is false.
"""
import json
import os
import sys
from collections import Counter, defaultdict

# Found during the run (pairwise SIFT check of the sources, 670-1,496 homography inliers): these Commons uploads are
# edited versions of ONE photograph, so a claim between them is correct, not a false claim. Reported separately.
SAME_PHOTO = [{"tajmahal_00", "tajmahal_03", "tajmahal_04", "tajmahal_05"}]


def family(work_id):
    for fam in SAME_PHOTO:
        if work_id in fam:
            return fam
    return {work_id}


EXPECT_TXT = {"E": "evidence", "L": "lead or better", "X": "nothing promised"}


def outcome(r):
    claims = r["gate"].get("claims", [])
    true = r.get("original_id")
    others = [c for c in claims if c["work_id"] not in family(true)]
    if others:
        return "wrong", others
    mine = [c for c in claims if c["work_id"] == true] or [c for c in claims if c["work_id"] in family(true)]
    if any(c["grade"] == "evidence" for c in mine):
        return "evidence", mine
    if mine:
        return "lead", mine
    return "miss", []


def main(out_dir):
    runs = [json.loads(l) for l in open(os.path.join(out_dir, "runs.jsonl"), encoding="utf-8")]
    manifest_expect = {}
    import csv
    ds = None
    for r in runs:
        manifest_expect[r["edit"]] = None
    # expectations live in the manifest notes; re-read them from the dataset beside the run
    for cand in ("../dataset_external/stress_set/manifest.csv",):
        if os.path.exists(cand):
            for m in csv.DictReader(open(cand, encoding="utf-8")):
                if m["notes"].startswith("expect="):
                    manifest_expect[m["edit"]] = m["notes"][7:]
    works = [r for r in runs if r["relation"] == "classical"]
    decoys = [r for r in runs if r["relation"] == "hard_negative"]

    print(f"# Stress test tables ({len(works)} edited registered works, {len(decoys)} decoys)\n")
    print("| edit | expected | n | evidence | lead | miss | wrong work | met? | grades seen on true work |")
    print("|---|---|---|---|---|---|---|---|---|")
    totals = Counter()
    by_edit = defaultdict(list)
    for r in works:
        by_edit[r["edit"]].append(r)
    for edit in sorted(by_edit):
        rs = by_edit[edit]
        c = Counter()
        cls = Counter()
        for r in rs:
            o, cl = outcome(r)
            c[o] += 1
            if o in ("evidence", "lead"):
                for x in cl:
                    cls[x["classification"]] += 1
        totals.update(c)
        exp = manifest_expect.get(edit) or "?"
        n = len(rs)
        if exp == "E":
            met = c["evidence"] / n >= 0.8
        elif exp == "L":
            met = (c["evidence"] + c["lead"]) / n >= 0.8
        else:
            met = True
        met = ("yes" if met else "**no**") + (" (wrong-work!)" if c["wrong"] else "")
        cls_s = ", ".join(f"{k} {v}" for k, v in cls.most_common())
        print(f"| {edit} | {exp} | {n} | {c['evidence']} | {c['lead']} | {c['miss']} | {c['wrong']} | {met} | {cls_s} |")
    n = len(works)
    print(f"| **all edits** | | {n} | {totals['evidence']} ({100*totals['evidence']/n:.0f}%) | {totals['lead']} | "
          f"{totals['miss']} | {totals['wrong']} | | |\n")

    print("## Decoys (same subject, never registered): any claim is false\n")
    print("| edit | n | no claim | lead | evidence |")
    print("|---|---|---|---|---|")
    dc = defaultdict(Counter)
    false_rows = []
    for r in decoys:
        stem = r["file"].split("__")[-1].rsplit(".", 1)[0]
        claims = [c for c in r["gate"].get("claims", []) if c["work_id"] not in family(stem)]
        g = "evidence" if any(c["grade"] == "evidence" for c in claims) else ("lead" if claims else "none")
        dc[r["edit"]][g] += 1
        if claims:
            false_rows.append((r["file"], claims))
    tot = Counter()
    for e in sorted(dc):
        tot.update(dc[e])
        print(f"| {e} | {sum(dc[e].values())} | {dc[e]['none']} | {dc[e]['lead']} | {dc[e]['evidence']} |")
    print(f"| **all** | {len(decoys)} | {tot['none']} | {tot['lead']} | {tot['evidence']} |\n")

    print("## Every wrong-work claim and every false decoy claim\n")
    for r in works:
        o, cl = outcome(r)
        if o == "wrong":
            print(f"- `{r['file']}` -> " + ", ".join(f"{c['work_id']} {c['classification']} ({c['grade']})" for c in cl))
    for f, cl in false_rows:
        print(f"- decoy `{f}` -> " + ", ".join(f"{c['work_id']} {c['classification']} ({c['grade']})" for c in cl))

    tt = sorted(r["gate"]["timings"]["total"] for r in runs if r["gate"].get("timings"))
    if tt:
        print(f"\nLatency per check: median {tt[len(tt)//2]:.1f} s, p95 {tt[int(len(tt)*0.95)]:.1f} s, max {tt[-1]:.1f} s "
              f"({len(tt)} checks, CPU laptop).")


if __name__ == "__main__":
    main(sys.argv[1])
