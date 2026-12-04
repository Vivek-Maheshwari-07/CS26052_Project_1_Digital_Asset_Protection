"""POST-HOC, descriptive (written after the verdict; it cannot change it): the same-scene false-evidence claims of the sealed blind run.

Lists every false evidence claim of v2.0.0 and v1.3.0 on the 160 same-scene checks with the gate's own measurements, next to the
development-phase picture (false claims had median motion 1.35 px, pixel correlation 0.54; true Tier 1 claims 0.04 px and 0.98)."""
import json
import os

R = r"C:\Users\Anisha\Desktop\Aayush\24CS051\DigitalAsset\backend\eval\results_gate"
keys = ["inlier_count", "inlier_coverage_q", "hp_ncc", "flow_median_px", "residual_median", "noise_ncc", "dino_sim", "edge_corr_fine"]


def rows(folder):
    out = []
    for line in open(os.path.join(R, folder, "runs.jsonl"), encoding="utf-8"):
        r = json.loads(line)
        if r["relation"] != "unrelated":
            continue
        cand = {c["work_id"]: c for c in r["gate"]["candidates"]}
        for c in r["gate"]["claims"]:
            if c["grade"] == "evidence":
                m = cand[c["work_id"]]["metrics"]
                out.append((r["file"].split("/")[-1].replace(".jpg", ""), c["work_id"], c["classification"], {k: m.get(k) for k in keys}))
    return out


for name, folder in (("v2.0.0", "20261112_blind_v2"), ("v1.3.0", "20261112_blind_v130")):
    rs = rows(folder)
    print(f"\n{name}: {len(rs)} false evidence claims on {len({r[0] for r in rs})} checks")
    print("| query | claimed | class | inliers | coverage | hp_ncc | flow px | residual med | noise_ncc | dino | edge |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for q, w, cl, m in rs:
        f = lambda v, d=2: "-" if v is None else f"{v:.{d}f}"  # noqa: E731
        print(f"| {q} | {w} | {cl} | {m['inlier_count']} | {f(m['inlier_coverage_q'])} | {f(m['hp_ncc'])} | {f(m['flow_median_px'])} | {f(m['residual_median'], 1)} | {f(m['noise_ncc'])} | {f(m['dino_sim'])} | {f(m['edge_corr_fine'])} |")
