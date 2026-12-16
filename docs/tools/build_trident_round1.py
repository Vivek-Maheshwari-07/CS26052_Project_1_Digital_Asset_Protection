"""ActTrident AI Hackathon 2026, Round 1: the architecture deck, a cover plus 7 slides (TridentRound1.pptx).

    python docs/tools/build_trident_round1.py ASSET_DIR OUT_DIR

ASSET_DIR holds the real gate outputs used on slide 1 (made from dataset_external/final_test with the frozen v2.0.0 gate).
Writes OUT_DIR/TridentRound1.pptx (native, editable shapes and text, speaker notes) and OUT_DIR/preview/slide_N.png, a
preview drawn with the same layout and the real Calibri/Cambria metrics, which also reports any text that would overflow
its box. Every number on the slides comes from the stored results (docs/evaluation/BLIND_RESULTS.md, docs/report/FINAL_REPORT.md,
docs/evaluation/FLAW_CATALOGUE.md, backend/app/gate/config_v2.yaml) or from a cited public source listed in the slide footers."""
import os
import sys

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Emu, Inches, Pt

ASSETS, OUT = sys.argv[1], sys.argv[2]
W, H = 13.333, 7.5
DPI = 150
C = dict(bg="F4F8FB", white="FFFFFF", ink="1E293B", ink2="0F172A", muted="52667A", line="CBD5E1", brand="2563EB", brand_ink="1D4ED8",
         brand_soft="E6EEFC", amber="B45309", amber_soft="FEF3C7", green="15803D", green_soft="DCFCE7", red="B91C1C", slate_soft="EEF2F6")
HEAD, BODY = "Cambria", "Calibri"
FONTS = {(HEAD, True): r"C:\Windows\Fonts\cambriab.ttf", (HEAD, False): r"C:\Windows\Fonts\cambria.ttc",
         (BODY, True): r"C:\Windows\Fonts\calibrib.ttf", (BODY, False): r"C:\Windows\Fonts\calibri.ttf"}
_font_cache = {}
WARN = []


def pil_font(face, bold, size_pt):
    key = (face, bold, size_pt)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(FONTS[(face, bold)], max(1, round(size_pt / 72 * DPI)))
    return _font_cache[key]


def rgb(hexs):
    return tuple(int(hexs[i:i + 2], 16) for i in (0, 2, 4))


def P(x):
    return round(x * DPI)


class Slide:
    """One slide drawn twice: into python-pptx and into a PIL preview with the same coordinates (inches)."""

    def __init__(self, prs, n, notes):
        self.s = prs.slides.add_slide(prs.slide_layouts[6])
        self.n = n
        self.idx = len(prs.slides)  # position in the file (the cover is 1), used for the preview file name
        self.img = Image.new("RGB", (P(W), P(H)), rgb(C["white"]))
        self.d = ImageDraw.Draw(self.img)
        self.s.notes_slide.notes_text_frame.text = notes

    # ----- shapes
    def rect(self, x, y, w, h, fill=None, line=None, radius=0.0, lw=1.0, shape=None):
        kind = shape or (MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE)
        sh = self.s.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
        sh.shadow.inherit = False
        if radius and kind == MSO_SHAPE.ROUNDED_RECTANGLE:
            sh.adjustments[0] = min(0.5, radius / min(w, h))
        if fill:
            sh.fill.solid(); sh.fill.fore_color.rgb = RGBColor.from_string(fill)
        else:
            sh.fill.background()
        if line:
            sh.line.color.rgb = RGBColor.from_string(line); sh.line.width = Pt(lw)
        else:
            sh.line.fill.background()
        sh.text_frame.text = ""
        box = [P(x), P(y), P(x + w), P(y + h)]
        if kind == MSO_SHAPE.DIAMOND:
            cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
            self.d.polygon([(cx, box[1]), (box[2], cy), (cx, box[3]), (box[0], cy)], fill=rgb(fill) if fill else None,
                           outline=rgb(line) if line else None)
        elif radius:
            self.d.rounded_rectangle(box, radius=P(radius), fill=rgb(fill) if fill else None, outline=rgb(line) if line else None,
                                     width=max(1, round(lw / 72 * DPI)))
        else:
            self.d.rectangle(box, fill=rgb(fill) if fill else None, outline=rgb(line) if line else None, width=max(1, round(lw / 72 * DPI)))
        return sh

    def arrow(self, x1, y1, x2, y2, color="7F90A4", lw=1.5, head=True):
        cn = self.s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
        cn.line.color.rgb = RGBColor.from_string(color); cn.line.width = Pt(lw)
        if head:
            ln = cn.line._get_or_add_ln()
            tail = OxmlElement("a:tailEnd"); tail.set("type", "triangle"); tail.set("w", "med"); tail.set("len", "med")
            ln.append(tail)
        self.d.line([P(x1), P(y1), P(x2), P(y2)], fill=rgb(color), width=max(1, round(lw / 72 * DPI)))
        if head:
            import math
            a = math.atan2(P(y2) - P(y1), P(x2) - P(x1)); s = P(0.09)
            pts = [(P(x2), P(y2)), (P(x2) - s * math.cos(a - 0.45), P(y2) - s * math.sin(a - 0.45)),
                   (P(x2) - s * math.cos(a + 0.45), P(y2) - s * math.sin(a + 0.45))]
            self.d.polygon(pts, fill=rgb(color))

    def image(self, path, x, y, w=None, h=None):
        im = Image.open(path)
        ar = im.width / im.height
        if w and not h:
            h = w / ar
        elif h and not w:
            w = h * ar
        self.s.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
        self.img.paste(im.convert("RGB").resize((P(w), P(h)), Image.LANCZOS), (P(x), P(y)))
        return w, h

    # ----- text
    def text(self, x, y, w, h, paras, size=12, color=None, face=BODY, bold=False, align="l", anchor="t", margin=0.04, space=4, name=""):
        """paras: list of paragraphs; a paragraph is a str, or a list of runs (str or (str, {bold,color,size,face,italic})),
        or a dict {"runs": ..., "bullet": True, "size": n, "align": "c", "space": pt}."""
        color = color or C["ink"]
        tb = self.s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = True; tf.auto_size = MSO_AUTO_SIZE.NONE
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(margin)
        tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
        norm = []
        for p in paras:
            if isinstance(p, dict):
                runs = p["runs"]; opt = p
            else:
                runs = p; opt = {}
            if isinstance(runs, str):
                runs = [runs]
            runs = [(r, {}) if isinstance(r, str) else r for r in runs]
            norm.append((runs, opt))
        # pptx
        for i, (runs, opt) in enumerate(norm):
            para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            para.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[opt.get("align", align)]
            para.space_after = Pt(opt.get("space", space))
            psize = opt.get("size", size)
            if opt.get("bullet"):
                pPr = para._p.get_or_add_pPr()
                pPr.set("marL", str(Emu(Inches(0.17)))); pPr.set("indent", str(-Emu(Inches(0.17))))
                bf = OxmlElement("a:buFont"); bf.set("typeface", "Arial")
                bc = OxmlElement("a:buChar"); bc.set("char", "\u2022")
                pPr.append(bf); pPr.append(bc)
            for txt, ro in runs:
                r = para.add_run(); r.text = txt
                f = r.font; f.size = Pt(ro.get("size", psize)); f.bold = ro.get("bold", bold); f.italic = ro.get("italic", False)
                f.name = ro.get("face", face); f.color.rgb = RGBColor.from_string(ro.get("color", color))
        # preview + overflow check
        inner_w = P(w - 2 * margin)
        lines_all = []  # (line tokens, para opt, line height px)
        total = 0
        for runs, opt in norm:
            psize = opt.get("size", size)
            indent = P(0.17) if opt.get("bullet") else 0
            tokens = []
            for txt, ro in runs:
                fnt = pil_font(ro.get("face", face), ro.get("bold", bold), ro.get("size", psize))
                col = rgb(ro.get("color", color))
                parts = txt.split(" ")
                for k, part in enumerate(parts):
                    tokens.append((part + (" " if k < len(parts) - 1 else ""), fnt, col))
            lines, cur, cw = [], [], indent
            for tok in tokens:
                tw = tok[1].getlength(tok[0])
                if cur and cw + tok[1].getlength(tok[0].rstrip()) > inner_w:
                    lines.append(cur); cur, cw = [], indent
                cur.append(tok); cw += tw
            if cur:
                lines.append(cur)
            lh = max((t[1].size for ln in lines for t in ln), default=P(psize / 72)) * 1.2
            for li, ln in enumerate(lines):
                lines_all.append((ln, opt, lh, li == 0, indent))
                total += lh
            total += opt.get("space", space) / 72 * DPI
        total -= (norm[-1][1].get("space", space) / 72 * DPI) if norm else 0
        avail = P(h - 2 * margin)
        if total > avail + 1:
            snippet = "".join(t[0] for t in lines_all[0][0])[:50] if lines_all else ""
            WARN.append(f"slide {self.n}: text overflows by {(total - avail) / DPI:.2f} in ({name or snippet!r})")
        yy = P(y + margin) + ({"t": 0, "m": max(0, (avail - total) / 2), "b": max(0, avail - total)}[anchor])
        for ln, opt, lh, first, indent in lines_all:
            lw_ = sum(t[1].getlength(t[0]) for t in ln)
            al = opt.get("align", align)
            xx = P(x + margin) + indent + {"l": 0, "c": (inner_w - indent - lw_) / 2, "r": inner_w - indent - lw_}[al]
            if opt.get("bullet") and first:
                self.d.text((P(x + margin), yy + lh * 0.1), "\u2022", font=ln[0][1], fill=ln[0][2])
            for tok, fnt, col in ln:
                self.d.text((xx, yy + lh * 0.1), tok, font=fnt, fill=col)
                xx += fnt.getlength(tok)
            yy += lh
            if ln is lines_all[-1][0] or False:
                pass
        return tb

    # ----- common frame
    def frame(self, kicker, title, sources):
        self.rect(0, 0, W, H, fill=C["bg"])
        self.rect(0, 0, W, 0.09, fill=C["brand"])
        self.text(0.55, 0.28, 9.5, 0.32, [[(f"{self.n} / 7   ", {"bold": True, "color": C["brand"]}), (kicker.upper(), {"bold": True, "color": C["brand"]})]],
                  size=11, name="kicker")
        self.text(10.2, 0.28, 2.6, 0.32, [[("Provenance", {"bold": True}), ("  \u00b7  Team CS26052", {"color": C["muted"]})]], size=11, align="r",
                  name="brand")
        self.text(0.55, 0.62, 12.25, 0.62, [title], size=25, face=HEAD, bold=True, color=C["ink2"], name="title")
        self.rect(0.55, 7.04, 12.23, 0.012, fill=C["line"])
        self.text(0.55, 7.07, 12.25, 0.38, [sources], size=8.5, color=C["muted"], margin=0.02, name="sources")

    def save(self):
        os.makedirs(os.path.join(OUT, "preview"), exist_ok=True)
        self.img.save(os.path.join(OUT, "preview", f"slide_{self.idx}.png"))


def card(sl, x, y, w, h, fill=None, line=None):
    return sl.rect(x, y, w, h, fill=fill or C["white"], line=line or C["line"], radius=0.1, lw=0.75)


def stat(sl, x, y, w, h, big, label, color, fill=None):
    card(sl, x, y, w, h, fill=fill)
    sl.text(x + 0.14, y + 0.08, w - 0.28, 0.5, [big], size=22, face=HEAD, bold=True, color=color, name="stat " + big)
    sl.text(x + 0.14, y + 0.6, w - 0.28, h - 0.66, [label], size=10.5, color=C["ink"], name="stat label " + big)


def main():
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)
    prs.core_properties.title = "TridentRound1: Provenance, evidence-graded copy checks for creators"
    prs.core_properties.author = "Team CS26052 (Aayush Malhotra, Vivek Maheshwari, Manav Lathiya)"

    # ------------------------------------------------------------------ cover
    sl = Slide(prs, 0, (
        "Provenance, by Team CS26052, for the AI-powered Cybersecurity track. In one line: when an image is stolen, reposted or AI-edited, "
        "we produce evidence a person can check, not a similarity score. The picture is real output of our system: a reposted copy with a sticker "
        "and watermark added, and the regions our pipeline found changed. The next seven slides follow the seven mandatory items in order."))
    sl.rect(0, 0, W, H, fill=C["bg"])
    sl.rect(0, 0, W, 0.09, fill=C["brand"])
    sl.text(0.75, 0.55, 7.0, 0.34, [[("ActTrident AI Hackathon 2026", {"bold": True, "color": C["brand"]}),
                                     ("  ·  Round 1: idea and system architecture", {"color": C["muted"]})]], size=12, name="event")
    sl.rect(0.75, 1.2, 3.55, 0.42, fill=C["brand"], radius=0.21)
    sl.text(0.75, 1.2, 3.55, 0.42, [[("TRACK  ", {"bold": True, "size": 10}), ("AI-powered Cybersecurity", {"bold": True})]], size=13,
            color=C["white"], align="c", anchor="m", margin=0, name="track")
    sl.text(0.75, 1.9, 6.4, 1.0, ["Provenance"], size=54, face=HEAD, bold=True, color=C["ink2"], name="cover title")
    sl.text(0.75, 2.95, 7.1, 1.0, ["AI-powered evidence for stolen and tampered images"], size=21, face=HEAD, color=C["brand_ink"], name="cover sub")
    sl.text(0.75, 3.7, 6.6, 1.3, [
        "Register an original in a tamper-evident, Bitcoin-timestamped record. Check a suspected copy: our AI pipeline aligns it onto the "
        "original, compares the pixels and grades it Evidence, Lead or Nothing, with proof a person can verify."], size=13, name="cover pitch")
    cov = [("151 / 160", "social-media copies shown as evidence"), ("0 / 2,000", "unrelated photos wrongly claimed"), ("4.2 s", "median check, laptop CPU")]
    for k, (big, lab) in enumerate(cov):
        x = 0.75 + k * 2.1
        card(sl, x, 5.35, 1.98, 0.95)
        sl.text(x + 0.1, 5.39, 1.8, 0.42, [big], size=18, face=HEAD, bold=True, color=C["brand_ink"])
        sl.text(x + 0.1, 5.78, 1.8, 0.5, [lab], size=9.5, color=C["muted"])
    sl.text(0.75, 6.55, 7.2, 0.6, [[("Team CS26052", {"bold": True}), "  ·  Aayush Malhotra, Vivek Maheshwari, Manav Lathiya"],
                                   [("CSE, CSPIT, CHARUSAT", {"color": C["muted"]})]], size=11.5, space=1, name="team")
    iw = 4.5
    _, ih = sl.image(os.path.join(ASSETS, "sticker_suspect.jpg"), 8.05, 1.2, w=iw)
    sl.text(8.05, 1.2 + ih + 0.03, iw, 0.28, ["Suspected copy: reposted with a sticker and watermark"], size=9.5, color=C["muted"])
    y2 = 1.2 + ih + 0.4
    _, ih2 = sl.image(os.path.join(ASSETS, "sticker_changes.jpg"), 8.05, y2, w=iw)
    sl.text(8.05, y2 + ih2 + 0.03, iw, 0.5, [[("What our pipeline found: ", {"bold": True, "color": C["ink2"]}),
                                             "the changed regions, marked in red on the aligned copy"]], size=9.5, color=C["muted"])
    sl.save()

    # ------------------------------------------------------------------ 1. problem and solution
    sl = Slide(prs, 1, (
        "Problem, framed as a digital-trust problem: once an image is stolen, reposted or AI-edited, its owner has no trustworthy way to show "
        "it was theirs or what was changed. Images are reused without permission at enormous scale, and AI editing makes it worse. Two new laws (EU AI Act "
        "Article 50, India's IT Amendment Rules 2026) now require AI content to be labelled, so provenance is becoming a compliance need. "
        "Existing tools give a similarity number; in a dispute you need to show why something is a copy. Our solution registers the "
        "original with a dated, tamper-evident record and, for a suspect, aligns it onto the original and compares pixels, then grades "
        "the result Evidence, Lead or Nothing with images anyone can check. The picture is real output from our system. The numbers "
        "at the bottom are from a sealed test on photos from four phones never used in development, run once, including the stated limit."))
    sl.frame("Problem statement and proposed solution", "Stolen and AI-edited images break digital trust; a score isn\u2019t proof",
             "Sources: Copytrack Global Infringement Report 2019 (estimate from 2018 data); EU AI Act, Regulation (EU) 2024/1689, Art. 50; "
             "MeitY IT (Intermediary Guidelines) Amendment Rules 2026, notified 10 Feb 2026. Results: our sealed test, docs/evaluation/BLIND_RESULTS.md.")
    sl.text(0.55, 1.38, 5.6, 0.34, ["The problem"], size=14, bold=True, color=C["brand_ink"])
    stat(sl, 0.55, 1.75, 5.6, 1.12, "2.5 billion images a day",
         "estimated to be used online without a licence (Copytrack, 2018 data, extrapolated from crawler and user data).", C["ink2"])
    stat(sl, 0.55, 2.97, 5.6, 1.32, "Labelling is now law",
         "EU AI Act Art. 50: AI-generated images must be machine-detectable (from 2 Aug 2026). India's IT Amendment Rules 2026 "
         "require labels on synthetic content (in force 20 Feb 2026).", C["amber"], fill=C["amber_soft"])
    stat(sl, 0.55, 4.39, 5.6, 1.12, "A score is not proof",
         "Reverse search and copy-detection models return a number. A dispute asks \u201cshow me why it is a copy\u201d.", C["red"])
    sl.text(6.45, 1.38, 6.3, 0.34, ["Our solution: Provenance"], size=14, bold=True, color=C["brand_ink"])
    sl.text(6.45, 1.72, 6.33, 0.9, [[("Register", {"bold": True}), " an original in a tamper-evident record: hash-chained, Bitcoin-timestamped. ",
                                     ("Check", {"bold": True}), " a suspect: AI aligns it onto your original, compares it pixel by pixel and grades it ",
                                     ("Evidence", {"bold": True, "color": C["brand_ink"]}), " / ", ("Lead", {"bold": True, "color": C["amber"]}),
                                     " / ", ("Nothing", {"bold": True, "color": C["green"]}), ", with the proof images."]], size=12)
    iw = 3.1
    _, ih = sl.image(os.path.join(ASSETS, "sticker_suspect.jpg"), 6.45, 2.68, w=iw)
    sl.image(os.path.join(ASSETS, "sticker_changes.jpg"), 6.45 + iw + 0.13, 2.68, w=iw)
    sl.text(6.45, 2.68 + ih + 0.04, iw, 0.3, ["Reposted copy (sticker + watermark)"], size=9.5, color=C["muted"])
    sl.text(6.45 + iw + 0.13, 2.68 + ih + 0.04, iw, 0.3, ["Gate output: changed regions"], size=9.5, color=C["muted"])
    sl.text(6.45, 2.68 + ih + 0.32, 6.33, 0.62,
            ["Real output of the frozen v2.0.0 gate. The untouched pixels match; the sticker pushes the 90th-percentile difference to "
             "22/255 (limit 20), so it is graded a Lead for review, not proof. The system errs towards caution."], size=10, color=C["ink"])
    y0 = 5.68
    sl.text(0.55, y0 - 0.06, 12.2, 0.3, [[("Sealed test", {"bold": True}), "  \u00b7  1,400 checks on photos from 4 phones never seen in development, "
                                           "expectations checksummed before the run, run once, no tuning after"]], size=10.5, color=C["muted"])
    nums = [("151 / 160", "real Facebook and WhatsApp copies shown as pixel evidence"), ("0 / 2,000", "unrelated photos wrongly claimed (95% bound \u2264 0.15%)"),
            ("105 / 120", "collages and picture-in-picture: original found"), ("4.16 s", "median check time on a laptop CPU")]
    bw = (12.23 - 3 * 0.12 - 2.75) / 4
    for k, (big, lab) in enumerate(nums):
        x = 0.55 + k * (bw + 0.12)
        card(sl, x, y0 + 0.26, bw, 1.0, fill=C["white"])
        sl.text(x + 0.1, y0 + 0.3, bw - 0.2, 0.42, [big], size=19, face=HEAD, bold=True, color=C["brand_ink"])
        sl.text(x + 0.1, y0 + 0.7, bw - 0.2, 0.55, [lab], size=9.5)
    x = 0.55 + 4 * (bw + 0.12)
    card(sl, x, y0 + 0.26, 12.78 - x, 1.0, fill=C["amber_soft"], line="F2D49B")
    sl.text(x + 0.1, y0 + 0.3, 12.78 - x - 0.2, 0.95, [[("Stated limit: ", {"bold": True, "color": C["amber"]}),
                                                         "6 / 160 near-identical frames taken 0\u20133 s apart look like copies at pixel level."]], size=9.5)
    sl.save()

    # ------------------------------------------------------------------ 2. product-market fit
    sl = Slide(prs, 2, (
        "Our first users are independent illustrators and photographers: they need a dated record and a report they can attach to a takedown. "
        "Next are reviewers at agencies, marketplaces and platforms, who need leads kept apart from proof, and compliance teams facing the new AI-labelling "
        "rules. We do not replace web monitoring or Content Credentials: we produce the evidence they lack, and read C2PA when it survives. "
        "The SSCD numbers are measured by us on the sealed test. We are honest that we have no paying users yet; the go-to-market is a proposal "
        "and the next step is interviews and a pilot."))
    sl.frame("Product-market fit and target audience", "Built for the people who have to prove it: creators first, reviewers next",
             "Sources: Goldman Sachs Research (2023), \u201cThe creator economy could approach half a trillion dollars by 2027\u201d (a total-addressable-market "
             "projection). SSCD and collage numbers: our sealed test, docs/report/FINAL_REPORT.md section 4. Competitor descriptions are of their primary purpose.")
    personas = [
        ("Independent creators (primary)", "Illustrators and photographers whose work is reposted, cropped, filtered or AI-edited.",
         "A dated record of priority and a report to attach to a takedown request."),
        ("Rights reviewers", "Agencies, marketplaces and platform trust-and-safety teams triaging infringement claims.",
         "Explainable, graded matches, with leads kept apart from proof."),
        ("Compliance and newsrooms", "Teams facing AI-labelling rules (EU AI Act Art. 50, India SGI rules).",
         "Read signed C2PA / IPTC declarations and check derivation from a registered source."),
    ]
    sl.text(0.55, 1.38, 4.6, 0.34, ["Who it is for"], size=14, bold=True, color=C["brand_ink"])
    for k, (t, who, need) in enumerate(personas):
        y = 1.76 + k * 1.24
        card(sl, 0.55, y, 4.6, 1.14)
        sl.text(0.69, y + 0.06, 4.35, 0.32, [t], size=12.5, bold=True, color=C["ink2"])
        sl.text(0.69, y + 0.36, 4.35, 0.78, [who, [("Needs: ", {"bold": True, "color": C["brand_ink"]}), need]], size=10, space=2)
    card(sl, 0.55, 5.52, 4.6, 1.38, fill=C["brand_soft"], line="C7D7F5")
    sl.text(0.69, 5.57, 4.35, 0.42, [[("$250 bn \u2192 $480 bn", {"face": HEAD, "bold": True, "size": 19, "color": C["brand_ink"]})]], size=19)
    sl.text(0.69, 5.98, 4.35, 0.9, ["Creator-economy total addressable market, 2023 to 2027 (Goldman Sachs Research projection). "
                                    "Image provenance is a tool layer inside it, not the whole market."], size=10)
    sl.text(5.45, 1.38, 7.3, 0.34, ["Where we sit among existing tools"], size=14, bold=True, color=C["brand_ink"])
    rows = [("Reverse image search", "Google Lens, TinEye", "Finds look-alikes across the web", "A lead, not proof; no private registry"),
            ("Monitoring and recovery", "Pixsy, Copytrack", "Crawl the web, pursue licence fees", "Complementary: we supply the evidence pack"),
            ("Content Credentials", "C2PA", "Signs provenance at creation", "Lost when metadata is stripped; we read it when present"),
            ("Copy-detection model", "SSCD (Meta)", "Fast \u201crelated or not\u201d score", "Sealed test: 49.2% found at 1% false positives, 0% of collages"),
            ("Provenance (ours)", "", "Private registry, graded pixel proof, dated record", "Slower (about 4 s); cannot link fully regenerated images")]
    cx = [5.45, 7.7, 9.85, 12.78]
    y = 1.76
    sl.rect(5.45, y, 7.33, 0.36, fill=C["ink2"], radius=0.06)
    for k, hd in enumerate(["Approach", "What it does", "Gap or relation to us"]):
        sl.text(cx[k] + 0.08, y + 0.03, cx[k + 1] - cx[k] - 0.12, 0.32, [hd], size=10.5, bold=True, color=C["white"])
    y += 0.42
    for k, (a, ex, does, gap) in enumerate(rows):
        ours = k == len(rows) - 1
        hgt = 0.57
        sl.rect(5.45, y, 7.33, hgt, fill=C["brand_soft"] if ours else (C["white"] if k % 2 == 0 else C["slate_soft"]), radius=0.05,
                line="C7D7F5" if ours else None, lw=0.75)
        sl.text(cx[0] + 0.08, y + 0.04, cx[1] - cx[0] - 0.12, hgt - 0.06, [[(a, {"bold": True})]] + ([[(ex, {"color": C["muted"]})]] if ex else []),
                size=10.5, space=0)
        sl.text(cx[1] + 0.08, y + 0.04, cx[2] - cx[1] - 0.12, hgt - 0.06, [does], size=10.5)
        sl.text(cx[2] + 0.08, y + 0.04, cx[3] - cx[2] - 0.12, hgt - 0.06, [gap], size=10.5, bold=ours, color=C["brand_ink"] if ours else C["ink"])
        y += hgt + 0.06
    card(sl, 5.45, 5.52, 7.33, 1.38)
    sl.text(5.59, 5.56, 7.05, 1.32, [
        [("Go-to-market (proposed): ", {"bold": True, "color": C["brand_ink"]}), "free tier for individual creators; paid tier for bulk registration and "
         "printable evidence reports; an API for marketplaces and agencies."],
        [("Honest status: ", {"bold": True, "color": C["amber"]}), "a working prototype and measured results, but no paying users yet. "
         "Next step: interviews with creators and a pilot with a small agency before pricing."]], size=10.5, space=4)
    sl.save()

    # ------------------------------------------------------------------ 3. technical approach
    sl = Slide(prs, 3, (
        "The approach is evidence first. Retrieval finds candidate works, but a claim is only made after the suspect is geometrically aligned and the "
        "pixels are compared. The implementation strategy was to measure before claiming: a varied development set, five baselines with thresholds "
        "fixed on negatives only, then a sealed test with expectations checksummed in advance. One expectation failed and we report it rather than tune it away. "
        "The configuration is frozen and identified by its hash, so every stored result can be traced to the exact rules."))
    sl.frame("Technical approach and implementation strategy", "Evidence first: find, align, compare, grade, then show the proof",
             "Sources: backend/app/gate (G0\u2013G5), config_v2.yaml (frozen v2.0.0, hash 105d1444); docs/evaluation/BLIND_RESULTS.md, docs/evaluation/BASELINES.md, docs/archive/PLAN_LOG.md "
             "(live run 16 Nov 2026).")
    stages = [("G0", "Normalise", "EXIF rotation, alpha on white, border trim, size guard"),
              ("G1", "Retrieve", "CLIP ViT-B/32 + DINOv2-small, top 3, crop vectors, query tiles"),
              ("G2", "Align", "SIFT (4,000 points) + MAGSAC homography, mirror attempt"),
              ("G3", "Compare", "Residual, optical flow, fine-detail correlation"),
              ("G4", "Grade", "Frozen rules: Evidence, Lead or Nothing"),
              ("G5", "Explain", "Overlay, heat-map, changed regions, matches; C2PA / IPTC")]
    bw, gap = 1.9, 0.165
    for k, (g, t, dsc) in enumerate(stages):
        x = 0.55 + k * (bw + gap)
        card(sl, x, 1.42, bw, 1.3, fill=C["white"])
        sl.rect(x + 0.12, 1.54, 0.5, 0.3, fill=C["brand"], radius=0.06)
        sl.text(x + 0.12, 1.54, 0.5, 0.3, [g], size=10.5, bold=True, color=C["white"], align="c", anchor="m", margin=0)
        sl.text(x + 0.7, 1.52, bw - 0.78, 0.34, [t], size=13, bold=True, color=C["ink2"])
        sl.text(x + 0.1, 1.92, bw - 0.2, 0.78, [dsc], size=10.5)
        if k < len(stages) - 1:
            sl.arrow(x + bw + 0.01, 2.07, x + bw + gap - 0.01, 2.07, color=C["brand"])
    sl.text(0.55, 2.95, 5.9, 0.34, ["Implementation strategy: measure before claiming"], size=14, bold=True, color=C["brand_ink"])
    steps = [("Varied development data: ", "100 originals in 18 categories, 1,200 scripted edits, real WhatsApp and Facebook round-trips, 75 Gemini AI edits, 680 negatives."),
             ("Five baselines: ", "pHash, PDQ, CLIP, DINOv2 and SSCD, thresholds fixed on negatives only."),
             ("Pre-registered sealed test: ", "7 expectations checksummed before the run; 4 phones never seen; each version run once; no tuning after."),
             ("Frozen configuration: ", "v2.0.0 pinned by hash and stored with every check; any change is a new version."),
             ("Tests: ", "173 automated backend tests, including account isolation and private-link expiry.")]
    sl.text(0.55, 3.31, 5.9, 3.4, [{"runs": [(a, {"bold": True}), b], "bullet": True} for a, b in steps], size=11.5, space=7)
    sl.text(6.75, 2.95, 6.0, 0.34, ["What it achieved"], size=14, bold=True, color=C["brand_ink"])
    res = [("Development set", "1,399 checks", "Evidence 84.4%, any claim 95.6%, 0 of 70 negatives as evidence"),
           ("Sealed: platform copies", "160", "151 evidence (94.4%), all 160 claimed"),
           ("Sealed: scripted edits", "960", "734 evidence (76.5%), 905 any claim, original found 956"),
           ("Sealed: collages", "120", "Original found 105 (87.5%); v1.3.0 found 33.3%"),
           ("Sealed: unrelated photos", "2,000", "0 claims (95% upper bound 0.15%)"),
           ("Live hands-on test", "11 checks", "11 of 11 grades as predicted offline, on the local platform")]
    y = 3.33
    for k, (a, n, r) in enumerate(res):
        sl.rect(6.75, y, 6.03, 0.43, fill=C["white"] if k % 2 == 0 else C["slate_soft"], radius=0.05)
        sl.text(6.83, y + 0.01, 1.95, 0.42, [[(a, {"bold": True})]], size=10, anchor="m", margin=0.03)
        sl.text(8.8, y + 0.01, 0.85, 0.42, [n], size=10, color=C["muted"], anchor="m", margin=0.03)
        sl.text(9.65, y + 0.01, 3.1, 0.42, [r], size=10, anchor="m", margin=0.03)
        y += 0.47
    card(sl, 6.75, y + 0.04, 6.03, 0.6, fill=C["amber_soft"], line="F2D49B")
    sl.text(6.87, y + 0.07, 5.8, 0.56, [[("Failed and reported: ", {"bold": True, "color": C["amber"]}),
                                         "expectation 1 (same-scene false evidence \u2264 3%) was 6 of 160 for both versions. Not tuned away."]], size=10.5,
            anchor="m")
    sl.save()

    # ------------------------------------------------------------------ 4. architecture
    sl = Slide(prs, 4, (
        "The architecture is a modular monolith on purpose: one CPU host, models loaded once, no network hop between stages. The gate is a pure module "
        "with typed stage outputs, so it can move behind a job queue later without changing its code. Data is split by sensitivity: records and checks in MongoDB, "
        "image files in a private store reached only through signed, expiring links. Timestamps are anchored in Bitcoin through OpenTimestamps. "
        "Deployment is docker compose on one small VM with a GitHub Actions pipeline, which we will bring up for Round 2."))
    sl.frame("System design and architecture", "A modular monolith: one API, an in-process proof engine, private storage",
             "Sources: backend/app (main.py, api/, gate/, registry/, storage.py), docker-compose.yml, docs/deployment/DEPLOYMENT.md, docs/archive/DEPLOY_STEPS.md. "
             "Memory: about 3 GB for the backend with models loaded (docs/report/FINAL_REPORT.md).")
    # client
    card(sl, 0.55, 1.45, 2.75, 3.95, fill=C["white"])
    sl.text(0.67, 1.52, 2.5, 0.34, ["Browser"], size=13, bold=True, color=C["ink2"])
    sl.text(0.67, 1.86, 2.55, 3.5, [{"runs": [t], "bullet": True} for t in [
        "React 19 + Vite single-page app", "Register, check, live stage-by-stage progress", "Evidence viewer: slider, overlay, heat-map, changed regions, matched points",
        "Public verification page (no login)", "Mark assistant (optional)",
        "Holds only a session token; private images load through signed links"]], size=10.5, space=4)
    sl.arrow(3.32, 3.4, 3.88, 3.4, color=C["brand"], lw=2)
    sl.text(3.28, 3.0, 0.66, 0.36, ["HTTPS"], size=9, color=C["muted"], align="c")
    # edge
    sl.rect(3.9, 1.45, 0.62, 3.95, fill=C["ink2"], radius=0.08)
    sl.text(3.9, 1.45, 0.62, 3.95, ["Caddy", "TLS"], size=10, bold=True, color=C["white"], align="c", anchor="m", space=0)
    sl.arrow(4.54, 3.4, 4.88, 3.4, color=C["brand"], lw=2)
    # API
    card(sl, 4.9, 1.45, 4.5, 3.95, fill=C["brand_soft"], line="C7D7F5")
    sl.text(5.02, 1.52, 4.3, 0.34, ["FastAPI backend (Python 3.13)"], size=13, bold=True, color=C["ink2"])
    mods = [("Auth", "bcrypt, JWT, email OTP"), ("Jobs", "register / check run in the background"), ("Registry", "append-only hash chain"),
            ("Certificates", "PDF + QR, public record"), ("Mark", "facts \u2192 commands \u2192 local LLM"),
            ("Public API", "verify page, record.json")]
    for k, (a, b) in enumerate(mods):
        x = 5.02 + (k % 2) * 2.16; y = 1.9 + (k // 2) * 0.56
        sl.rect(x, y, 2.08, 0.5, fill=C["white"], radius=0.06)
        sl.text(x + 0.06, y + 0.01, 1.98, 0.48, [[(a + "  ", {"bold": True}), (b, {"color": C["muted"]})]], size=9.5, anchor="m")
    sl.rect(5.02, 3.62, 4.26, 1.66, fill=C["ink2"], radius=0.08)
    sl.text(5.14, 3.66, 4.05, 0.32, [[("Proof engine (in-process)", {"bold": True, "color": C["white"]})]], size=11.5)
    sl.text(5.14, 3.98, 4.05, 1.28, [{"runs": [t], "bullet": True} for t in [
        "G0\u2013G5 pipeline, frozen config v2.0.0", "In-memory NumPy indexes: CLIP 512-d, DINOv2 384-d + 5 crops", "SIFT descriptor cache (64 works); CPU PyTorch",
        "Up to 4 candidates verified in parallel, 2 model inferences at a time", "Writes the proof images and a typed verdict (schema 1.1.0)"]],
            size=10, color="E2E8F0", space=2)
    # data
    dx = 9.72
    stores = [("MongoDB", "users, works (hash chain), checks, jobs", C["white"]),
              ("Private file store", "originals, suspects, proof images; HMAC-signed links, 6 h", C["white"]),
              ("OpenTimestamps \u2192 Bitcoin", "registry hash anchored; proof downloadable", C["amber_soft"]),
              ("Ollama, qwen2.5:1.5b (local)", "Mark only; off with one flag", C["slate_soft"])]
    for k, (a, b, fl) in enumerate(stores):
        y = 1.45 + k * 1.0
        card(sl, dx, y, 3.06, 0.9, fill=fl)
        sl.text(dx + 0.1, y + 0.05, 2.9, 0.32, [[(a, {"bold": True})]], size=11)
        sl.text(dx + 0.1, y + 0.36, 2.9, 0.52, [b], size=9.5, color=C["muted"])
        sl.arrow(9.42, y + 0.45, dx - 0.02, y + 0.45, color="7F90A4", lw=1.25)
    # deployment strip
    card(sl, 0.55, 5.6, 12.23, 1.3, fill=C["white"])
    sl.text(0.69, 5.66, 12.0, 0.32, [[("Deployment", {"bold": True, "color": C["brand_ink"]}), ("  (built; public instance for Round 2)", {"color": C["muted"]})]], size=12)
    flow = ["git push", "GitHub Actions: test + build images", "GHCR registry", "SSH to one 4 GB x86 VM", "docker compose pull + up", "health check"]
    fw = (12.0 - 5 * 0.3) / 6
    for k, t in enumerate(flow):
        x = 0.69 + k * (fw + 0.3)
        sl.rect(x, 6.08, fw, 0.62, fill=C["slate_soft"], radius=0.06)
        sl.text(x, 6.08, fw, 0.62, [t], size=10, align="c", anchor="m")
        if k < len(flow) - 1:
            sl.arrow(x + fw + 0.02, 6.39, x + fw + 0.28, 6.39, color=C["brand"])
    sl.save()

    # ------------------------------------------------------------------ 5. design flow
    sl = Slide(prs, 5, (
        "Two flows. Registration validates and normalises the file, computes six independent fingerprints, appends a record whose hash commits to the "
        "previous record, anchors it in Bitcoin and issues a certificate with a public QR page. A check searches only the user's own works, aligns, compares "
        "and grades. The grading rules are the real frozen thresholds: a copy aligns to about four hundredths of a pixel, a different photograph of the same "
        "scene moves a pixel or more. Similarity without alignment is shown as a neutral search signal, never as a claim."))
    sl.frame("Design flow diagram", "Two flows, one rule: no claim stronger than the pixels allow",
             "Sources: backend/app/api/register.py, api/check.py, registry/chain.py, gate/classify.py; thresholds from config_v2.yaml (frozen v2.0.0).")

    def flow_row(y, label, color, steps, w_each, gapx=0.22):
        sl.rect(0.55, y, 1.25, 1.0, fill=color, radius=0.08)
        sl.text(0.55, y, 1.25, 1.0, [label], size=13, bold=True, color=C["white"], align="c", anchor="m")
        x = 2.0
        for k, (t, s) in enumerate(steps):
            card(sl, x, y, w_each, 1.0)
            sl.text(x + 0.06, y + 0.06, w_each - 0.12, 0.3, [[(t, {"bold": True})]], size=10.5, align="c")
            sl.text(x + 0.06, y + 0.36, w_each - 0.12, 0.62, [s], size=9, color=C["muted"], align="c")
            if k < len(steps) - 1:
                sl.arrow(x + w_each + 0.01, y + 0.5, x + w_each + gapx - 0.01, y + 0.5, color=C["brand"])
            x += w_each + gapx
        return x

    reg = [("Upload", "image up to 20 MB"), ("Validate", "decode check, bomb guard, EXIF rotate"),
           ("Fingerprint \u00d76", "SHA-256, pHash, CLIP, DINOv2, SIFT, record"), ("Hash chain", "entry commits to the previous one"),
           ("Timestamp", "OpenTimestamps \u2192 Bitcoin"), ("Certificate", "PDF + QR to a public page")]
    flow_row(1.45, "Register", C["ink2"], reg, (12.78 - 2.0 - 5 * 0.22) / 6)
    chk = [("Upload suspect", "screenshot, repost, edit"), ("Search", "only your own works: top 3 + crop tiles"),
           ("Align", "\u2265 30 matched points, spread, coverage"), ("Compare", "residual, flow, fine detail"), ("Grade", "frozen rules v2.0.0")]
    cw = 1.34
    xe = flow_row(2.8, "Check", C["brand"], chk, cw, gapx=0.2)
    # decision
    dxx = xe - 0.02
    sl.rect(dxx, 2.7, 1.2, 1.2, fill=C["white"], line=C["ink2"], lw=1.25, shape=MSO_SHAPE.DIAMOND)
    sl.text(dxx, 2.7, 1.2, 1.2, ["Pixels", "agree?"], size=10.5, bold=True, align="c", anchor="m", space=0)
    outs = [("Evidence", "pixel proof, shareable summary", C["brand"], C["brand_soft"]), ("Lead", "aligns, pixels differ: review", C["amber"], C["amber_soft"]),
            ("Nothing", "no credible alignment", C["green"], C["green_soft"])]
    ox = dxx + 1.36
    for k, (t, s, col, soft) in enumerate(outs):
        y = 2.6 + k * 0.6
        sl.rect(ox, y, 12.78 - ox, 0.52, fill=soft, radius=0.06)
        sl.text(ox + 0.08, y + 0.01, 12.78 - ox - 0.12, 0.5, [[(t + "  ", {"bold": True, "color": col}), (s, {"color": C["ink"]})]], size=9.5, anchor="m")
        sl.arrow(dxx + 1.2, 3.3, ox - 0.02, y + 0.26, color=col, lw=1.25)
    # rules
    card(sl, 0.55, 4.5, 6.3, 2.4)
    sl.text(0.69, 4.57, 6.05, 0.34, ["The grading rules (frozen v2.0.0)"], size=13, bold=True, color=C["brand_ink"])
    sl.text(0.69, 4.93, 6.05, 1.95, [
        {"runs": [("Evidence: ", {"bold": True, "color": C["brand_ink"]}), "leftover shift \u2264 0.35 px, 90th-percentile difference \u2264 20/255, "
                  "median \u2264 4, changed pixels \u2264 15%, fine-detail correlation \u2265 0.1 (or a near-exact route: median \u2264 3, shift \u2264 1 px, "
                  "changed \u2264 5%, correlation \u2265 0.9)."], "bullet": True},
        {"runs": [("Lead: ", {"bold": True, "color": C["amber"]}), "credible alignment but fails the evidence rules, or too little texture to prove anything."],
         "bullet": True},
        {"runs": [("Nothing: ", {"bold": True, "color": C["green"]}), "no credible alignment. Search similarity alone is shown as a neutral signal, never a claim."],
         "bullet": True}], size=10.5, space=5)
    card(sl, 7.05, 4.5, 5.73, 2.4, fill=C["white"])
    sl.text(7.19, 4.57, 5.45, 0.34, ["Why these numbers, and what they give"], size=13, bold=True, color=C["brand_ink"])
    sl.text(7.19, 4.9, 5.47, 0.58, ["A true copy aligns to about 0.04 px; a different photograph of the same scene moves 1 px or more. "
                                    "Fitted on the development split, confirmed once, then frozen."], size=10)
    live = [("30% crop", "Evidence", C["brand_ink"], "591 points, 0.03 px, 7/255"),
            ("Sticker + watermark", "Lead", C["amber"], "2,665 points, 0.23 px, 22/255"),
            ("Same place, other photo", "Nothing", C["green"], "4 points: no alignment (search signal only)"),
            ("Unrelated photo", "Nothing", C["green"], "0 points")]
    y = 5.5
    for k, (a, g, col, m) in enumerate(live):
        sl.rect(7.19, y, 5.45, 0.32, fill=C["slate_soft"] if k % 2 == 0 else C["white"], radius=0.04)
        sl.text(7.23, y, 1.85, 0.32, [a], size=9.5, anchor="m", margin=0.03)
        sl.text(9.08, y, 0.8, 0.32, [[(g, {"bold": True, "color": col})]], size=9.5, anchor="m", margin=0.03)
        sl.text(9.88, y, 2.74, 0.32, [m], size=9.5, color=C["muted"], anchor="m", margin=0.03)
        y += 0.34
    sl.save()

    # ------------------------------------------------------------------ 6. design patterns
    sl = Slide(prs, 6, (
        "Each pattern solves a concrete problem we hit. The pipeline keeps every stage testable and failures visible. Feature modes let us measure a new detector "
        "in shadow before it can affect a user. The frozen, hashed configuration makes results reproducible. The hash chain gives tamper evidence without a "
        "blockchain database. Background jobs with progress events keep a four-second check from blocking the interface. Bounded concurrency and an LRU cache keep "
        "memory predictable on a 4 GB host. The circuit breaker stops the optional language model from ever hanging the assistant."))
    sl.frame("Design patterns and justification", "Every pattern answers a problem we actually had",
             "Sources: gate/pipeline.py, gate/settings.py + config_v2.yaml (modes), registry/chain.py, gate/origin.py (plugins), api/jobs.py, gate/verify.py (cache), "
             "gate/retrieve.py (semaphore), api/mark.py (breaker), storage.py (signed links).")
    pats = [("Pipeline (staged gates)", "G0\u2013G5, typed output per stage", "Each stage is testable alone; a failed stage is recorded as a warning, never silent."),
            ("Strategy + feature modes", "active / shadow / stub per component", "A new detector runs in shadow and is measured before it can change a user\u2019s result."),
            ("Immutable versioned config", "frozen YAML, hash stored on every check", "Every result is reproducible from the exact rules; any change is a new version."),
            ("Append-only hash chain", "each record commits to the previous one", "Tamper evidence without a blockchain database; Bitcoin anchoring adds a public date."),
            ("Plugin interface", "C2PA, IPTC, ML detector, watermark", "Origin checks are added without touching the proof engine."),
            ("Async job + progress events", "background task, persisted job, cursor polling", "A 4 s check never blocks a request; the UI shows each stage live."),
            ("Bounded concurrency + LRU cache", "2 model inferences, 4 candidates, 64 cached works", "Predictable memory and latency on one 4 GB CPU host."),
            ("Circuit breaker + fallback chain", "Mark: facts \u2192 commands \u2192 LLM (4.5 s) \u2192 60 s breaker", "The optional local model can never hang the assistant."),
            ("Signed, expiring URLs", "HMAC, 6 h, re-signed on every read", "Private images without a public bucket; leaked links expire.")]
    cx = [0.55, 3.75, 7.3, 12.78]
    y = 1.42
    sl.rect(0.55, y, 12.23, 0.38, fill=C["ink2"], radius=0.06)
    for k, hd in enumerate(["Pattern", "Where in our code", "Why we chose it"]):
        sl.text(cx[k] + 0.1, y + 0.03, cx[k + 1] - cx[k] - 0.15, 0.34, [hd], size=11, bold=True, color=C["white"], anchor="m")
    y += 0.44
    rh = 0.565
    for k, (a, b, c_) in enumerate(pats):
        sl.rect(0.55, y, 12.23, rh - 0.05, fill=C["white"] if k % 2 == 0 else C["slate_soft"], radius=0.05)
        sl.text(cx[0] + 0.1, y, cx[1] - cx[0] - 0.15, rh - 0.05, [[(a, {"bold": True, "color": C["ink2"]})]], size=11, anchor="m")
        sl.text(cx[1] + 0.1, y, cx[2] - cx[1] - 0.15, rh - 0.05, [b], size=10.5, color=C["muted"], anchor="m")
        sl.text(cx[2] + 0.1, y, cx[3] - cx[2] - 0.15, rh - 0.05, [c_], size=10.5, anchor="m")
        y += rh
    sl.save()

    # ------------------------------------------------------------------ 7. stack, security, scalability
    sl = Slide(prs, 7, (
        "The stack is open source end to end and runs on a CPU. Security is built in rather than bolted on: passwords hashed with bcrypt, short-lived tokens, "
        "per-account isolation enforced by tests, private images behind signed links, rate limits on the abusable endpoints, upload guards and security headers. "
        "We list the gaps we will close in Round 2. For scale we measured, not guessed: tripling the registry did not slow checks or add false claims on single "
        "photos, though dense collages got harder. The path beyond 5,000 works is an approximate-nearest-neighbour index and a worker pool."))
    sl.frame("Technology stack, security and scalability", "Open-source stack, security by design, scale measured rather than assumed",
             "Sources: requirements.txt, frontend/package.json, api/auth.py, ratelimit.py, main.py, storage.py, gate/normalize.py; scale test: docs/evaluation/FLAW_CATALOGUE.md "
             "test 5 (31 Oct 2026, 390 checks at 890 and 2,890 works).")
    cols = [(0.55, "Technology stack", C["brand_ink"]), (4.72, "Security (built)", C["green"]), (8.89, "Scalability", C["ink2"])]
    cwid = 3.89
    for x, t, col in cols:
        card(sl, x, 1.42, cwid, 3.02)
        sl.text(x + 0.14, 1.5, cwid - 0.28, 0.36, [t], size=14, bold=True, color=col)
    stack = [("Frontend: ", "React 19, Vite 8, React Router"), ("API: ", "FastAPI on Python 3.13, Motor + MongoDB"),
             ("Vision: ", "PyTorch (CPU), OpenCLIP ViT-B/32, DINOv2-small, OpenCV SIFT + MAGSAC"), ("Provenance: ", "c2pa-python, OpenTimestamps, fpdf2 + QR"),
             ("Assistant: ", "Ollama, qwen2.5:1.5b, runs locally"), ("Ops: ", "Docker compose, Caddy (TLS), GitHub Actions, GHCR")]
    sl.text(0.69, 1.88, cwid - 0.28, 2.5, [{"runs": [(a, {"bold": True}), b], "bullet": True} for a, b in stack], size=10.5, space=4)
    sec = ["Passwords hashed with bcrypt; JWT with expiry; email OTP at sign-up",
           "Per-account isolation: search only your own works (enforced by a test)",
           "Private images via HMAC-signed links that expire in 6 h",
           "Rate limits on login, OTP, password reset and the assistant",
           "Uploads \u2264 20 MB, decode check, decompression-bomb guard",
           "Headers: nosniff, frame DENY, no-referrer, permissions policy",
           "Secrets only in the environment; container runs as non-root"]
    sl.text(4.86, 1.88, cwid - 0.28, 2.52, [{"runs": [t], "bullet": True} for t in sec], size=10, space=2)
    scal = [[("Measured: ", {"bold": True}), "registry grown 890 \u2192 2,890 works on the same 390 checks:"],
            {"runs": ["median check time 6.1 \u2192 4.9 s (no slow-down)"], "bullet": True},
            {"runs": ["0 false claims on the 2,000 added works for single photos"], "bullet": True},
            {"runs": ["dense 2\u00d72 collages got harder: found 12 \u2192 2 of 30"], "bullet": True},
            [("Path: ", {"bold": True}), "approximate-nearest-neighbour index beyond 5,000 works; SSCD as a fast first stage; "
                                         "a stateless API with a worker pool behind a queue; object storage."]]
    sl.text(9.03, 1.88, cwid - 0.28, 2.5, scal, size=10.5, space=4)
    sl.text(0.55, 4.56, 12.2, 0.34, ["Threats and the controls in place"], size=13, bold=True, color=C["brand_ink"])
    threats = [("Probing another user’s works", "Search runs only over your own works; isolation enforced by a test."),
               ("Leaked image links", "Private store, HMAC-signed links that expire in 6 h."),
               ("Credential stuffing, OTP abuse", "bcrypt, rate limits, OTP expires in 10 min."),
               ("Malicious upload", "Size cap, decode check, decompression-bomb guard; served with nosniff."),
               ("False accusation", "Only pixel evidence is called evidence; 0 of 2,000 unrelated claimed."),
               ("Thief registers first", "Certificate proves registration time, not authorship, and says so.")]
    tw = (12.23 - 5 * 0.1) / 6
    for k, (t, ctl) in enumerate(threats):
        x = 0.55 + k * (tw + 0.1)
        card(sl, x, 4.92, tw, 1.08)
        sl.text(x + 0.08, 4.96, tw - 0.14, 0.4, [[(t, {"bold": True, "color": C["ink2"]})]], size=9.5)
        sl.text(x + 0.08, 5.33, tw - 0.14, 0.66, [ctl], size=9, color=C["muted"])
    card(sl, 0.55, 6.1, 12.23, 0.82, fill=C["amber_soft"], line="F2D49B")
    sl.text(0.69, 6.13, 12.0, 0.78, [[("Gaps we close in Round 2: ", {"bold": True, "color": C["amber"]}),
                                      "a written threat model; dependency and static-analysis scans in CI; a per-account limit on checks; a shared rate-limit "
                                      "store for several workers; a written disclosure of the AI tools used in development."]], size=10.5, anchor="m")
    sl.save()

    os.makedirs(OUT, exist_ok=True)
    prs.save(os.path.join(OUT, "TridentRound1.pptx"))
    print("written", os.path.join(OUT, "TridentRound1.pptx"))
    print("\n".join(WARN) if WARN else "no text overflow")


if __name__ == "__main__":
    main()
