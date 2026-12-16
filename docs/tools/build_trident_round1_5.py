"""ActTrident AI Hackathon 2026, Round 1: the 5-slide version (TridentRound1_5slides.pptx + .pdf), revised after an outside review.

    python docs/tools/build_trident_round1_5.py ASSET_DIR OUT_DIR

Same drawing helpers as build_trident_round1.py (native editable PPTX; a font-accurate preview with an overflow check). The PDF is
made from the previews (220 dpi). Mapping of the seven mandatory items: 1 problem + solution; 2 product-market fit + audience;
3 technical approach + architecture; 4 design flow + design patterns; 5 stack, security, scalability.
Facts checked in code: registry/anchor.py (per-entry OpenTimestamps, "pending" status, retry), api/public.py (record.json, proof.ots),
api/jobs.py (background jobs, finished jobs kept 1 h, no automatic retry), gate/pipeline.py (asyncio.to_thread), config_v2.yaml."""
import os
import sys

ASSETS, OUT = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_trident_round1 as b  # noqa: E402  (reads sys.argv[1:3] as ASSETS, OUT)
from PIL import Image  # noqa: E402
from pptx import Presentation  # noqa: E402
from pptx.enum.shapes import MSO_SHAPE  # noqa: E402
from pptx.util import Inches  # noqa: E402

b.DPI = 220
C, HEAD, W, H = b.C, b.HEAD, b.W, b.H
REPO = "github.com/Vivek-Maheshwari-07/CS26052_Project_1_Digital_Asset_Protection"


def frame(sl, n, kicker, title):
    sl.rect(0, 0, W, H, fill=C["bg"])
    sl.rect(0, 0, W, 0.09, fill=C["brand"])
    sl.text(0.55, 0.3, 9, 0.34, [[(f"{n} / 5   ", {"bold": True, "color": C["brand"]}), (kicker.upper(), {"bold": True, "color": C["brand"]})]], size=12)
    sl.text(9.6, 0.3, 3.2, 0.34, [[("Provenance", {"bold": True}), ("  ·  Team CS26052", {"color": C["muted"]})]], size=12, align="r")
    sl.text(0.55, 0.66, 12.25, 0.7, [title], size=27, face=HEAD, bold=True, color=C["ink2"])


def head(sl, x, y, w, t, col=None, size=16):
    sl.text(x, y, w, 0.4, [t], size=size, bold=True, color=col or C["brand_ink"])


def main():
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)
    prs.core_properties.title = "Provenance: ActTrident AI Hackathon 2026, Round 1"
    prs.core_properties.author = "Team CS26052 (Aayush Malhotra, Vivek Maheshwari, Manav Lathiya)"

    # ---------------- 1. problem and solution
    sl = b.Slide(prs, 1, "Problem: edits hide copies, and a similarity score cannot show why something is a copy. Solution: register the original with a "
                         "dated record anyone can verify; check a suspect by lining it up with the original and comparing pixels. The three images are real output.")
    frame(sl, 1, "Problem statement and proposed solution", "Provenance: prove a copy is yours, with pixels anyone can check")
    head(sl, 0.55, 1.45, 5.9, "The problem")
    probs = [("Edits hide the copy. ", "A crop, filter, screenshot, WhatsApp share or AI edit is enough to defeat simple matching."),
             ("A score is not proof. ", "Search tools say “92% similar”. In a dispute you must show why it is a copy, and when you had it first."),
             ("Why now: ", "AI editing makes convincing copies cheap, and new rules (EU AI Act Art. 50, India’s IT Amendment Rules 2026) push platforms to "
                          "track where images come from.")]
    sl.text(0.55, 1.88, 5.95, 2.3, [{"runs": [(a, {"bold": True}), t], "bullet": True} for a, t in probs], size=13.5, space=7)
    head(sl, 6.85, 1.45, 5.9, "Our solution")
    sols = [("1", "Register", "the original: fingerprinted, chained into a tamper-evident registry, timestamped in Bitcoin."),
            ("2", "Check", "a suspect: AI finds the likely original; the copy is lined up and compared pixel by pixel."),
            ("3", "Prove", "a graded answer with proof images: Evidence, Lead (needs review) or Nothing.")]
    for k, (n, t, d) in enumerate(sols):
        y = 1.92 + k * 0.72
        sl.rect(6.85, y, 0.44, 0.44, fill=C["brand"], radius=0.22)
        sl.text(6.85, y, 0.44, 0.44, [n], size=14, bold=True, color=C["white"], align="c", anchor="m", margin=0)
        sl.text(7.42, y - 0.06, 5.36, 0.7, [[(t + " ", {"bold": True}), d]], size=13)
    iw = 2.95
    imgs = [("original.jpg", "Registered original"), ("sticker_suspect.jpg", "Reposted copy (sticker + watermark)"),
            ("sticker_changes.jpg", "Our output: changed regions in red")]
    for k, (f, cap) in enumerate(imgs):
        x = 0.55 + k * (iw + 0.15)
        _, ih = sl.image(os.path.join(ASSETS, f), x, 4.3, w=iw)
        sl.text(x, 4.3 + ih + 0.02, iw, 0.32, [cap], size=11, color=C["muted"])
    nx = 0.55 + 3 * (iw + 0.15)
    sl.rect(nx, 4.3, 12.78 - nx, 1.98, fill=C["brand_soft"], line="C7D7F5", radius=0.1, lw=0.75)
    sl.text(nx + 0.15, 4.34, 12.78 - nx - 0.3, 1.9, [[("What is new: ", {"bold": True, "color": C["brand_ink"]}),
                                                      "not the parts (all open source) but the combination and the discipline: AI only finds candidates, "
                                                      "pixels decide, and the dated record can be verified without trusting our server."]], size=12, anchor="m")
    sl.text(0.55, 6.65, 12.25, 0.62, [["Team: Aayush Malhotra, Vivek Maheshwari, Manav Lathiya (CSE, CSPIT, CHARUSAT). Mentor: Prof. Pinal M. Hansora."],
                                      [("Code: " + REPO, {"color": C["brand_ink"]})]], size=10.5, color=C["muted"], space=1)
    sl.save()

    # ---------------- 2. product-market fit
    sl = b.Slide(prs, 2, "Creators first; agencies and marketplaces check their own clients' catalogues, so privacy and revenue do not conflict. "
                         "We do not replace discovery tools: a copy is found with any search, then proven here. Registration must come first, so it is free.")
    frame(sl, 2, "Product-market fit and target audience", "Built for the people who have to prove it")
    pers = [("Independent creators", "primary", "Illustrators and photographers whose work is reposted, cropped or AI-edited.",
             "a dated record and a report to attach to a takedown."),
            ("Agencies and marketplaces", "", "Register their clients’ catalogues and check suspects against them. No search across other people’s works.",
             "explainable matches, leads kept apart from proof."),
            ("Platforms and compliance", "", "Teams that must label AI content and trace where an image came from.",
             "read signed AI labels (C2PA) and verify a dated record.")]
    pw = (12.23 - 2 * 0.2) / 3
    for k, (t, tag, who, need) in enumerate(pers):
        x = 0.55 + k * (pw + 0.2)
        b.card(sl, x, 1.45, pw, 1.95)
        sl.text(x + 0.18, 1.52, pw - 0.36, 0.4, [[(t, {"bold": True, "color": C["ink2"]}), ("  " + tag if tag else "", {"color": C["brand"]})]], size=15)
        sl.text(x + 0.18, 1.93, pw - 0.36, 0.78, [who], size=12, color=C["muted"])
        sl.text(x + 0.18, 2.72, pw - 0.36, 0.64, [[("Needs: ", {"bold": True, "color": C["brand_ink"]}), need]], size=12)
    head(sl, 0.55, 3.55, 5.9, "Where it fits in a creator’s day")
    flow = [("Register at publish", "free, one click, seconds"), ("Spot a copy", "own eyes, reverse search, a monitoring service"),
            ("Prove it here", "Evidence / Lead / Nothing, with images"), ("Act", "attach the report to a takedown")]
    for k, (t, d) in enumerate(flow):
        y = 3.98 + k * 0.5
        sl.rect(0.55, y, 0.36, 0.36, fill=C["brand"], radius=0.18)
        sl.text(0.55, y, 0.36, 0.36, [str(k + 1)], size=11.5, bold=True, color=C["white"], align="c", anchor="m", margin=0)
        sl.text(1.0, y - 0.04, 5.4, 0.46, [[(t + ": ", {"bold": True}), d]], size=12.5, anchor="m")
    sl.text(0.55, 6.0, 5.9, 0.9, [[("Cold start, honestly: ", {"bold": True, "color": C["amber"]}),
                                   "proof only covers works registered before the copy appears, so registering is free. A back catalogue can be registered "
                                   "today and is dated from today."]], size=12)
    head(sl, 6.75, 3.55, 6.0, "Where we sit among existing tools")
    rows = [("Reverse search (Google Lens, TinEye)", "finds look-alikes; a lead, not proof"),
            ("Monitoring (Pixsy, Copytrack)", "finds and pursues copies; we add pixel proof a third party can re-check"),
            ("Content Credentials (C2PA)", "lost when metadata is stripped; we read it when present"),
            ("Provenance (ours)", "private registry, pixel-level proof, independently verifiable date")]
    y = 3.98
    for k, (a, d) in enumerate(rows):
        ours = k == len(rows) - 1
        sl.rect(6.75, y, 6.03, 0.5, fill=C["brand_soft"] if ours else (C["white"] if k % 2 == 0 else C["slate_soft"]), radius=0.05)
        sl.text(6.83, y, 2.55, 0.5, [[(a, {"bold": True})]], size=11, anchor="m", margin=0.03)
        sl.text(9.4, y, 3.33, 0.5, [d], size=11, color=C["brand_ink"] if ours else C["ink"], bold=ours, anchor="m", margin=0.03)
        y += 0.54
    sl.rect(6.75, 6.2, 6.03, 0.72, fill=C["white"], line=C["line"], radius=0.08, lw=0.75)
    sl.text(6.88, 6.22, 5.8, 0.68, [[("Model: ", {"bold": True, "color": C["brand_ink"]}), "free for creators; paid bulk registration, reports and an API. "
                                     "Illustrative target, not validated: 10,000 paying users × ₹149/month ≈ ₹1.8 crore a year."]],
            size=11, anchor="m")
    sl.save()

    # ---------------- 3. technical approach + architecture
    sl = b.Slide(prs, 3, "Left: the approach and how one check actually runs, including failures. Right: the architecture with its trust boundary: what is "
                         "public, what needs a login, and how the timestamps work. No private signing key: the record is checkable by anyone.")
    frame(sl, 3, "Technical approach and system architecture", "AI narrows the search; geometry and pixels decide")
    head(sl, 0.55, 1.45, 6.0, "Technical approach")
    appr = [("Narrow: ", "CLIP and DINOv2 search only the user’s own works and keep the top 3 candidates."),
            ("Decide: ", "SIFT + MAGSAC line the copy up; pixel measurements are graded by fixed rules in one versioned file, locked by its hash."),
            ("Show: ", "every claim carries overlay, heat-map and changed-region images."),
            ("Measure first: ", "rules were tested on photos never used to build them before any claim was made.")]
    sl.text(0.55, 1.88, 6.0, 2.2, [{"runs": [(a, {"bold": True}), t], "bullet": True} for a, t in appr], size=12.5, space=5)
    head(sl, 0.55, 4.12, 6.0, "How one check runs")
    seq = [("Request", "upload; the API returns a job id at once"), ("Work", "stages run in worker threads (2 model runs, 4 candidates at a time)"),
           ("Progress", "the browser polls; each stage appears live"), ("Result", "saved; kept 1 hour so a refresh or restart still finds it"),
           ("Failure", "a failed stage is logged as a warning; errors are shown and the user re-runs")]
    for k, (t, d) in enumerate(seq):
        y = 4.55 + k * 0.47
        col = C["amber"] if t == "Failure" else C["brand"]
        sl.rect(0.55, y + 0.04, 1.05, 0.36, fill=col, radius=0.06)
        sl.text(0.55, y + 0.04, 1.05, 0.36, [t], size=10.5, bold=True, color=C["white"], align="c", anchor="m", margin=0)
        sl.text(1.7, y, 4.9, 0.45, [d], size=11.5, anchor="m")
    head(sl, 6.85, 1.45, 5.9, "Architecture and trust boundary")
    sl.rect(6.85, 1.9, 2.88, 0.9, fill=C["green_soft"], line="A7E3BD", radius=0.08, lw=0.75)
    sl.text(6.95, 1.93, 2.7, 0.85, [[("Public, no login", {"bold": True, "color": C["green"]})], "verification page, record.json, proof.ots"], size=11.5, space=2)
    sl.rect(9.9, 1.9, 2.88, 0.9, fill=C["white"], line=C["line"], radius=0.08, lw=0.75)
    sl.text(10.0, 1.93, 2.7, 0.85, [[("Login required", {"bold": True})], "register, check, evidence viewer; images via signed links"], size=11.5, space=2)
    sl.arrow(8.29, 2.82, 8.29, 3.33, color=C["brand"], lw=1.6)
    sl.arrow(11.34, 2.82, 11.34, 3.33, color=C["brand"], lw=1.6)
    sl.rect(6.85, 3.35, 5.93, 1.0, fill=C["ink2"], radius=0.08)
    sl.text(6.98, 3.38, 5.7, 0.95, [[("FastAPI backend + proof engine", {"bold": True, "color": C["white"]})],
                                    [("one process; heavy steps in worker threads; models loaded once", {"color": "E2E8F0"})]], size=11.5, space=2, anchor="m")
    stores = [("MongoDB", "users, works (hash chain), checks, jobs", C["white"]), ("Private files", "signed links, expire in 6 h", C["white"]),
              ("OpenTimestamps", "→ Bitcoin", C["amber_soft"])]
    sw = (5.93 - 2 * 0.12) / 3
    for k, (a, d, fl) in enumerate(stores):
        x = 6.85 + k * (sw + 0.12)
        sl.arrow(x + sw / 2, 4.37, x + sw / 2, 4.6, color="7F90A4", lw=1.25)
        sl.rect(x, 4.62, sw, 0.85, fill=fl, line=C["line"], radius=0.07, lw=0.75)
        sl.text(x + 0.06, 4.64, sw - 0.12, 0.82, [[(a, {"bold": True})], [(d, {"color": C["muted"]})]], size=11, space=1)
    sl.rect(6.85, 5.62, 5.93, 1.3, fill=C["amber_soft"], line="F2D49B", radius=0.08, lw=0.75)
    sl.text(6.98, 5.64, 5.7, 1.26, [[("Timestamps: ", {"bold": True, "color": C["amber"]}),
                                     "each registration’s hash is anchored on its own; it shows “pending” until Bitcoin confirms (hours) and is retried if a "
                                     "calendar is down. No private signing key: anyone can check record.json and proof.ots with the standard OpenTimestamps client."]],
            size=11, anchor="m")
    sl.save()

    # ---------------- 4. design flow + design patterns
    sl = b.Slide(prs, 4, "Top: the two flows and the decision. Bottom: each design pattern, where it lives, and what we chose it over. "
                         "This slide carries the largest share of the marks.")
    frame(sl, 4, "Design flow diagram, design patterns and justification", "Two flows, one rule: no claim stronger than the pixels allow")

    def row(y, label, col, steps, wd, gx=0.18):
        sl.rect(0.55, y, 1.15, 0.62, fill=col, radius=0.08)
        sl.text(0.55, y, 1.15, 0.62, [label], size=13, bold=True, color=C["white"], align="c", anchor="m")
        x = 1.88
        for k, t in enumerate(steps):
            sl.rect(x, y, wd, 0.62, fill=C["white"], line=C["line"], radius=0.08, lw=0.75)
            sl.text(x + 0.04, y, wd - 0.08, 0.62, [t], size=11.5, align="c", anchor="m", margin=0.02)
            if k < len(steps) - 1:
                sl.arrow(x + wd + 0.01, y + 0.31, x + wd + gx - 0.01, y + 0.31, color=C["brand"])
            x += wd + gx
        return x
    row(1.4, "Register", C["ink2"], ["Upload", "Validate, clean", "Six fingerprints", "Hash chain", "Bitcoin timestamp", "Certificate + QR"],
        (12.78 - 1.88 - 5 * 0.18) / 6)
    xe = row(2.18, "Check", C["brand"], ["Upload suspect", "Search own works", "Line up", "Compare pixels"], 1.5)
    dx = xe - 0.04
    sl.rect(dx, 2.05, 0.9, 0.9, fill=C["white"], line=C["ink2"], lw=1.25, shape=MSO_SHAPE.DIAMOND)
    sl.text(dx, 2.05, 0.9, 0.9, ["Pixels", "agree?"], size=10, bold=True, align="c", anchor="m", space=0)
    outs = [("Evidence", "pixel proof", C["brand_ink"], C["brand_soft"]), ("Lead", "lines up, pixels differ", C["amber"], C["amber_soft"]),
            ("Nothing", "does not line up", C["green"], C["green_soft"])]
    ox = dx + 1.08
    for k, (t, d, col, soft) in enumerate(outs):
        y = 2.06 + k * 0.31
        sl.rect(ox, y, 12.78 - ox, 0.27, fill=soft, radius=0.04)
        sl.text(ox + 0.06, y, 12.78 - ox - 0.1, 0.27, [[(t + "  ", {"bold": True, "color": col}), d]], size=10, anchor="m", margin=0.01)
        sl.arrow(dx + 0.9, 2.5, ox - 0.02, y + 0.13, color=col, lw=1.0)
    pats = [("Pipes and filters", "the six check stages", "one end-to-end model: each stage is testable, explainable, and a failure is visible"),
            ("Strategy + feature toggles", "detectors as plugins, each active or shadow", "shipping new detectors straight to users: measured first"),
            ("Immutable versioned configuration", "frozen rules file, hash stored per check", "thresholds in code: every result is reproducible"),
            ("Append-only log + external anchor", "hash-chained registry, OpenTimestamps", "a blockchain database: no tokens, cheap, still tamper-evident"),
            ("Asynchronous request-reply", "register and check jobs", "a blocking request: 4 s checks with live progress"),
            ("Bulkhead", "2 model runs, 4 candidates at a time", "unbounded threads: memory stays inside a 4 GB server"),
            ("Valet key", "signed, expiring image links", "public buckets, or streaming every image through the API"),
            ("Circuit breaker", "help assistant’s local LLM; never grades", "waiting on a slow model: the app never hangs")]
    cx = [0.55, 3.55, 6.55, 12.78]
    y = 3.15
    sl.rect(0.55, y, 12.23, 0.4, fill=C["ink2"], radius=0.06)
    for k, hd in enumerate(["Pattern", "Where", "Chosen over … because"]):
        sl.text(cx[k] + 0.1, y, cx[k + 1] - cx[k] - 0.15, 0.4, [hd], size=12, bold=True, color=C["white"], anchor="m")
    y += 0.45
    for k, (a, w_, why) in enumerate(pats):
        sl.rect(0.55, y, 12.23, 0.4, fill=C["white"] if k % 2 == 0 else C["slate_soft"], radius=0.04)
        sl.text(cx[0] + 0.1, y, cx[1] - cx[0] - 0.15, 0.4, [[(a, {"bold": True, "color": C["ink2"]})]], size=12, anchor="m", margin=0.02)
        sl.text(cx[1] + 0.1, y, cx[2] - cx[1] - 0.15, 0.4, [w_], size=11.5, color=C["muted"], anchor="m", margin=0.02)
        sl.text(cx[2] + 0.1, y, cx[3] - cx[2] - 0.15, 0.4, [why], size=11.5, anchor="m", margin=0.02)
        y += 0.42
    sl.save()

    # ---------------- 5. stack, security, scalability
    sl = b.Slide(prs, 5, "Open-source stack on a CPU. Security organised by threat, including someone registering your image first. Scalability honest. "
                         "The sealed test: what it covered, the confidence interval, where the misses went, and what it did not cover.")
    frame(sl, 5, "Technology stack, security and scalability", "Open source, secure by design, and already working")
    xs, ws = [0.55, 4.0, 9.45], [3.25, 5.25, 3.33]
    cols = [("Technology stack", C["brand_ink"], [("Web: ", "React, Vite"), ("API: ", "FastAPI (Python), MongoDB"), ("AI search: ", "CLIP, DINOv2 (CPU)"),
                                                  ("Proof: ", "OpenCV SIFT + MAGSAC"), ("Trust: ", "hash chain, OpenTimestamps, C2PA reader"),
                                                  ("Ops: ", "Docker, Caddy, GitHub Actions")], 12.5),
            ("Security, by threat", C["green"], [("Someone registers your image first: ", "the earliest record wins; registering a near-copy of another "
                                                  "creator\u2019s work is refused; a certificate proves the date, not authorship; a dispute flow is planned"),
                                                 ("Account takeover: ", "bcrypt, expiring tokens, email code, rate limits"),
                                                 ("Snooping: ", "checks search only your own works (tested)"),
                                                 ("Leaked links: ", "signed image links expire in 6 h"),
                                                 ("Malicious uploads: ", "size cap, decode and decompression-bomb checks"),
                                                 ("False accusation: ", "only pixel agreement is called evidence"),
                                                 ("Personal data: ", "only name and email; DPDP Act review and self-service deletion planned")], 12),
            ("Scalability", C["ink2"], [("Today: ", "one 4 GB server, about 4 s per check"), ("Measured: ", "890 \u2192 2,890 works, no slow-down"),
                                        ("Next: ", "fast first filter (SSCD), then a nearest-neighbour index beyond 5,000 works"),
                                        ("Then: ", "worker pool behind a queue, object storage")], 12.5)]
    for x, wd, (t, col, items, fs) in zip(xs, ws, cols):
        b.card(sl, x, 1.42, wd, 3.05)
        sl.text(x + 0.16, 1.48, wd - 0.32, 0.4, [t], size=15, bold=True, color=col)
        sl.text(x + 0.16, 1.88, wd - 0.32, 2.58, [{"runs": [(a, {"bold": True}), d], "bullet": True} for a, d in items], size=fs, space=3)
    head(sl, 0.55, 4.6, 12, "Sealed test: 1,400 checks on photos from 4 phones never used to build the system, run once", size=14)
    sig = [("151 of 160", "real WhatsApp + Facebook copies proved: 94.4% (95% CI 89.6\u201397.4%). WhatsApp 78/80, Facebook 73/80; the other 9 were Leads, none missed."),
           ("905 of 960", "scripted edits flagged (24 types: crops, rotations, filters, blur, JPEG, stickers, frames); 734 (76.5%) as pixel evidence."),
           ("0 of 2,000", "unrelated photos wrongly flagged (95% upper bound 0.15%)."),
           ("Built", "working prototype (register, check, evidence, certificate) and 173 automated tests.")]
    sw = (12.23 - 3 * 0.15) / 4
    for k, (a, d) in enumerate(sig):
        x = 0.55 + k * (sw + 0.15)
        sl.rect(x, 5.02, sw, 1.32, fill=C["brand_soft"], line="C7D7F5", radius=0.08, lw=0.75)
        sl.text(x + 0.12, 5.05, sw - 0.24, 1.27, [[(a, {"bold": True, "color": C["brand_ink"], "size": 15})], [d]], size=11, space=1)
    sl.text(0.55, 6.45, 12.23, 0.6, [[("Stated limits: ", {"bold": True, "color": C["amber"]}), "AI edits were tested on development data only. Near-identical "
                                      "frames shot seconds apart can match each other: 6 of 160 same-scene photos, and 3 platform checks that also matched a burst "
                                      "neighbour besides the true work."]], size=11, color=C["ink"])
    sl.save()

    os.makedirs(OUT, exist_ok=True)
    pptx_path = os.path.join(OUT, "TridentRound1_5slides.pptx")
    prs.save(pptx_path)
    pages = [Image.open(os.path.join(OUT, "preview", f"slide_{n}.png")).convert("RGB") for n in range(1, 6)]
    pdf_path = os.path.join(OUT, "TridentRound1_5slides.pdf")
    pages[0].save(pdf_path, save_all=True, append_images=pages[1:], resolution=220)
    print("written", pptx_path, "and", pdf_path)
    print("\n".join(b.WARN) if b.WARN else "no text overflow")


if __name__ == "__main__":
    main()
