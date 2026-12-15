"""End-to-end audit of the registration and check gates through the real HTTP API.

Why this exists: the gate can *see* that an upload declares itself AI-generated (C2PA / IPTC), and it can see that an upload is
an edited copy of someone else's work, but nothing proved that registration actually acts on those signals. This script makes
the claim testable: it builds a labelled corpus, drives a running backend like a user would, and reports, per image group,
what the product did against what it should have done.

    python -I backend/eval/gate_audit.py build  <workdir>
    python -I backend/eval/gate_audit.py run    <workdir> [base_url] [stage]      stage: checks | register | all
    python -I backend/eval/gate_audit.py report <workdir> <report.md>

Point it at a SCRATCH backend only (own MONGO_DB and UPLOAD_DIR, SMTP_HOST empty, DEV_SHOW_OTP=true, RATE_LIMIT_ENABLED=false): it
signs up test accounts and registers hundreds of images.

Groups (expected product behaviour):
  copy_classical   scripted edits of a registered photo (crop, rotate, filter, jpeg ...)        other creator: refused; own check: claim
  ai_sim_*         SIMULATED AI edits (light/medium/heavy) of a registered photo, with and without the AI metadata a real tool writes
                   (simulated = built here with OpenCV, not output of a real model; real heavy regenerations are an information limit)
  ai_fresh_*       NEW images (not copies of anything) that declare AI generation in their metadata  -> must not be registered silently
  negative_sibling different real photos in the same style (jersey product shots) by another creator  -> must be registered, no claim
"""
import glob
import io
import json
import os
import random
import re
import sys
import time

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
EDITS = os.path.join(ROOT, "dataset", "evidence-edits")
PHONE = os.path.join(HERE, "spike", "phone")

DST = "http://cv.iptc.org/newscodes/digitalsourcetype/"


# ----------------------------------------------------------------------------- metadata helpers
def xmp_packet(source_type: str) -> bytes:
    """The XMP an AI tool writes into its output: IPTC Digital Source Type."""
    return (
        '<?xpacket begin="﻿" id="W5M0MpCehiHzreSzNTczkc9d"?>'
        '<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
        '<rdf:Description rdf:about="" xmlns:Iptc4xmpExt="http://iptc.org/std/Iptc4xmpExt/2008-02-29/" '
        f'Iptc4xmpExt:DigitalSourceType="{DST}{source_type}"/></rdf:RDF></x:xmpmeta><?xpacket end="w"?>'
    ).encode("utf-8")


def save_with_source(im: Image.Image, path: str, source_type: str | None, quality: int = 95) -> None:
    """Save `im` as JPEG/PNG (by extension) and, when `source_type` is given, embed it as an IPTC declaration."""
    im = im.convert("RGB")
    if path.lower().endswith(".png"):
        from PIL.PngImagePlugin import PngInfo
        info = PngInfo()
        if source_type:
            info.add_itxt("XML:com.adobe.xmp", xmp_packet(source_type).decode("utf-8"))
        im.save(path, "PNG", pnginfo=info)
    else:
        kw = {"xmp": xmp_packet(source_type)} if source_type else {}
        im.save(path, "JPEG", quality=quality, **kw)


# ----------------------------------------------------------------------------- simulated AI edits
def _resize_long(im: Image.Image, long_side: int = 1024) -> Image.Image:
    # Generative editors return a fixed working resolution, so an "AI edit" never shares the original's pixel grid.
    s = long_side / max(im.size)
    return im.resize((max(8, round(im.width * s)), max(8, round(im.height * s))), Image.LANCZOS)


def _feather(mask: np.ndarray, k: int = 31) -> np.ndarray:
    import cv2
    return cv2.GaussianBlur(mask.astype(np.float32), (k | 1, k | 1), 0)[..., None]


def ai_light(im: Image.Image, rng: random.Random) -> Image.Image:
    """One local change (~7% of the frame repainted) on top of a resize: what a 'remove this / recolour that' edit does."""
    import cv2
    a = np.asarray(_resize_long(im).convert("RGB")).copy()
    h, w = a.shape[:2]
    rw, rh = int(w * rng.uniform(0.22, 0.3)), int(h * rng.uniform(0.22, 0.3))
    x, y = rng.randint(0, w - rw), rng.randint(0, h - rh)
    mask = np.zeros((h, w), np.uint8)
    mask[y:y + rh, x:x + rw] = 255
    a = cv2.inpaint(a, mask, 7, cv2.INPAINT_TELEA)
    return Image.fromarray(a)


def ai_medium(im: Image.Image, rng: random.Random) -> Image.Image:
    """A large region restyled and the whole frame re-graded: 'make the sky a sunset', 'turn it to watercolour' on half the image."""
    import cv2
    a = np.asarray(_resize_long(im).convert("RGB")).copy()
    h, w = a.shape[:2]
    styl = cv2.stylization(a, sigma_s=60, sigma_r=0.45)
    mask = np.zeros((h, w), np.float32)
    x0, y0 = int(w * rng.uniform(0.0, 0.2)), int(h * rng.uniform(0.0, 0.2))
    mask[y0:y0 + int(h * 0.55), x0:x0 + int(w * 0.65)] = 1.0
    m = _feather(mask)
    out = a * (1 - m) + styl * m
    out = np.clip(out * np.array([1.06, 1.0, 0.9]) + 6, 0, 255)  # warm re-grade
    return Image.fromarray(out.astype(np.uint8))


def ai_heavy(im: Image.Image, rng: random.Random) -> Image.Image:
    """The whole frame re-rendered: full restyle, quantised palette, grain, slight reframing. Pixels no longer align."""
    import cv2
    a = np.asarray(_resize_long(im, 1024).convert("RGB")).copy()
    a = cv2.stylization(a, sigma_s=100, sigma_r=0.6)
    a = (a // 40 * 40 + 20).astype(np.uint8)
    a = cv2.GaussianBlur(a, (0, 0), 1.2)
    h, w = a.shape[:2]
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    j = lambda: rng.uniform(-0.04, 0.04)
    dst = np.float32([[w * (0.02 + j()), h * (0.02 + j())], [w * (0.98 + j()), h * (0.02 + j())],
                      [w * (0.98 + j()), h * (0.98 + j())], [w * (0.02 + j()), h * (0.98 + j())]])
    a = cv2.warpPerspective(a, cv2.getPerspectiveTransform(src, dst), (w, h), borderMode=cv2.BORDER_REFLECT)
    noise = np.random.default_rng(rng.randint(0, 10**6)).normal(0, 6, a.shape)
    return Image.fromarray(np.clip(a + noise, 0, 255).astype(np.uint8))


AI_LEVELS = {"light": ai_light, "medium": ai_medium, "heavy": ai_heavy}


# ----------------------------------------------------------------------------- corpus
def build(work: str) -> None:
    rng = random.Random(20261215)
    cdir = os.path.join(work, "corpus")
    os.makedirs(cdir, exist_ok=True)
    items, registry = [], []

    def add(group, relation, path, expect_register, expect_check, **extra):
        items.append({"group": group, "relation": relation, "file": os.path.abspath(path).replace("\\", "/"),
                      "expect_register": expect_register, "expect_check": expect_check, **extra})

    photos = sorted(glob.glob(os.path.join(EDITS, "photo*")))
    for p in photos:
        name = os.path.basename(p)
        registry.append({"id": name, "file": os.path.join(p, "ORIGINAL.jpg"), "kind": "photo"})

    jerseys = sorted(glob.glob(os.path.join(PHONE, "*.jpg")))
    for i, f in enumerate(jerseys):
        if i % 2 == 0:
            registry.append({"id": "jersey_" + os.path.basename(f)[:-4], "file": f, "kind": "jersey"})
    odd = [f for i, f in enumerate(jerseys) if i % 2 == 1]

    # 1. scripted edits of the registered photos
    for p in photos:
        name = os.path.basename(p)
        for sub, exp in (("evidence", "refuse"), ("not_evidence", "refuse")):
            for f in sorted(glob.glob(os.path.join(p, sub, "*.jpg"))):
                add("copy_classical", name, f, exp, "claim", edit=os.path.basename(f)[:-4], folder=sub)

    # 2. simulated AI edits of the registered photos, with / without the AI declaration a real tool writes
    adir = os.path.join(cdir, "ai_sim")
    os.makedirs(adir, exist_ok=True)
    for p in photos:
        name = os.path.basename(p)
        orig = Image.open(os.path.join(p, "ORIGINAL.jpg"))
        for level, fn in AI_LEVELS.items():
            edited = fn(orig, rng)
            for decl in ("declared", "stripped"):
                path = os.path.join(adir, f"{name}__{level}__{decl}.png")
                save_with_source(edited, path, "trainedAlgorithmicMedia" if decl == "declared" else None)
                add(f"ai_sim_{level}_{decl}", name, path, "refuse", "claim" if level != "heavy" else "any",
                    ai_declared=decl == "declared")

    # 3. brand-new images that declare AI generation (nothing registered to copy): must not be registered silently
    fdir = os.path.join(cdir, "ai_fresh")
    os.makedirs(fdir, exist_ok=True)
    plan = ([("trainedAlgorithmicMedia", "jpg")] * 4 + [("trainedAlgorithmicMedia", "png")] * 2 +
            [("compositeWithTrainedAlgorithmicMedia", "jpg")] * 2 + [("algorithmicMedia", "jpg")] * 1 +
            [("digitalCapture", "jpg")] * 2 + [("minorHumanEdits", "jpg")] * 1)
    pool = odd[14:]
    for k, ((st, ext), f) in enumerate(zip(plan, pool)):
        path = os.path.join(fdir, f"fresh_{k:02d}__{st}.{ext}")
        save_with_source(Image.open(f), path, st)
        is_ai = st in ("trainedAlgorithmicMedia", "compositeWithTrainedAlgorithmicMedia", "algorithmicMedia")
        add("ai_fresh_declared" if is_ai else "ai_fresh_not_ai", "fresh", path, "refuse_ai" if is_ai else "register", "none",
            source_type=st, container=ext)
    # the same declared image after a platform strips metadata (screenshot, WhatsApp, re-save): the declaration is gone
    for k, f in enumerate(pool[len(plan):len(plan) + 3]):
        path = os.path.join(fdir, f"fresh_stripped_{k:02d}.jpg")
        save_with_source(Image.open(f), path, None)
        add("ai_fresh_stripped", "fresh", path, "register", "none", source_type="(stripped)", container="jpg",
            note="AI image whose metadata was removed: the metadata check cannot see it")

    # 4. lookalikes: other real photos in the same style by another creator. Must register, must not be claimed as copies
    for f in odd[:14]:
        add("negative_sibling", "jersey", f, "register", "none")

    json.dump({"registry": registry, "items": items}, open(os.path.join(work, "manifest.json"), "w"), indent=1)
    from collections import Counter
    print(f"registry {len(registry)} works; {len(items)} items")
    for g, n in sorted(Counter(i["group"] for i in items).items()):
        print(f"  {g:28s} {n}")


# ----------------------------------------------------------------------------- run against the API
def _client(base):
    import httpx
    return httpx.Client(base_url=base, timeout=300)


def _signup(c, name, tag, run):
    pw = "AuditPass9x"
    email, user = f"{tag}{run}@audit.local", f"{tag}{run}"
    r = c.post("/api/auth/signup/start", json={"full_name": name, "username": user, "email": email, "password": pw})
    r.raise_for_status()
    r2 = c.post("/api/auth/signup/verify", json={"email": email, "code": r.json()["dev_code"]})
    r2.raise_for_status()
    return {"user": user, "token": r2.json()["access_token"]}


def _job(c, u, path, data, fname, form=None, timeout=300):
    h = {"Authorization": "Bearer " + u["token"]}
    mime = "image/png" if fname.lower().endswith(".png") else "image/jpeg"
    r = c.post(path, files={"image": (fname, data, mime)}, data=form or {}, headers=h)
    if r.status_code != 200:
        return {"http": r.status_code, "body": r.text[:400]}
    jid = r.json()["job_id"]
    t0 = time.time()
    while time.time() - t0 < timeout:
        s = c.get(f"/api/jobs/{jid}", headers=h).json()
        if s["status"] not in ("running", "queued"):
            return {"http": 200, "status": s["status"], "result": s["result"], "error": s["error"], "secs": round(time.time() - t0, 2)}
        time.sleep(0.5)
    return {"http": 200, "status": "timeout"}


def run(work: str, base: str, stage: str) -> None:
    man = json.load(open(os.path.join(work, "manifest.json")))
    run_id = str(int(time.time()))[-6:]
    c = _client(base)
    sf = os.path.join(work, "state.json")
    st = json.load(open(sf)) if os.path.exists(sf) else {}
    if "users" not in st:
        st["users"] = {"A": _signup(c, "Creator A", "ca", run_id), "B": _signup(c, "Creator B", "cb", run_id),
                       "M": _signup(c, "Attacker M", "cm", run_id)}
        json.dump(st, open(sf, "w"))
    U = st["users"]

    if "registry_done" not in st:
        for k, w in enumerate(man["registry"], 1):
            data = open(w["file"], "rb").read()
            r = _job(c, U["A"], "/api/works/register/start", data, os.path.basename(w["file"]),
                     {"owner_name": "Creator A", "title": w["id"], "allow_similar_own": "true"})
            ok = r.get("http") == 200 and r.get("status") == "done"
            print(f"registry {k}/{len(man['registry'])} {w['id']}: {'ok' if ok else r}", flush=True)
            w["work_id"] = (r.get("result") or {}).get("id")
        st["registry_done"] = True
        st["registry"] = {w["id"]: w.get("work_id") for w in man["registry"]}
        json.dump(st, open(sf, "w"))
        time.sleep(20)  # the gate's per-work features are computed after the response; let them finish

    out_path = os.path.join(work, "results.jsonl")
    done = {}
    if os.path.exists(out_path):
        for ln in open(out_path):
            d = json.loads(ln)
            done[(d["file"], d["op"])] = d
    out = open(out_path, "a")

    def record(it, op, res):
        out.write(json.dumps({"file": it["file"], "group": it["group"], "relation": it["relation"], "op": op, **res}, default=str) + "\n")
        out.flush()

    todo = [it for it in man["items"]]
    for stage_name, user, op in (("checks", U["A"], "check"), ("register", None, "register")):
        if stage not in ("all", stage_name):
            continue
        for k, it in enumerate(todo, 1):
            if (it["file"], op) in done:
                continue
            path = os.path.join(work, it["file"])
            data = open(path, "rb").read()
            if op == "check":
                res = _job(c, user, "/api/works/check/start", data, os.path.basename(path))
            else:
                # lookalikes and fresh images are registered by an innocent creator B; copies by the attacker M
                who = U["B"] if it["group"].startswith(("negative", "ai_fresh")) else U["M"]
                res = _job(c, who, "/api/works/register/start", data, os.path.basename(path),
                           {"owner_name": who["user"], "title": os.path.basename(path)[:100], "allow_similar_own": "false"})
            record(it, op, res)
            if k % 10 == 0:
                print(f"{op} {k}/{len(todo)}", flush=True)
    print("done")


# ----------------------------------------------------------------------------- report
def _best_claim(res):
    r = (res.get("result") or {})
    claims = ((r.get("gate") or {}).get("claims")) or []
    order = {"TIER1": 0, "TIER2": 1, "RELATED_DIFFERENT_CAPTURE": 2, "TIER3": 3}
    return min((c["classification"] for c in claims), key=lambda x: order.get(x, 9), default="none")


def _register_outcome(res):
    if res.get("http") != 200:
        return f"http{res.get('http')}"
    if res.get("status") == "done":
        return "registered"
    err = res.get("error") or {}
    d = err.get("detail")
    if isinstance(d, dict):
        if d.get("related"):
            return "refused_related"
        if d.get("ai_generated_declared"):
            return "refused_ai_declared"
        return "refused_duplicate"
    return f"error{err.get('status')}"


def report(work: str, md_path: str) -> None:
    from collections import Counter, defaultdict
    rows = [json.loads(l) for l in open(os.path.join(work, "results.jsonl"))]
    man = json.load(open(os.path.join(work, "manifest.json")))
    meta = {i["file"]: i for i in man["items"]}
    checks, regs = defaultdict(Counter), defaultdict(Counter)
    per = defaultdict(dict)
    for r in rows:
        it = meta[r["file"]]
        if r["op"] == "check":
            checks[r["group"]][_best_claim(r)] += 1
            per[r["file"]]["check"] = _best_claim(r)
        else:
            regs[r["group"]][_register_outcome(r)] += 1
            per[r["file"]]["register"] = _register_outcome(r)
    L = ["# Gate audit (generated by backend/eval/gate_audit.py)", "",
         "## Check by the owner (best claim on the right registry)", "", "| group | n | " + " | ".join(["TIER1", "TIER2", "RELATED_DIFFERENT_CAPTURE", "TIER3", "none"]) + " |", "|---|---|---|---|---|---|---|"]
    for g in sorted(checks):
        n = sum(checks[g].values())
        L.append(f"| {g} | {n} | " + " | ".join(str(checks[g].get(k, 0)) for k in ["TIER1", "TIER2", "RELATED_DIFFERENT_CAPTURE", "TIER3", "none"]) + " |")
    L += ["", "## Registration attempt by another creator", "", "| group | n | outcome counts |", "|---|---|---|"]
    for g in sorted(regs):
        L.append(f"| {g} | {sum(regs[g].values())} | " + ", ".join(f"{k}: {v}" for k, v in sorted(regs[g].items())) + " |")
    L += ["", "## Failures (registration did the wrong thing)", ""]
    bad = []
    for f, p in per.items():
        it = meta[f]
        out = p.get("register")
        if out is None:
            continue
        want = it["expect_register"]
        refused = {"refused_duplicate", "refused_related", "refused_ai_declared"}  # any refusal of a copy is a correct one
        okset = {"refuse": refused, "refuse_ai": refused, "register": {"registered"}}[want]
        if out not in okset:
            bad.append((it["group"], f, want, out, p.get("check")))
    L.append(f"{len(bad)} of {sum(1 for p in per.values() if 'register' in p)} registration attempts did the wrong thing.\n")
    L += ["| group | file | wanted | got | owner check |", "|---|---|---|---|---|"]
    for b in sorted(bad):
        L.append("| " + " | ".join(str(x) for x in b) + " |")
    open(md_path, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L[:60]))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "build":
        build(sys.argv[2])
    elif cmd == "run":
        run(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "http://127.0.0.1:8011", sys.argv[4] if len(sys.argv) > 4 else "all")
    elif cmd == "report":
        report(sys.argv[2], sys.argv[3])
