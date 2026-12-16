// Render docs/report/FINAL_REPORT.md (headings, paragraphs with **bold**, bullets, quotes, tables, ![figures](path)) into
// a .docx.  usage: NODE_PATH=<folder with docx> node build_report_docx.js [out.docx] [source.md]
const fs = require("fs");
const path = require("path");
const D = require("docx");
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType, BorderStyle, AlignmentType,
  HeadingLevel, Footer, PageNumber, ImageRun, LevelFormat } = D;

const DOCS = path.join(__dirname, "..");
const SRC = path.join(DOCS, process.argv[3] || "report/FINAL_REPORT.md");
const OUT = path.join(DOCS, process.argv[2] || "report/Digital_Asset_Provenance_Final_Report.docx");
const FONT = "Calibri", INK = "1E293B", MUTED = "52667A", BRAND = "2563EB", LINE = "CBD5E1", SOFT = "E6EFF7";
const W = 9638; // A4 width minus 2 x 1134 twips margins

function runs(text, base = {}) {
  const out = [];
  text.replace(/`/g, "").split(/(\*\*[^*]+\*\*)/).forEach((part) => {
    if (!part) return;
    const bold = part.startsWith("**") && part.endsWith("**");
    out.push(new TextRun({ text: bold ? part.slice(2, -2) : part, bold: bold || base.bold, italics: base.italics, font: FONT, size: base.size || 21, color: base.color || INK }));
  });
  return out;
}

function pngSize(buf) { return { w: buf.readUInt32BE(16), h: buf.readUInt32BE(20) }; }

const bd = { style: BorderStyle.SINGLE, size: 4, color: LINE };
function table(rows) {
  const n = rows[0].length;
  const lens = [...Array(n)].map((_, c) => rows.reduce((a, r) => a + (r[c] || "").length, 0));
  const tot = lens.reduce((a, b) => a + b, 0) || 1;
  const widths = lens.map((l) => Math.max(700, Math.round(W * l / tot)));
  const scale = W / widths.reduce((a, b) => a + b, 0);
  const cw = widths.map((w) => Math.round(w * scale));
  return new Table({
    width: { size: W, type: WidthType.DXA }, columnWidths: cw,
    rows: rows.map((r, ri) => new TableRow({
      tableHeader: ri === 0, cantSplit: true,
      children: r.map((c, ci) => new TableCell({
        width: { size: cw[ci], type: WidthType.DXA }, borders: { top: bd, bottom: bd, left: bd, right: bd },
        shading: { type: ShadingType.CLEAR, color: "auto", fill: ri === 0 ? INK : (ri % 2 ? "FFFFFF" : "F8FAFC") },
        margins: { top: 50, bottom: 50, left: 80, right: 80 },
        children: [new Paragraph({ children: runs(c || "", { size: 17, bold: ri === 0, color: ri === 0 ? "FFFFFF" : INK }) })],
      })),
    })),
  });
}

const lines = fs.readFileSync(SRC, "utf8").split(/\r?\n/);
const kids = [];
for (let i = 0; i < lines.length; i++) {
  const ln = lines[i];
  if (!ln.trim()) continue;
  if (ln.startsWith("# ")) {
    kids.push(new Paragraph({ spacing: { after: 120 }, children: [new TextRun({ text: ln.slice(2), bold: true, font: FONT, size: 38, color: INK })] }));
  } else if (ln.startsWith("## ")) {
    kids.push(new Paragraph({ heading: HeadingLevel.HEADING_1, spacing: { before: 240, after: 100 }, keepNext: true,
      children: [new TextRun({ text: ln.slice(3), bold: true, font: FONT, size: 27, color: BRAND })] }));
  } else if (ln.startsWith("### ")) {
    kids.push(new Paragraph({ heading: HeadingLevel.HEADING_2, spacing: { before: 160, after: 80 }, keepNext: true,
      children: [new TextRun({ text: ln.slice(4), bold: true, font: FONT, size: 23, color: INK })] }));
  } else if (ln.startsWith("|")) {
    const rows = [];
    while (i < lines.length && lines[i].startsWith("|")) {
      const cells = lines[i].trim().replace(/^\||\|$/g, "").split("|").map((c) => c.trim());
      if (!cells.every((c) => /^:?-{3,}:?$/.test(c))) rows.push(cells);
      i++;
    }
    i--;
    kids.push(table(rows));
    kids.push(new Paragraph({ spacing: { after: 80 }, children: [] }));
  } else if (ln.startsWith("- ")) {
    while (i < lines.length && lines[i].startsWith("- ")) {
      kids.push(new Paragraph({ numbering: { reference: "b", level: 0 }, spacing: { after: 60 }, children: runs(lines[i].slice(2)) }));
      i++;
    }
    i--;
  } else if (ln.startsWith("> ")) {
    const t = [];
    while (i < lines.length && lines[i].startsWith("> ")) { t.push(lines[i].slice(2)); i++; }
    i--;
    kids.push(new Paragraph({ shading: { type: ShadingType.CLEAR, color: "auto", fill: SOFT }, indent: { left: 240, right: 240 },
      border: { left: { style: BorderStyle.SINGLE, size: 18, color: BRAND, space: 8 } }, spacing: { before: 80, after: 120 },
      children: runs(t.join(" "), { italics: true }) }));
  } else if (ln.startsWith("![")) {
    const m = ln.match(/^!\[(.*)\]\((.+)\)$/);
    const p = m && path.join(path.dirname(SRC), m[2]);
    if (p && fs.existsSync(p)) {
      const buf = fs.readFileSync(p);
      const { w, h } = pngSize(buf);
      const maxW = 600, maxH = 330;
      const s = Math.min(maxW / w, maxH / h);
      kids.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 80 }, keepNext: true,
        children: [new ImageRun({ type: "png", data: buf, transformation: { width: Math.round(w * s), height: Math.round(h * s) } })] }));
      kids.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 140 }, children: runs(m[1], { italics: true, size: 17, color: MUTED }) }));
    }
  } else {
    const para = [ln];
    while (i + 1 < lines.length && lines[i + 1].trim() && !/^(#|\||- |> |!\[)/.test(lines[i + 1])) { i++; para.push(lines[i]); }
    kids.push(new Paragraph({ spacing: { after: 110, line: 276 }, children: runs(para.join(" ")) }));
  }
}

const doc = new Document({
  creator: "Digital Asset Provenance (CS26052)", title: "Digital Asset Provenance: final project report",
  styles: { default: { document: { run: { font: FONT, size: 21, color: INK } } } },
  numbering: { config: [{ reference: "b", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 360, hanging: 220 } } } }] }] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1000, bottom: 1000, left: 1134, right: 1134 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [
      new TextRun({ text: "Digital Asset Provenance  |  CS26052  |  page ", font: FONT, size: 16, color: MUTED }),
      new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 16, color: MUTED })] })] }) },
    children: kids,
  }],
});
Packer.toBuffer(doc).then((b) => { fs.writeFileSync(OUT, b); console.log("written", OUT, b.length, "bytes"); });
