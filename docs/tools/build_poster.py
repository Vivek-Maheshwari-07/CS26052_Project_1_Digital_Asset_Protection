"""Fill the A3 Project-I exhibition poster template in place (keeps every template shape and style).

Usage: python build_poster.py <template.pptx> <out.pptx> <shot1> <shot2> <shot3>
Screenshots are cropped here to fit the three template frames.
"""
import copy
import os
import sys
import tempfile

from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Emu, Pt

TEMPLATE, OUT, S1, S2, S3 = sys.argv[1:6]
A = "http://schemas.openxmlformats.org/drawingml/2006/main"

prs = Presentation(TEMPLATE)
slide = prs.slides[0]
by_id = {sh.shape_id: sh for sh in slide.shapes}


def set_paragraphs(shape, lines, size=None, keep_style_of=0):
    """Replace the text of a shape with `lines`, reusing the first paragraph/run formatting of the template."""
    tf = shape.text_frame
    paras = tf.paragraphs
    proto = copy.deepcopy(paras[keep_style_of]._p)
    for p in list(tf._txBody.findall(f"{{{A}}}p")):
        tf._txBody.remove(p)
    for text in lines:
        p = copy.deepcopy(proto)
        runs = p.findall(f"{{{A}}}r")
        for r in runs[1:]:
            p.remove(r)
        runs[0].find(f"{{{A}}}t").text = text
        if size:
            runs[0].find(f"{{{A}}}rPr").set("sz", str(int(size * 100)))
            end = p.find(f"{{{A}}}endParaRPr")
            if end is not None:
                end.set("sz", str(int(size * 100)))
        tf._txBody.append(p)


# ---- header
set_paragraphs(by_id[2], ["DIGITAL ASSET PROVENANCE"])
set_paragraphs(by_id[3], ["Register your original images, then check suspected copies against them."])
set_paragraphs(by_id[60], ["Group Id- CS26052"])

# ---- team table and mentor
table = by_id[4].table
team = [("1", "Aayush Malhotra", "24CS051"), ("2", "Vivek Maheshwari", "24CS050"), ("3", "Manav Lathiya", "24CS048")]
for r, row in enumerate(team, start=1):
    for c, text in enumerate(row):
        cell = table.cell(r, c)
        runs = cell.text_frame.paragraphs[0].runs
        runs[0].text = text
        for extra in runs[1:]:
            extra._r.getparent().remove(extra._r)
set_paragraphs(by_id[8], ["Prof. Pinal M. Hansora", "Professor, CSE Dept."])
second = by_id[8].text_frame.paragraphs[1].runs[0]  # designation line: regular weight, 14 pt like the template
second.font.bold = False
second.font.size = Pt(14)

# ---- system flow (five boxes, same shapes and colours as the template)
flow = {21: ("Upload", "Image"), 24: ("Fingerprint", "& Retrieve"), 27: ("Align &", "Compare"),
        30: ("Registry", "& Records"), 33: ("Evidence", "& Certificate")}
for sid, lines in flow.items():
    set_paragraphs(by_id[sid], list(lines), size=15)
hint = by_id[34]
set_paragraphs(hint, [
    "Register: fingerprint → hash chain → OpenTimestamps timestamp → PDF certificate.",
    "Check: retrieve from your own works → align and compare pixels → graded result with images.",
], size=14)

# ---- stack / features / applications (template size, short lines so every bullet fits its card)
set_paragraphs(by_id[38], ["Frontend: React", "Backend: FastAPI, MongoDB", "Vision: OpenCV, SIFT",
                           "Models: OpenCLIP, DINOv2"], size=14)
set_paragraphs(by_id[42], ["Registry with hash chain", "Timestamp and certificate",
                           "Check a suspected copy", "Evidence images to review"], size=14)
set_paragraphs(by_id[46], ["Creators, photographers", "Reviewing suspected reuse",
                           "Image portfolios"], size=14)

# ---- screenshots: crop to useful regions and fit inside each frame (above its caption)
crops = [(S1, (25, 232, 700, 695)), (S2, (270, 118, 790, 435)), (S3, (15, 120, 460, 535))]
frames = [(50, 51, 52, "1 – Register (live steps)"), (53, 54, 55, "2 – Check result"),
          (56, 57, 58, "3 – Evidence view")]
for (path, box), (fid, hid, cid, caption) in zip(crops, frames):
    frame, hintbox, cap = by_id[fid], by_id[hid], by_id[cid]
    img = Image.open(path).convert("RGB").crop(box)
    out_png = os.path.join(tempfile.gettempdir(), f"poster_shot_{fid}.png")
    img.save(out_png)
    pad = Emu(91440)  # 0.1 in
    area_w = frame.width - 2 * pad
    area_h = frame.height - cap.height - 2 * pad
    scale = min(area_w / img.width, area_h / img.height)
    w, h = int(img.width * scale), int(img.height * scale)
    left = frame.left + (frame.width - w) // 2
    top = frame.top + pad + (area_h - h) // 2
    hintbox._element.getparent().remove(hintbox._element)
    pic = slide.shapes.add_picture(out_png, left, top, w, h)
    pic.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
    pic.line.width = Pt(0.75)
    set_paragraphs(cap, [caption], size=12)
    # neutral solid outline instead of the dashed placeholder outline
    ln = frame._element.spPr.find(f"{{{A}}}ln")
    for child in list(ln):
        ln.remove(child)
    ln.set("w", "9525")
    fill = etree.SubElement(ln, f"{{{A}}}solidFill")
    etree.SubElement(fill, f"{{{A}}}srgbClr").set("val", "BFBFBF")
    etree.SubElement(ln, f"{{{A}}}prstDash").set("val", "solid")

# ---- footer strip
footer = by_id[63]
p = footer.text_frame.paragraphs[0]
runs = p.runs
runs[0].text = "TARGET INDUSTRY / SECTOR : Digital media and creative content"
for extra in runs[1:]:
    extra._r.getparent().remove(extra._r)
runs[0].font.size = Pt(18)
runs[0].font.bold = True
runs[0].font.name = "Arial"

prs.save(OUT)
print("saved", OUT)
