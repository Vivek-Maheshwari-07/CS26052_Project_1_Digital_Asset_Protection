"""A short, non-technical 4-slide deck: cover, problem, tech stack, data.

    python docs/tools/build_short_4slides.py ASSET_DIR OUT_DIR

Reuses the drawing helpers of build_trident_round1.py (native editable PPTX + a font-accurate preview with an overflow check).
ASSET_DIR: real gate outputs (sticker_suspect.jpg, sticker_changes.jpg). Numbers: docs/report/FINAL_REPORT.md, docs/evaluation/BLIND_RESULTS.md."""
import os
import sys

ASSETS, OUT = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_trident_round1 as b  # noqa: E402  (module reads sys.argv[1:3] as ASSETS, OUT: same meaning)
from pptx import Presentation  # noqa: E402
from pptx.util import Inches  # noqa: E402

C, HEAD, W, H = b.C, b.HEAD, b.W, b.H
TEAM = "Aayush Malhotra (24CS051)  ·  Vivek Maheshwari (24CS050)  ·  Manav Lathiya (24CS048)"


def header(sl, n, kicker, title):
    sl.rect(0, 0, W, H, fill=C["bg"])
    sl.rect(0, 0, W, 0.09, fill=C["brand"])
    sl.text(0.6, 0.35, 8, 0.34, [[(kicker.upper(), {"bold": True, "color": C["brand"]})]], size=12)
    sl.text(10.2, 0.35, 2.55, 0.34, [[("Provenance", {"bold": True}), (f"  ·  {n} / 4", {"color": C["muted"]})]], size=12, align="r")
    sl.text(0.6, 0.72, 12.1, 0.8, [title], size=30, face=HEAD, bold=True, color=C["ink2"])


def main():
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)
    prs.core_properties.title = "Provenance: short overview"
    prs.core_properties.author = "Team CS26052"

    # 1. cover
    sl = b.Slide(prs, 1, "Introduce the project in one line: we help creators prove a copy is theirs, and we show the proof as pictures.")
    sl.rect(0, 0, W, H, fill=C["ink2"])
    sl.rect(0, 0, 0.18, H, fill=C["brand"])
    sl.text(0.8, 1.0, 6.4, 0.4, [[("DIGITAL ASSET PROVENANCE", {"bold": True, "color": "93B4F8"})]], size=14)
    sl.text(0.8, 1.5, 6.4, 1.2, ["Provenance"], size=54, face=HEAD, bold=True, color=C["white"])
    sl.text(0.8, 2.75, 6.2, 1.3, ["Prove a copy is yours, with pixels anyone can check."], size=24, color="DCE6F5")
    sl.text(0.8, 4.65, 6.4, 1.7, [TEAM.replace("  ·  ", "\n").split("\n")[0], TEAM.split("  ·  ")[1], TEAM.split("  ·  ")[2],
                                  [("Mentor: Prof. Pinal M. Hansora", {"color": "93B4F8"})]], size=14, color=C["white"], space=3)
    sl.text(0.8, 6.55, 6.4, 0.4, [[("CSE, CSPIT, CHARUSAT  ·  Group CS26052  ·  5 December 2026", {"color": "93A3B8"})]], size=11)
    iw = 2.55
    _, ih = sl.image(os.path.join(ASSETS, "sticker_suspect.jpg"), 7.55, 2.05, w=iw)
    sl.image(os.path.join(ASSETS, "sticker_changes.jpg"), 7.55 + iw + 0.15, 2.05, w=iw)
    sl.text(7.55, 2.05 + ih + 0.08, iw, 0.32, [[("A reposted copy", {"color": "DCE6F5"})]], size=11)
    sl.text(7.55 + iw + 0.15, 2.05 + ih + 0.08, iw, 0.32, [[("What our system found", {"color": "DCE6F5"})]], size=11)
    sl.text(7.55, 2.05 + ih + 0.45, 2 * iw + 0.15, 0.7, [[("The red marks show exactly what was added: a sticker and a watermark. "
                                                           "Everything else matches the original.", {"color": "93A3B8"})]], size=11)
    sl.save()

    # 2. problem
    sl = b.Slide(prs, 2, "Images get copied and edited everywhere. Edits hide the copy, and a similarity score is not proof. "
                         "Our answer: register the original, check a suspect, and see the proof.")
    header(sl, 2, "Problem statement", "Your photo gets copied. Can you prove it’s yours?")
    cards = [("Copies are everywhere", "An estimated 2.5 billion images are used online without a licence every day.", "Copytrack estimate, 2018 data"),
             ("Edits hide the copy", "A crop, a filter, a screenshot, a WhatsApp share or an AI edit is enough to fool simple checks.", ""),
             ("“92% similar” is not proof", "Search tools give a number. In a dispute you have to show why it is a copy.", "")]
    for k, (t, d, src) in enumerate(cards):
        x = 0.6 + k * 4.1
        b.card(sl, x, 1.85, 3.9, 2.35)
        sl.text(x + 0.22, 1.97, 3.5, 0.5, [t], size=18, bold=True, color=C["ink2"])
        sl.text(x + 0.22, 2.52, 3.5, 1.3, [d], size=15)
        if src:
            sl.text(x + 0.22, 3.8, 3.5, 0.32, [src], size=10, color=C["muted"])
    sl.rect(0.6, 4.5, 12.1, 2.45, fill=C["white"], line="C7D7F5", radius=0.12, lw=0.75)
    sl.text(0.85, 4.62, 11.6, 0.45, [[("Our answer", {"bold": True, "color": C["brand_ink"]})]], size=18)
    steps = [("1", "Register", "your original and get a dated, tamper-proof certificate."),
             ("2", "Check", "a suspected copy against your own works."),
             ("3", "See the proof:", "the copy is lined up with your original and compared pixel by pixel.")]
    for k, (n, t, d) in enumerate(steps):
        x = 0.85 + k * 3.95
        sl.rect(x, 5.2, 0.5, 0.5, fill=C["brand"], radius=0.25)
        sl.text(x, 5.2, 0.5, 0.5, [n], size=16, bold=True, color=C["white"], align="c", anchor="m", margin=0)
        sl.text(x + 0.62, 5.13, 3.2, 1.0, [[(t + " ", {"bold": True}), d]], size=14)
    sl.text(0.85, 6.3, 11.6, 0.5, [[("Result: ", {"bold": True}), ("Evidence", {"bold": True, "color": C["brand_ink"]}),
                                    " (the pixels prove it), ", ("Lead", {"bold": True, "color": C["amber"]}), " (looks related, needs a human look) or ",
                                    ("Nothing", {"bold": True, "color": C["green"]}), ". Never “proof” unless the pixels agree."]], size=14)
    sl.save()

    # 3. tech stack
    sl = b.Slide(prs, 3, "Walk the six boxes left to right: clean the image, find the likely original, line the two up, compare the pixels, "
                         "give a grade, show the proof. Then the four groups of tools underneath.")
    header(sl, 3, "Tech stack", "How a check works, and what it is built with")
    flow = [("Clean", "fix rotation, borders"), ("Find", "AI picks the likely original"), ("Line up", "match points between images"),
            ("Compare", "pixel by pixel"), ("Grade", "Evidence, Lead or Nothing"), ("Show proof", "overlay, heat-map, changes")]
    fw, gap = 1.87, 0.18
    for k, (t, d) in enumerate(flow):
        x = 0.6 + k * (fw + gap)
        sl.rect(x, 1.8, fw, 1.2, fill=C["brand"] if k in (2, 3) else C["white"], line=None if k in (2, 3) else C["line"], radius=0.1, lw=0.75)
        col = C["white"] if k in (2, 3) else C["ink2"]
        sl.text(x + 0.08, 1.88, fw - 0.16, 0.42, [t], size=16, bold=True, color=col, align="c")
        sl.text(x + 0.08, 2.32, fw - 0.16, 0.62, [d], size=12, color=C["white"] if k in (2, 3) else C["muted"], align="c")
        if k < len(flow) - 1:
            sl.arrow(x + fw + 0.01, 2.4, x + fw + gap - 0.01, 2.4, color=C["brand"], lw=2)
    sl.text(0.6, 3.08, 12.1, 0.35, [[("The blue steps are what makes it proof, not just a guess.", {"color": C["muted"]})]], size=12, align="c")
    groups = [("Website", ["React", "Vite"], "What you see and click."),
              ("Server", ["FastAPI (Python)", "MongoDB"], "Runs the checks and stores the records."),
              ("Finding and proving", ["CLIP and DINOv2 (AI)", "SIFT + MAGSAC (OpenCV)"], "AI finds the original; geometry lines the copy up."),
              ("Trust", ["Hash chain + Bitcoin timestamp", "PDF certificate with QR"], "A dated record that cannot be changed quietly.")]
    gw = (12.1 - 3 * 0.2) / 4
    for k, (t, tools, why) in enumerate(groups):
        x = 0.6 + k * (gw + 0.2)
        b.card(sl, x, 3.75, gw, 2.75)
        sl.text(x + 0.2, 3.87, gw - 0.4, 0.45, [t], size=17, bold=True, color=C["brand_ink"])
        sl.text(x + 0.2, 4.4, gw - 0.4, 1.0, [{"runs": [tl], "bullet": True} for tl in tools], size=14, space=6)
        sl.rect(x + 0.2, 5.45, gw - 0.4, 0.012, fill=C["line"])
        sl.text(x + 0.2, 5.55, gw - 0.4, 0.9, [why], size=13, color=C["muted"])
    sl.save()

    # 4. data
    sl = b.Slide(prs, 4, "We tested on our own photos and on public datasets, then ran a sealed test once on phones we had never seen. "
                         "Big numbers on top, what is still hard at the bottom.")
    header(sl, 4, "Data", "Tested on thousands of images, including a sealed test")
    tested = [("100", "original photos and artworks of our own, 18 kinds"), ("1,200", "edited copies: crops, rotations, filters, blur, screenshots"),
              ("1,400", "checks in a sealed test on 4 phones we had never seen"), ("2,000", "unrelated photos that must never be flagged")]
    tw = (12.1 - 3 * 0.2) / 4
    for k, (n, d) in enumerate(tested):
        x = 0.6 + k * (tw + 0.2)
        b.card(sl, x, 1.75, tw, 1.55)
        sl.text(x + 0.2, 1.82, tw - 0.4, 0.6, [n], size=28, face=HEAD, bold=True, color=C["ink2"])
        sl.text(x + 0.2, 2.42, tw - 0.4, 0.85, [d], size=13, color=C["muted"])
    sl.text(0.6, 3.5, 12.1, 0.42, [[("What we found in the sealed test", {"bold": True, "color": C["brand_ink"]})]], size=17)
    res = [("151 of 160", "real WhatsApp and Facebook copies proved"), ("0 of 2,000", "unrelated photos wrongly flagged"),
           ("105 of 120", "pictures hidden inside a collage found"), ("4 seconds", "for a check on an ordinary laptop")]
    for k, (n, d) in enumerate(res):
        x = 0.6 + k * (tw + 0.2)
        sl.rect(x, 3.98, tw, 1.55, fill=C["brand_soft"], line="C7D7F5", radius=0.1, lw=0.75)
        sl.text(x + 0.2, 4.05, tw - 0.4, 0.6, [n], size=28, face=HEAD, bold=True, color=C["brand_ink"])
        sl.text(x + 0.2, 4.65, tw - 0.4, 0.85, [d], size=13)
    sl.rect(0.6, 5.75, 12.1, 1.15, fill=C["amber_soft"], line="F2D49B", radius=0.1, lw=0.75)
    sl.text(0.85, 5.8, 11.6, 1.05, [[("Still hard, and we say so: ", {"bold": True, "color": C["amber"]}),
                                     "heavy blur, print-and-scan and big AI edits get a “lead”, not proof. Two photos taken seconds apart "
                                     "can look like a copy (6 of 160)."]], size=14, anchor="m")
    sl.save()

    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, "Provenance_Short_Overview.pptx")
    prs.save(out)
    print("written", out)
    print("\n".join(b.WARN) if b.WARN else "no text overflow")


if __name__ == "__main__":
    main()
