"""Head-to-head comparison of open fingerprint baselines with the verification gate, on the gate's own dataset.

    python -m eval.baselines_eval --dataset ../dataset --out eval/results_baselines/<run>
    python -m eval.baselines_eval --dataset ../dataset --out <run> --evaluate-only      # recompute tables from the cached descriptors
    python -m eval.baselines_eval --dataset ../dataset --out <run> --limit 40            # quick smoke test on a few images

Methods (all computed on the normalised image: EXIF applied, RGB, transparency on white; no border trimming):
    phash   64-bit DCT hash (imagehash)                     similarity = 1 - hamming / 64
    pdq     Meta PDQ, 256-bit (pdqhash binding)             similarity = 1 - hamming / 256
    clip    OpenCLIP ViT-B/32 (the app's retrieval model)   cosine
    dino    DINOv2-small whole-image CLS vector             cosine
    sscd    Meta SSCD disc_mixup (ResNet50, 512-d)          cosine   (needs backend/models/sscd_disc_mixup.torchscript.pt)

Every query is described in three views (as-is, mirrored, flipped). "plain" uses the as-is view only (how these tools are
normally used); "orient3" takes the best of the three views (the freedom the gate's retrieval has).

Gallery = the same registry the gate evaluation uses. Positives: copy, classical, platform (true work = original_id, aliases
folded). AI edits are reported separately. Negatives: siblings (same scene, different photo), unrelated images, and
leave-one-out distractors (each distractor queried against the gallery without itself; queries that have a near-duplicate in the
gallery, which the app itself would refuse, or an alias are left out).

Optional extra negatives (--negatives-dir): a folder with its own manifest.csv of unrelated images (see make_negatives.py).
They are a HELD-OUT test: thresholds are set from the other negatives only, and the report gives the false-positive rate of those
fixed thresholds on the extra images. (Pooling a large set of easy negatives into the threshold would lower the 1% threshold and
inflate every detection rate, so it is deliberately not done.) Queries with a near-duplicate in the gallery (pHash >= 0.9 and
CLIP >= 0.95, the app's own duplicate rule) are left out.

Detection rule per query: score = best similarity over the gallery. A positive counts as detected at a threshold only if the best
match is the true work AND its score exceeds the threshold ("correct detection"). Thresholds come from the negatives' scores.
"""
import argparse
import csv
import json
import os
import pickle
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from eval import gate_eval as G  # noqa: E402

ALL_METHODS = ["phash", "pdq", "clip", "dino", "sscd"]
HASH_BITS = {"phash": 64, "pdq": 256}
VIEWS = ("", "h", "v")
MAX_SIDE = 1024
CORE = G.POSITIVE            # copy, classical, platform
AI = G.AI_EDIT | G.AI_HEAVY
SSCD_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models", "sscd_disc_mixup.torchscript.pt")


# ----------------------------------------------------------------------------- descriptors

def _cap(arr, long_side=2048):
    """PDQ works on a 64 x 64 reduction; very large inputs only cost memory (an 8,334 px image needs 0.5 GB), so reduce them first."""
    h, w = arr.shape[:2]
    if max(h, w) <= long_side:
        return arr
    import cv2
    s = long_side / max(h, w)
    return cv2.resize(arr, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)


class Extractor:
    def __init__(self, methods):
        self.methods = methods
        self.sscd = None
        if "sscd" in methods:
            import torch
            from torchvision import transforms
            self.torch = torch
            self.sscd = torch.jit.load(SSCD_PATH, map_location="cpu").eval()
            self.sscd_tf = transforms.Compose([transforms.Resize(288), transforms.ToTensor(),
                                               transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])])

    def __call__(self, path):
        from app import ingestion
        from app.gate.verify import apply_flip
        img = ingestion.normalize(open(path, "rb").read())
        # Every method works on a copy of at most 1,024 px on the long side. All five reduce the image much further
        # themselves (32 to 288 px), so this only saves decoding and resizing time on very large files.
        img.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
        views = [apply_flip(img, m) for m in VIEWS]
        out = {}
        if "phash" in self.methods:
            import imagehash
            out["phash"] = np.stack([imagehash.phash(v).hash.flatten().astype(np.uint8) for v in views])
        if "pdq" in self.methods:
            import pdqhash
            out["pdq"] = np.stack([pdqhash.compute(_cap(np.asarray(v)))[0].astype(np.uint8) for v in views])
        if "clip" in self.methods:
            from app.fingerprint.embedding import compute_embeddings
            out["clip"] = compute_embeddings(views).astype(np.float32)
        if "dino" in self.methods:
            from app.gate.retrieve import embed_dino_batch
            out["dino"] = embed_dino_batch(views).astype(np.float32)
        if "sscd" in self.methods:
            with self.torch.no_grad():
                vecs = self.sscd(self.torch.stack([self.sscd_tf(v) for v in views])).numpy().astype(np.float32)
            out["sscd"] = vecs / np.linalg.norm(vecs, axis=1, keepdims=True)
        return out


def extract_stage(name, items, methods, cache_dir, limit=None):
    """Descriptors for [(key, path)] with a checkpoint every 100 images. Returns {method: array (N, views, dim)}."""
    ck = os.path.join(cache_dir, f"{name}.pkl")
    state = {"keys": [], "arrays": defaultdict(list)}
    if os.path.exists(ck):
        state = pickle.load(open(ck, "rb"))
        state["arrays"] = defaultdict(list, state["arrays"])
        print(f"  {name}: resuming from {len(state['keys'])} of {len(items)} images", flush=True)
    todo = items[:limit] if limit else items
    done = set(state["keys"])
    ex = None
    t0, n0 = time.time(), len(state["keys"])
    for i, (key, path) in enumerate(todo, 1):
        if key in done:
            continue
        ex = ex or Extractor(methods)
        try:
            d = ex(path)
        except Exception as e:  # one unreadable image must not stop a long run
            print(f"  ! {name}: skipping {key}: {type(e).__name__}: {e}", flush=True)
            continue
        for m in methods:
            state["arrays"][m].append(d[m])
        state["keys"].append(key)
        if len(state["keys"]) % 100 == 0:
            pickle.dump({"keys": state["keys"], "arrays": dict(state["arrays"])}, open(ck, "wb"))
            rate = (time.time() - t0) / max(1, len(state["keys"]) - n0)
            print(f"  {name}: {len(state['keys'])}/{len(todo)}  ({rate:.1f}s/image, eta {rate * (len(todo) - len(state['keys'])) / 60:.1f} min)", flush=True)
    pickle.dump({"keys": state["keys"], "arrays": dict(state["arrays"])}, open(ck, "wb"))
    return state["keys"], {m: np.stack(v) for m, v in state["arrays"].items() if v}


# ----------------------------------------------------------------------------- similarity

def similarity(method, Q, Gm):
    """Q (n, views, d), Gm (m, d) -> (n, views, m) similarities."""
    if method in HASH_BITS:
        bits = HASH_BITS[method]
        out = np.empty((Q.shape[0], Q.shape[1], Gm.shape[0]), np.float32)
        for v in range(Q.shape[1]):
            for a in range(0, Q.shape[0], 40):
                blk = Q[a:a + 40, v]
                out[a:a + 40, v] = 1.0 - (blk[:, None, :] != Gm[None, :, :]).sum(axis=2) / bits
        return out
    return np.einsum("nvd,md->nvm", Q, Gm)


def view_reduce(S, tta):
    return S[:, 0, :] if tta == "plain" else S.max(axis=1)


# ----------------------------------------------------------------------------- metrics

def thr_for_fpr(neg, fpr):
    """Smallest threshold t with mean(neg > t) <= fpr (ties make the achieved FPR lower, never higher)."""
    s = np.sort(neg)[::-1]
    k = int(np.floor(fpr * len(s)))
    return -np.inf if k >= len(s) else float(s[k])


def tpr_correct(pos_score, pos_ok, thr):
    return float(((pos_score > thr) & pos_ok).mean()) if len(pos_score) and not np.isnan(thr) else float("nan")


def micro_ap(scores, is_tp, n_pos):
    """ISC-style micro average precision: queries ranked by top-1 score, a hit counts only if the top-1 match is the true work."""
    order = np.argsort(-scores, kind="stable")
    tp = np.asarray(is_tp, bool)[order]
    if not tp.any():
        return 0.0
    precision = np.cumsum(tp) / (np.arange(len(tp)) + 1)
    return float(precision[tp].sum() / n_pos)


def auc_score_only(pos, neg):
    """P(positive score > negative score), ties count half (Mann-Whitney)."""
    allv = np.concatenate([pos, neg])
    ranks = allv.argsort(kind="mergesort").argsort().astype(float)
    # average ranks for ties
    _, inv, cnt = np.unique(allv, return_inverse=True, return_counts=True)
    sums = np.bincount(inv, weights=ranks)
    avg = (sums / cnt)[inv]
    r_pos = avg[:len(pos)].sum()
    return float((r_pos - len(pos) * (len(pos) - 1) / 2) / (len(pos) * len(neg)))


def roc_curve(pos_score, pos_ok, neg):
    thr = np.unique(np.concatenate([neg, [-np.inf]]))[::-1]
    fpr = np.array([(neg > t).mean() for t in thr])
    tpr = np.array([((pos_score > t) & pos_ok).mean() for t in thr])
    return fpr, tpr


# ----------------------------------------------------------------------------- main evaluation

def load_rows(root):
    rows = G.load_manifest(root)
    overrides, aliases = G.load_label_fixes(root)
    for r in rows:
        o = overrides.get(r["file"])
        if o:
            r["relation"], r["original_id"] = o["relation"], o.get("original_id", "")
    return rows, aliases


def evaluate(args, gids, gal, sus_keys, sus, rows, aliases, negs=None):
    methods = [m for m in args.methods if m in gal and m in sus]
    canon = lambda w: aliases.get(w, w)  # noqa: E731
    g_canon = np.array([canon(g) for g in gids])
    by_file = {r["file"]: r for r in rows}
    srows = [by_file[k] for k in sus_keys]
    n_s = len(srows)
    # leave-one-out suspects (manifest column `exclude_id`, used by the same-scene tests): the photo's own registry entry must not match itself
    gidx = {g: i for i, g in enumerate(gids)}
    excl = [(i, gidx[r["exclude_id"]]) for i, r in enumerate(srows) if r.get("exclude_id") and r["exclude_id"] in gidx]
    rel = np.array([r["relation"] for r in srows])
    true_c = np.array([canon(r["original_id"]) if r["original_id"] else "" for r in srows])
    is_core = np.isin(rel, list(CORE))
    is_sib, is_unrel = rel == "sibling", rel == "unrelated"
    dist_idx = np.array([i for i, g in enumerate(gids) if g.startswith("dist_")], int)

    # leave-one-out negative queries: drop those with an alias or a near-duplicate (as the app itself would refuse) in the gallery
    keep_loo = np.ones(len(dist_idx), bool)
    alias_ids = set(aliases) | set(aliases.values())
    for j, gi in enumerate(dist_idx):
        if gids[gi] in alias_ids:
            keep_loo[j] = False
    if "phash" in gal and "clip" in gal:
        Sp = similarity("phash", gal["phash"][dist_idx][:, :1], gal["phash"][:, 0])[:, 0]
        Sc = similarity("clip", gal["clip"][dist_idx][:, :1], gal["clip"][:, 0])[:, 0]
        for j, gi in enumerate(dist_idx):
            Sp[j, gi] = Sc[j, gi] = -1
            if ((Sp[j] >= 0.9) & (Sc[j] >= 0.95)).any():
                keep_loo[j] = False
    n_excl = int((~keep_loo).sum())
    loo = dist_idx[keep_loo]

    # optional extra negatives (e.g. COCO photos): drop any with a near-duplicate in the gallery
    keep_neg = None
    if negs is not None:
        n_neg_all = len(negs[0])
        keep_neg = np.ones(n_neg_all, bool)
        if "phash" in gal and "clip" in gal and "phash" in negs[1] and "clip" in negs[1]:
            for a in range(0, n_neg_all, 200):
                sl = slice(a, a + 200)
                sp = similarity("phash", negs[1]["phash"][sl][:, :1], gal["phash"][:, 0])[:, 0]
                sc = similarity("clip", negs[1]["clip"][sl][:, :1], gal["clip"][:, 0])[:, 0]
                keep_neg[sl] = ~((sp >= 0.9) & (sc >= 0.95)).any(axis=1)
        n_neg_excl = int((~keep_neg).sum())
    else:
        n_neg_excl = 0

    res = {}
    per_file_rows = []
    for m in methods:
        for tta in ("plain", "orient3"):
            S = view_reduce(similarity(m, sus[m], gal[m][:, 0]), tta)           # (n_s, M)
            for i, j in excl:
                S[i, j] = -np.inf
            top = S.argmax(axis=1)
            score = S.max(axis=1)
            ok = g_canon[top] == true_c                                         # top-1 is the true work
            # true work score and rank
            true_mask = g_canon[None, :] == true_c[:, None]
            true_score = np.where(true_mask, S, -np.inf).max(axis=1)
            rank = (S > true_score[:, None]).sum(axis=1) + 1
            top3 = rank <= 3
            L = view_reduce(similarity(m, gal[m][loo], gal[m][:, 0]), tta)     # (len(loo), M)
            for a, gi in enumerate(loo):
                L[a, gi] = -np.inf
                L[a, g_canon == g_canon[gi]] = -np.inf
            loo_score = L.max(axis=1)
            coco_score = np.zeros(0)
            if negs is not None and m in negs[1]:
                Cn = view_reduce(similarity(m, negs[1][m][keep_neg], gal[m][:, 0]), tta)
                coco_score = Cn.max(axis=1)
            neg = np.concatenate([score[is_sib], score[is_unrel], loo_score])   # thresholds are set on these only
            if len(neg) == 0 or not is_core.any():
                continue
            pos_s, pos_ok = score[is_core], ok[is_core]
            r = {"n_pos": int(is_core.sum()), "n_neg": int(len(neg)), "n_sib": int(is_sib.sum()), "n_unrel": int(is_unrel.sum()),
                 "n_loo": int(len(loo)), "top1": float(pos_ok.mean()), "recall3": float(top3[is_core].mean()),
                 "auc": auc_score_only(pos_s, neg)}
            for name, fpr in (("tpr_1", 0.01), ("tpr_01", 0.001)):
                t = thr_for_fpr(neg, fpr)
                r[name] = tpr_correct(pos_s, pos_ok, t)
                r[name + "_thr"] = t
                r[name + "_fpr"] = float((neg > t).mean())
            t0 = float(neg.max())
            r["tpr_zero_fp"] = tpr_correct(pos_s, pos_ok, t0)
            r["thr_zero_fp"] = t0
            neg_lab = np.concatenate([score[is_sib], score[is_unrel]])
            t_lab = float(neg_lab.max()) if len(neg_lab) else float("nan")  # no labelled negatives in this dataset
            r["tpr_zero_fp_lab"] = tpr_correct(pos_s, pos_ok, t_lab)
            r["thr_lab"] = t_lab
            r["n_lab"] = int(len(neg_lab))
            sel = is_core | is_sib | is_unrel
            r["uap"] = micro_ap(np.concatenate([score[sel], loo_score]),
                                np.concatenate([(ok & is_core)[sel], np.zeros(len(loo_score), bool)]), int(is_core.sum()))
            t1 = r["tpr_1_thr"]
            r["sib_above_1"] = float((score[is_sib] > t1).mean()) if is_sib.any() else float("nan")
            r["unrel_above_1"] = float((score[is_unrel] > t1).mean()) if is_unrel.any() else float("nan")
            r["loo_above_1"] = float((loo_score > t1).mean())
            # the extra photos are held out: thresholds were fixed without them, so these are unbiased false-positive rates
            r["n_extra"] = int(len(coco_score))
            r["extra_above_1"] = float((coco_score > t1).mean()) if len(coco_score) else float("nan")
            r["extra_above_zero"] = float((coco_score > t0).mean()) if len(coco_score) else float("nan")
            r["extra_n_above_zero"] = int((coco_score > t0).sum()) if len(coco_score) else 0
            # per group (edit / relation)
            groups = {}
            for edit in sorted({x["edit"] for x in srows if x["relation"] == "classical"}):
                sel_e = np.array([x["relation"] == "classical" and x["edit"] == edit for x in srows])
                groups[edit] = {"n": int(sel_e.sum()), "top1": float(ok[sel_e].mean()), "tpr_1": tpr_correct(score[sel_e], ok[sel_e], r["tpr_1_thr"]),
                                "tpr_lab": tpr_correct(score[sel_e], ok[sel_e], t_lab)}
            for relname in ("copy", "platform", "ai_light", "ai_medium", "ai_heavy"):
                sel_r = rel == relname
                if sel_r.any():
                    groups[relname] = {"n": int(sel_r.sum()), "top1": float(ok[sel_r].mean()), "tpr_1": tpr_correct(score[sel_r], ok[sel_r], r["tpr_1_thr"]),
                                       "tpr_lab": tpr_correct(score[sel_r], ok[sel_r], t_lab)}
            r["groups"] = groups
            r["roc"] = [x.tolist() for x in roc_curve(pos_s, pos_ok, neg)]
            res[(m, tta)] = r
            if tta == "orient3":
                for i, x in enumerate(srows):
                    per_file_rows.append([m, tta, x["file"], x["relation"], x["edit"], x["category"], gids[top[i]], f"{score[i]:.5f}",
                                          int(ok[i]), f"{true_score[i]:.5f}", int(rank[i])])
    return res, per_file_rows, dict(methods=methods, n_excl=n_excl, n_loo=len(loo), n_extra=int(keep_neg.sum()) if keep_neg is not None else 0,
                                    n_extra_excl=n_neg_excl, n_gallery=len(gids), n_suspects=n_s,
                                    counts=dict(Counter(rel.tolist())))


def _false_claims(run_dir, aliases=None):
    """Counts for a negatives-only gate run: images checked, with an evidence claim, with any claim.

    A claim on a work that is a known duplicate of the query itself (an alias, see dataset/work_aliases.csv) is a correct claim, not a
    false one: those images are set aside (reported as `duplicates`) and not counted in `n`.
    """
    if not run_dir or not os.path.exists(os.path.join(run_dir, "runs.jsonl")):
        return None
    aliases = aliases or {}
    canon = lambda w: aliases.get(w, w)  # noqa: E731
    recs = [r for r in G.load_runs(run_dir) if "error" not in r]
    dups, kept = [], []
    for r in recs:
        q = canon(os.path.basename(r["file"].replace("\\", "/")).rsplit(".", 1)[0])
        if any(canon(c["work_id"]) == q for c in G.claims(r)):
            dups.append(os.path.basename(r["file"].replace("\\", "/")))
        else:
            kept.append(r)
    ev = [r for r in kept if G.evidence_claims(r)]
    anyc = [r for r in kept if G.claims(r)]
    return {"n": len(kept), "evidence": len(ev), "any": len(anyc), "duplicates": dups,
            "files": [os.path.basename(r["file"].replace("\\", "/")) for r in ev],
            "lead_files": [os.path.basename(r["file"].replace("\\", "/")) for r in anyc if r not in ev]}


def gate_summary(root, run_dir, sus_keys, rows, aliases, loo_dir=None, coco_dir=None):
    """Evidence-claim operating point of the gate on the same suspects (from a stored run)."""
    path = os.path.join(run_dir, "runs.jsonl")
    if not os.path.exists(path):
        return None
    recs = [r for r in G.load_runs(run_dir) if "error" not in r]
    overrides, al = G.load_label_fixes(root)
    G.apply_label_fixes(recs, overrides, al)
    pos = [r for r in recs if r["relation"] in CORE]
    neg = [r for r in recs if r["relation"] in {"sibling", "unrelated"}]
    out = {"n_pos": len(pos), "n_neg": len(neg),
           "evidence_tpr": float(np.mean([G.claim_on_true(r) in G.EVIDENCE for r in pos])),
           "any_claim_tpr": float(np.mean([G.claim_on_true(r) is not None for r in pos])),
           "false_evidence": int(sum(bool(G.evidence_claims(r)) for r in neg)),
           "groups": {}, "groups_any": {}}
    for r in pos + [x for x in recs if x["relation"] in AI]:
        key = r["edit"] if r["relation"] == "classical" else r["relation"]
        out["groups"].setdefault(key, []).append(G.claim_on_true(r) in G.EVIDENCE)
        out["groups_any"].setdefault(key, []).append(G.claim_on_true(r) is not None)
    out["groups"] = {k: float(np.mean(v)) for k, v in out["groups"].items()}
    out["groups_any"] = {k: float(np.mean(v)) for k, v in out["groups_any"].items()}
    _, al_gate = G.load_label_fixes(root)
    out["loo"] = _false_claims(loo_dir, al_gate)
    out["coco"] = _false_claims(coco_dir, al_gate)
    if out["loo"]:
        # the same kind of negatives the baselines' thresholds are set on: labelled negatives + leave-one-out distractors
        out["n_neg_pool"] = out["n_neg"] + out["loo"]["n"]
        out["false_evidence_pool"] = out["false_evidence"] + out["loo"]["evidence"]
    return out


def pctf(x):
    return "-" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{100 * x:.1f}%"


def write_outputs(out_dir, res, per_file_rows, info, gate, args):
    methods = info["methods"]
    names = {"phash": "pHash", "pdq": "PDQ", "clip": "CLIP ViT-B/32", "dino": "DINOv2-small", "sscd": "SSCD (disc_mixup)"}
    md = [f"# Baselines versus the gate ({datetime.now().isoformat(timespec='seconds')})", "",
          f"Gallery {info['n_gallery']} works; {info['n_suspects']} suspects; relations {info['counts']}.",
          f"Negatives: {res[(methods[0], 'plain')]['n_sib']} siblings + {res[(methods[0], 'plain')]['n_unrel']} unrelated + "
          f"{info['n_loo']} leave-one-out distractors ({info['n_excl']} distractor queries left out because of an alias or a near-duplicate in the gallery)"
          + f" = {res[(methods[0], 'plain')]['n_neg']} negatives, which set every threshold."
          + (f" Held out: {info['n_extra']} extra unrelated photos ({info['n_extra_excl']} left out as near-duplicates of a gallery work); thresholds are never fitted on them." if info.get("n_extra") else "")
          + f" FPR resolution of the thresholds is 1/{res[(methods[0], 'plain')]['n_neg']}.", "",
          "Correct detection = the best match is the true work and its score exceeds the threshold; thresholds are set from the negatives.", ""]
    for tta, label in (("plain", "plain (as-is view only; how these tools are normally used)"), ("orient3", "orient3 (best of as-is, mirrored, flipped)")):
        rows_ = []
        for m in methods:
            r = res[(m, tta)]
            rows_.append([names[m], pctf(r["top1"]), pctf(r["recall3"]), f"{r['auc']:.3f}", pctf(r["tpr_1"]), pctf(r["tpr_01"]),
                          pctf(r["tpr_zero_fp"]), pctf(r["tpr_zero_fp_lab"]), f"{r['uap']:.3f}"])
        md += [f"## Headline, {label}", "", G.table(rows_, ["method", "top-1 correct", "recall@3", "AUC", "TPR @ 1% FPR", "TPR @ 0.1% FPR",
                                                         f"TPR @ 0 false positives (all {res[(methods[0], tta)]['n_neg']} negatives)",
                                                         f"TPR @ 0 false positives (the {res[(methods[0], tta)]['n_lab']} labelled negatives, the gate's own test)", "micro AP"]), ""]
    if gate:
        md += ["## The gate on the same labels (its own operating point, evidence claims only)", "",
               G.table([["gate: evidence claim on the true work", pctf(gate["evidence_tpr"]), f"{gate['false_evidence']} of {gate['n_neg']} siblings and unrelated called evidence"],
                        ["gate: any claim (evidence or lead) on the true work", pctf(gate["any_claim_tpr"]), "leads need a person"]],
                       ["", "positives detected", "negatives"]), "",
               "The gate is a decision with a fixed grade, not a score, so it appears as a point rather than a curve.", ""]
        extra = []
        if gate.get("loo"):
            extra.append(["labelled siblings and unrelated", gate["n_neg"], gate["false_evidence"], f"{100 * G.cp_upper(gate['false_evidence'], gate['n_neg']):.2f}%"])
            extra.append(["leave-one-out registered distractors (each without itself)", gate["loo"]["n"], gate["loo"]["evidence"], f"{100 * G.cp_upper(gate['loo']['evidence'], gate['loo']['n']):.2f}%"])
            extra.append(["**both together (the kind of negatives the baselines' thresholds use)**", gate["n_neg_pool"], gate["false_evidence_pool"], f"{100 * G.cp_upper(gate['false_evidence_pool'], gate['n_neg_pool']):.2f}%"])
        if gate.get("coco"):
            extra.append(["held-out unrelated photos", gate["coco"]["n"], gate["coco"]["evidence"], f"{100 * G.cp_upper(gate['coco']['evidence'], gate['coco']['n']):.2f}%"])
        if extra:
            md += ["Gate false evidence (an evidence claim on an image that is not a copy):", "", G.table(extra, ["negatives", "n", "false evidence", "95% upper bound"]), ""]
            if gate.get("loo"):
                if gate["loo"]["duplicates"]:
                    md += ["Set aside as genuine duplicates (the claim is correct; recorded in `dataset/work_aliases.csv`): " + ", ".join(gate["loo"]["duplicates"]), ""]
                if gate["loo"]["lead_files"]:
                    md += ["Leave-one-out images with a lead but no evidence (a lead on a same-scene pair is the designed behaviour; look at each pair by hand): "
                           + ", ".join(gate["loo"]["lead_files"]), ""]
                if gate["loo"]["files"]:
                    md += ["Leave-one-out images with an evidence claim that are NOT known duplicates: " + ", ".join(gate["loo"]["files"]), ""]
    md += ["## Negatives above the 1% threshold, by kind (orient3)", ""]
    rows_ = [[names[m], pctf(res[(m, "orient3")]["sib_above_1"]), pctf(res[(m, "orient3")]["unrel_above_1"]), pctf(res[(m, "orient3")]["loo_above_1"])]
             + ([pctf(res[(m, "orient3")]["extra_above_1"])] if info.get("n_extra") else []) for m in methods]
    md += [G.table(rows_, ["method", "same-scene siblings", "unrelated", "leave-one-out distractors"] + (["held-out extra photos"] if info.get("n_extra") else [])), ""]
    if info.get("n_extra"):
        rows_ = [[names[m], pctf(res[(m, "orient3")]["extra_above_1"]),
                  f"{res[(m, 'orient3')]['extra_n_above_zero']} of {res[(m, 'orient3')]['n_extra']} ({pctf(res[(m, 'orient3')]['extra_above_zero'])})"] for m in methods]
        md += [f"## False positives on {info['n_extra']} held-out unrelated photos, with thresholds fixed on the {res[(methods[0], 'orient3')]['n_neg']} other negatives (orient3)", "",
               G.table(rows_, ["method", "above the 1% threshold", "above the zero-false-positive threshold"]), "",
               "These photos were not used to choose any threshold, so these rates are unbiased estimates for everyday photographs. They are an easier population than "
               "the dataset (no art, logos or siblings), so they show the floor, not the hard cases.", ""]
    for tta in ("plain", "orient3"):
        keys = list(res[(methods[0], tta)]["groups"])
        rows_ = []
        for k in keys:
            row = [k, res[(methods[0], tta)]["groups"][k]["n"]]
            for m in methods:
                row.append(pctf(res[(m, tta)]["groups"][k]["tpr_1"]))
            if gate:
                row.append(pctf(gate["groups"].get(k)))
            rows_.append(row)
        md += [f"## Correct detection at 1% FPR by edit, {tta}", "",
               G.table(rows_, ["edit / relation", "n"] + [names[m] for m in methods] + (["gate (evidence)"] if gate else [])), ""]
    keys = list(res[(methods[0], "orient3")]["groups"])
    rows_ = []
    for k in keys:
        row = [k, res[(methods[0], "orient3")]["groups"][k]["n"]] + [pctf(res[(m, "orient3")]["groups"][k]["tpr_lab"]) for m in methods]
        if gate:
            row += [pctf(gate["groups"].get(k)), pctf(gate["groups_any"].get(k))]
        rows_.append(row)
    md += ["## Correct detection with zero false positives on the labelled negatives, orient3 (the gate's own test: 0 of 70)", "",
           G.table(rows_, ["edit / relation", "n"] + [names[m] for m in methods] + (["gate (evidence)", "gate (any claim)"] if gate else [])), "",
           "Note the different questions: a baseline answers \"is this image related to a registered work\"; the gate's evidence grade answers "
           "\"can the pixel-level derivation be shown\", which is stricter (a locally edited image can be related without being pixel evidence).", ""]
    md += ["## Reading this honestly", "",
           "- Baselines use their usual settings with no tuning; the gate's limits were tuned on the dev split of this dataset, so the gate has a data advantage.",
           "- The gate's cost is time (seconds per check) against milliseconds for hashes; see the latency figure (Day 14).",
           "- Negatives other than the 70 labelled ones are leave-one-out distractors: they are other works in the registry, not independent images.",
           "- These are results on our own dataset; a public benchmark comparison is a separate step."]
    open(os.path.join(out_dir, "baselines_summary.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")

    with open(os.path.join(out_dir, "per_suspect_scores.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["method", "tta", "file", "relation", "edit", "category", "top1_work", "top1_score", "top1_correct", "true_score", "true_rank"])
        w.writerows(per_file_rows)
    summary = {f"{m}|{t}": {k: v for k, v in r.items() if k not in ("roc", "groups")} for (m, t), r in res.items()}
    summary["gate"] = gate
    summary["info"] = info
    json.dump(summary, open(os.path.join(out_dir, "summary.json"), "w"), indent=1, default=float)

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(7.5, 5))
        colors = {"phash": "#9aa4b2", "pdq": "#c98a0a", "clip": "#5b3fd1", "dino": "#1aa7d9", "sscd": "#1e9e6f"}
        for m in methods:
            fpr, tpr = res[(m, "orient3")]["roc"]
            ax.step(np.maximum(fpr, 1e-4), tpr, where="post", label=names[m], color=colors.get(m))
        if gate:
            # The gate was tested on the labelled negatives only, so its false-positive rate is known only up to a bound.
            n_g, fe_g = gate.get("n_neg_pool", gate["n_neg"]), gate.get("false_evidence_pool", gate["false_evidence"])
            upper = G.cp_upper(fe_g, n_g)
            x0 = max(fe_g / max(1, n_g), 1e-4)
            ax.hlines(gate["evidence_tpr"], x0, upper, color="#c0392b", linestyles="dashed", linewidth=1.5, zorder=4)
            ax.plot([upper], [gate["evidence_tpr"]], marker="|", markersize=14, color="#c0392b", zorder=4)
            ax.scatter([x0], [gate["evidence_tpr"]], marker="*", s=220, color="#c0392b", zorder=5,
                       label=f"gate (evidence): {fe_g} of {n_g} negatives; dashed = 95% upper bound {100 * upper:.2f}%")
        ax.set_xscale("log")
        ax.set_xlabel("false positive rate on negatives (log scale, floor 0.01%)")
        ax.set_ylabel("correct detection rate")
        ax.set_title("Baselines (best of 3 orientations) and the gate")
        ax.grid(alpha=0.3)
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=2, fontsize=8, frameon=False)
        fig.tight_layout()
        fig.savefig(os.path.join(out_dir, "roc.png"), dpi=140, bbox_inches="tight")
    except Exception as e:
        print("plot skipped:", e)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--out", default=None)
    ap.add_argument("--methods", default=",".join(ALL_METHODS))
    ap.add_argument("--limit", type=int, help="only the first N images of each stage (smoke test)")
    ap.add_argument("--evaluate-only", action="store_true")
    ap.add_argument("--negatives-dir", default=None, help="folder with manifest.csv + images of extra unrelated images (make_negatives.py)")
    ap.add_argument("--reuse-cache", default=None, help="results folder whose gallery.pkl / suspects.pkl are copied in if missing")
    ap.add_argument("--gate-loo-run", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_gate", "20261027_loo"))
    ap.add_argument("--gate-coco-run", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_gate", "20261027_negs"))
    ap.add_argument("--gate-run", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_gate", "20261011_final"))
    args = ap.parse_args()
    args.methods = [m for m in args.methods.split(",") if m]
    root = args.dataset
    out_dir = args.out or os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_baselines", datetime.now().strftime("%Y%m%d-%H%M%S"))
    cache = os.path.join(out_dir, "_cache")
    os.makedirs(cache, exist_ok=True)

    if args.reuse_cache:
        import shutil
        for name in ("gallery.pkl", "suspects.pkl"):
            src, dst = os.path.join(args.reuse_cache, "_cache", name), os.path.join(cache, name)
            if os.path.exists(src) and not os.path.exists(dst):
                shutil.copy(src, dst)
                print("reusing", src, flush=True)
    rows, aliases = load_rows(root)
    entries, _, _ = G.registry_entries(root)
    gal_items = [(wid, p) for wid, p, _ in entries]
    sus_items = [(r["file"], G.suspect_path(root, r["file"])) for r in rows]
    if args.limit:
        # smoke test: some originals and some distractors, the suspects whose true work is among them, a few negatives
        n = max(4, args.limit // 2)
        gal_items = gal_items[:n] + gal_items[-n:]
        have = {w for w, _ in gal_items}
        picked = [(k, p, r) for (k, p), r in zip(sus_items, rows) if r["original_id"] in have and r["relation"] != "sibling"][:args.limit]
        negs = [(k, p, r) for (k, p), r in zip(sus_items, rows) if r["relation"] in ("unrelated", "sibling")][:6]
        sus_items = [(k, p) for k, p, _ in picked + negs]
    print(f"gallery {len(gal_items)}, suspects {len(sus_items)}, methods {args.methods}", flush=True)
    json.dump({"started": datetime.now().isoformat(timespec="seconds"), "methods": args.methods, "dataset": os.path.abspath(root),
               "sscd_weights": os.path.basename(SSCD_PATH)}, open(os.path.join(out_dir, "meta.json"), "w"), indent=1)

    t0 = time.time()
    gkeys, gal = extract_stage("gallery", gal_items, args.methods, cache, None) if not args.evaluate_only else _load(cache, "gallery")
    skeys, sus = extract_stage("suspects", sus_items, args.methods, cache, None) if not args.evaluate_only else _load(cache, "suspects")
    negs = None
    if args.negatives_dir:
        with open(os.path.join(args.negatives_dir, "manifest.csv"), newline="", encoding="utf-8-sig") as f:
            nrows = [{k: (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]
        nitems = [(r["file"], os.path.join(args.negatives_dir, r["file"])) for r in nrows]
        if args.limit:
            nitems = nitems[:args.limit]
        nkeys, ndesc = extract_stage("negatives", nitems, args.methods, cache, None) if not args.evaluate_only else _load(cache, "negatives")
        negs = (nkeys, ndesc)
    print(f"descriptors ready in {(time.time() - t0) / 60:.1f} min", flush=True)

    res, per_file_rows, info = evaluate(args, gkeys, gal, skeys, sus, rows, aliases, negs)
    gate = gate_summary(root, args.gate_run, skeys, rows, aliases, args.gate_loo_run, args.gate_coco_run) if not args.limit else None
    write_outputs(out_dir, res, per_file_rows, info, gate, args)
    print(f"Results in {out_dir}")


def _load(cache, name):
    st = pickle.load(open(os.path.join(cache, f"{name}.pkl"), "rb"))
    return st["keys"], {m: np.stack(v) for m, v in st["arrays"].items()}


if __name__ == "__main__":
    main()
