"""Where do AI edits fail? Per AI-edit suspect: was the true work a candidate, did it align, and which grading condition failed."""
import csv, os, sys, collections
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir, os.pardir, os.pardir))  # repository root
os.environ["GATE_CONFIG"] = "config_v2.yaml"
sys.path.insert(0, os.path.join(REPO, "backend"))
from app.gate.settings import settings as s
from app.gate.classify import classify_candidate
R = os.path.join(REPO, "backend/eval/results_gate")
def f(x):
    try: return float(x)
    except: return None
def reasons(r):
    out = []
    p90, med, ch, hp, fl = (f(r[k]) for k in ("residual_p90", "residual_median", "changed_frac", "hp_ncc", "flow_median_px"))
    if None in (p90, fl): return ["no dense metrics"]
    if fl > s.tier1_flow_median_max_px: out.append(f"shift {fl:.2f}>0.35")
    if p90 > s.tier1_residual_p90_max: out.append(f"p90 {p90:.0f}>20")
    if med is not None and med > s.tier1_residual_median_max: out.append(f"median {med:.0f}>4")
    if ch is not None and ch > s.tier1_changed_frac_max: out.append(f"changed {ch:.2f}>0.15")
    if hp is not None and hp < s.tier1_hp_ncc_min: out.append(f"hp {hp:.2f}<0.1")
    return out
for run, rel_filter in [("20261109_final_main", lambda r: r["relation"].startswith("ai_")), ("20261028_magicbrush", lambda r: True)]:
    rows = [r for r in csv.DictReader(open(os.path.join(R, run, "per_candidate.csv"))) if rel_filter(r)]
    files = collections.OrderedDict()
    for r in rows: files.setdefault(r["file"], []).append(r)
    stats = collections.Counter(); why = collections.Counter(); groups = collections.defaultdict(collections.Counter)
    for fn, rs in files.items():
        grp = rs[0]["relation"] if run.endswith("main") else (rs[0]["edit"] or rs[0]["relation"])
        t = [r for r in rs if r["is_true"] == "1"]
        if not t: outcome = "true work not a candidate"
        else:
            r = t[0]
            if r["credible"] != "True":
                outcome = f"not aligned: {r['verify_reason']}"
                why[f"inliers bucket {min(int(f(r['inlier_count']) or 0)//10*10, 100)}"] += 1
            else:
                c = classify_candidate(credible=True, lead_score=0, lead_margin=0, residual_p90=f(r["residual_p90"]), flow_median=f(r["flow_median_px"]),
                                       edge_corr=f(r["edge_corr_fine"]), residual_median=f(r["residual_median"]), changed_frac=f(r["changed_frac"]),
                                       low_information=r["low_information"] == "True", hp_ncc=f(r["hp_ncc"]))
                outcome = "EVIDENCE" if c.grade == "TIER1" else "lead"
                if outcome == "lead":
                    for x in reasons(r): why[x.split(" ")[0] + " fails"] += 1
        groups[grp][outcome.split(":")[0]] += 1
        stats[outcome] += 1
    print("==", run, len(files), "suspects")
    for g, c in groups.items(): print("  ", g, dict(c))
    print("   outcomes:", dict(stats.most_common()))
    print("   failing conditions among leads / unaligned:", dict(why.most_common()))
