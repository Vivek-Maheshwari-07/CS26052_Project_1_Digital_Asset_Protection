"""Sealed blind run: the seven pre-registered expectations and the deploy rule (docs/BLIND_PROTOCOL.md, Addendum A), applied by script.

    python blind_report.py > blind_report.md

Inputs (stored, checksummed): backend/eval/results_gate/20261112_blind_v2 (v2.0.0, 1,400 checks), 20261112_blind_v130 (v1.3.0, the same
checks), 20261112_unrelated2000_v2 (v2.0.0, 2,000 unrelated photographs).  Nothing is tuned here: thresholds are copied from the protocol.
Definitions: true work = the check's original_id; evidence = a claim of grade `evidence` (Tier 1 active); lead = any other claim;
for the same-scene and unrelated checks every claim is false (the query's own registry entry is excluded by the run)."""
import json
import os
import statistics
import sys
from collections import Counter, defaultdict

sys.path.insert(0, r"C:\Users\Anisha\Desktop\Aayush\24CS051\DigitalAsset\backend")
from eval import gate_eval as G  # noqa: E402

R = r"C:\Users\Anisha\Desktop\Aayush\24CS051\DigitalAsset\backend\eval\results_gate"
DEG = {"resize_25", "resize_10", "jpeg_q15", "jpeg_q5", "blur_s1", "blur_s2", "noise_s2"}
STK = {f"s{i:02d}_{n}" for i, n in enumerate(["social_crop", "rot90_jpeg", "mirror_crop_bright", "straighten", "thumb_filter", "small_region",
                                               "gray_crop", "chat_chain", "rot_mirror_resize", "heavy"], 1)}
OVL = {"o01_caption_bar", "o03_watermark_tile", "o04_logo_corner", "o05_border_frame", "o06_stickers", "o10_blur_region", "o11_redaction_box"}
COL = {"o07_collage_2up", "o08_collage_4grid", "o09_picture_in_pic"}


def load(folder):
    out = {}
    for line in open(os.path.join(R, folder, "runs.jsonl"), encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            out[r["file"]] = r
    return out


def group(r):
    rel, e = r["relation"], r["edit"]
    if rel == "platform":
        return "platform"
    if rel == "unrelated":
        return "same_scene"
    return "collage" if e in COL else "degradation" if e in DEG else "stacked" if e in STK else "overlay" if e in OVL else "other"


def outcome(r):
    g = r["gate"]
    oid = r.get("original_id", "")
    true_c = next((c for c in g["candidates"] if c["work_id"] == oid), None) if oid else None
    on_true = [c for c in g["claims"] if c["work_id"] == oid] if oid else []
    other_ev = [c for c in g["claims"] if c["work_id"] != oid and c["grade"] == "evidence"]
    return dict(found=true_c is not None, ev=any(c["grade"] == "evidence" for c in on_true), any=bool(on_true), wrong_ev=len(other_ev),
                any_ev=any(c["grade"] == "evidence" for c in g["claims"]), any_claim=bool(g["claims"]), total=g["timings"]["total"],
                tile=bool(true_c and true_c["metrics"].get("via_tile")))


v2, v1, un = load("20261112_blind_v2"), load("20261112_blind_v130"), load("20261112_unrelated2000_v2")
files = [f for f in v2 if f in v1]
print(f"# Sealed blind run: results against the pre-registered expectations\n\nv2.0.0 (frozen, config hash 105d1444...): {len(v2)} checks, "
      f"{sum('error' in r for r in v2.values())} errors; v1.3.0 reference: {len(v1)} checks, {sum('error' in r for r in v1.values())} errors; "
      f"paired checks: {len(files)}; unrelated photographs (v2.0.0): {len(un)}, {sum('error' in r for r in un.values())} errors.\n")
O2 = {f: outcome(v2[f]) for f in files}
O1 = {f: outcome(v1[f]) for f in files}
G_ = defaultdict(list)
for f in files:
    G_[group(v2[f])].append(f)


def pct(k, n):
    return f"{100 * k / n:.1f}%" if n else "-"


def cp(k, n):
    return 100 * G.cp_upper(k, n)


res = {}
# E1 same-scene
fs = G_["same_scene"]
k2, k1 = sum(O2[f]["any_ev"] for f in fs), sum(O1[f]["any_ev"] for f in fs)
res["E1"] = (k2 / len(fs) <= 0.03 and cp(k2, len(fs)) <= 6.0)
l2, l1 = sum(O2[f]["any_claim"] and not O2[f]["any_ev"] for f in fs), sum(O1[f]["any_claim"] and not O1[f]["any_ev"] for f in fs)
# E2 platform
fp = G_["platform"]
e2v2, e2v1 = sum(O2[f]["ev"] for f in fp), sum(O1[f]["ev"] for f in fp)
a2v2, a2v1 = sum(O2[f]["any"] for f in fp), sum(O1[f]["any"] for f in fp)
res["E2"] = (e2v2 / len(fp) >= 0.9 and e2v1 / len(fp) >= 0.9 and a2v2 == len(fp) and a2v1 == len(fp))
# E3 collage
fc = G_["collage"]
c2, c1 = sum(O2[f]["found"] for f in fc), sum(O1[f]["found"] for f in fc)
res["E3"] = c2 / len(fc) >= 0.7
# E4 single-photo edits (degradation, stacked, overlay)
fe = G_["degradation"] + G_["stacked"] + G_["overlay"]
an2, an1 = sum(O2[f]["any"] for f in fe), sum(O1[f]["any"] for f in fe)
ev2, ev1 = sum(O2[f]["ev"] for f in fe), sum(O1[f]["ev"] for f in fe)
res["E4_any"] = an2 >= an1
res["E4_ev"] = (100 * (ev1 - ev2) / len(fe)) <= 5.0
res["E4"] = res["E4_any"] and res["E4_ev"]
# E5 unrelated 2,000
uf = [r for r in un.values() if "error" not in r]
u_any = sum(bool(r["gate"]["claims"]) for r in uf)
u_ev = sum(any(c["grade"] == "evidence" for c in r["gate"]["claims"]) for r in uf)
res["E5"] = (u_any == 0 and cp(0, len(uf)) <= 0.15) if u_any == 0 else False
# E6 latency
t2 = sorted(O2[f]["total"] for f in files)
t1 = sorted(O1[f]["total"] for f in files)
res["E6"] = statistics.median(t2) < 6.0
# E7 wrong-work evidence on true-copy checks
pos = G_["platform"] + G_["degradation"] + G_["stacked"] + G_["overlay"] + G_["collage"]
w2, w1 = sum(O2[f]["wrong_ev"] > 0 for f in pos), sum(O1[f]["wrong_ev"] > 0 for f in pos)
res["E7"] = w2 <= w1

mark = lambda b: "PASS" if b else "FAIL"  # noqa: E731
print("## 1. The seven pre-registered expectations\n")
print("| # | expectation (from the protocol) | v2.0.0 | v1.3.0 reference | verdict |\n|---|---|---|---|---|")
print(f"| 1 | same-scene leave-one-out ({len(fs)}): false evidence at most 3% and 95% upper bound at most 6% | {k2} ({pct(k2, len(fs))}, upper {cp(k2, len(fs)):.1f}%) | {k1} ({pct(k1, len(fs))}, upper {cp(k1, len(fs)):.1f}%) | **{mark(res['E1'])}** |")
print(f"| 2 | real platform copies ({len(fp)}): evidence at least 90% for both, any claim 100% | evidence {pct(e2v2, len(fp))}, any {pct(a2v2, len(fp))} | evidence {pct(e2v1, len(fp))}, any {pct(a2v1, len(fp))} | **{mark(res['E2'])}** |")
print(f"| 3 | collages ({len(fc)}): original found in at least 70% (v2.0.0) | {pct(c2, len(fc))} ({c2}) | {pct(c1, len(fc))} ({c1}) | **{mark(res['E3'])}** |")
print(f"| 4 | single-photo edits ({len(fe)}): any claim no lower than v1.3.0; evidence within 5 points | any {an2} vs {an1}; evidence {pct(ev2, len(fe))} vs {pct(ev1, len(fe))} | (reference) | **{mark(res['E4'])}** (any claim {mark(res['E4_any'])}, evidence {mark(res['E4_ev'])}) |")
print(f"| 5 | unrelated photographs ({len(uf)}): zero false claims (evidence or lead), upper bound at most 0.15% | {u_any} false claims ({u_ev} evidence), upper {cp(u_any, len(uf)):.2f}% | (v1.3.0, earlier 2,000-photo run: 0) | **{mark(res['E5'])}** |")
print(f"| 6 | latency: v2.0.0 median under 6 s on this CPU laptop | median {statistics.median(t2):.2f} s, p95 {t2[int(0.95 * (len(t2) - 1))]:.2f} s | median {statistics.median(t1):.2f} s, p95 {t1[int(0.95 * (len(t1) - 1))]:.2f} s | **{mark(res['E6'])}** |")
print(f"| 7 | wrong-work evidence on the true-copy checks ({len(pos)}): v2.0.0 not higher than v1.3.0 | {w2} checks | {w1} checks | **{mark(res['E7'])}** |")
deploy = res["E1"] and res["E5"] and res["E7"] and res["E6"] and res["E4_any"]
print(f"\n**Deploy rule (Addendum A): v2.0.0 is deployed only if expectations 1, 5, 6, 7 and the any-claim part of 4 hold: "
      f"E1 {mark(res['E1'])}, E5 {mark(res['E5'])}, E6 {mark(res['E6'])}, E7 {mark(res['E7'])}, E4 any-claim {mark(res['E4_any'])} -> "
      f"{'v2.0.0 IS DEPLOYED' if deploy else 'v1.3.0 STAYS DEPLOYED (v2.0.0 is reported as a documented candidate)'}.** Expectations 2 and 3 are reported either way.\n")

print("## 2. By group (original found / evidence on the true work / any claim / no claim), v1.3.0 -> v2.0.0\n")
print("| group | n | found | evidence | any claim | no claim | wrong-work evidence checks |\n|---|---|---|---|---|---|---|")
for gname in ("platform", "degradation", "stacked", "overlay", "collage"):
    fs_ = G_[gname]
    n = len(fs_)

    def c(key, O):
        return sum(O[f][key] for f in fs_)
    print(f"| {gname} | {n} | {c('found', O1)} -> {c('found', O2)} | {c('ev', O1)} -> {c('ev', O2)} | {c('any', O1)} -> {c('any', O2)} | "
          f"{n - c('any', O1)} -> {n - c('any', O2)} | {sum(O1[f]['wrong_ev'] > 0 for f in fs_)} -> {sum(O2[f]['wrong_ev'] > 0 for f in fs_)} |")
print(f"| same-scene (negatives) | {len(fs)} | false evidence {k1} -> {k2} | any false claim {sum(O1[f]['any_claim'] for f in fs)} -> {sum(O2[f]['any_claim'] for f in fs)} | leads only {l1} -> {l2} | | |")

print("\n## 3. By recipe (evidence on the true work / any claim / original found), v1.3.0 -> v2.0.0\n")
print("| recipe | n | evidence | any claim | found |\n|---|---|---|---|---|")
by = defaultdict(list)
for f in files:
    if v2[f]["relation"] != "unrelated":
        by[v2[f]["edit"]].append(f)
for e, fs_ in sorted(by.items(), key=lambda kv: (group(v2[kv[1][0]]), kv[0])):
    print(f"| {e} | {len(fs_)} | {sum(O1[f]['ev'] for f in fs_)} -> {sum(O2[f]['ev'] for f in fs_)} | {sum(O1[f]['any'] for f in fs_)} -> {sum(O2[f]['any'] for f in fs_)} | "
          f"{sum(O1[f]['found'] for f in fs_)} -> {sum(O2[f]['found'] for f in fs_)} |")

print("\n## 4. Paired transitions on the true-copy checks (the claim on the true work), v1.3.0 -> v2.0.0\n")
tr = Counter(("evidence" if O1[f]["ev"] else "lead" if O1[f]["any"] else "none", "evidence" if O2[f]["ev"] else "lead" if O2[f]["any"] else "none") for f in pos)
print("| v1.3.0 | v2.0.0 | checks |\n|---|---|---|")
for (a, b), n in sorted(tr.items(), key=lambda kv: -kv[1]):
    print(f"| {a} | {b} | {n} |")

print("\n## 5. Same-scene false evidence by phone\n")
dev = defaultdict(lambda: [0, 0, 0])
for f in fs:
    d = v2[f]["file"].split("vis_")[1].split("_")[0]
    dev[d][0] += 1
    dev[d][1] += O1[f]["any_ev"]
    dev[d][2] += O2[f]["any_ev"]
print("| phone | checks | v1.3.0 false evidence | v2.0.0 false evidence |\n|---|---|---|---|")
for d, (n, a, b) in sorted(dev.items()):
    print(f"| {d} | {n} | {a} | {b} |")
tu = sorted(r["gate"]["timings"]["total"] for r in uf)
print(f"\n## 6. Timings\n\nv2.0.0 blind: median {statistics.median(t2):.2f} s, p95 {t2[int(0.95 * (len(t2) - 1))]:.2f} s; v1.3.0 blind: median {statistics.median(t1):.2f} s, "
      f"p95 {t1[int(0.95 * (len(t1) - 1))]:.2f} s; v2.0.0 on the 2,000 unrelated photographs: median {statistics.median(tu):.2f} s, p95 {tu[int(0.95 * (len(tu) - 1))]:.2f} s.")
