// Concise 10-slide deck about the project. Usage: NODE_PATH=<dir with pptxgenjs> node build_short_deck.js <out.pptx> <shotsDir> <evidenceImage>
const pptxgen = require("pptxgenjs");
const path = require("path");
const [OUT, SHOTS, EVID] = process.argv.slice(2);

const C = { ink: "1E293B", navy: "141B34", purple: "2563EB", cyan: "1AA7D9", green: "1E9E6F", amber: "C98A0A", red: "C0392B", mute: "52667A", soft: "F4F8FB", line: "CBD5E1", white: "FFFFFF" };
const HEAD = "Cambria", BODY = "Calibri";
const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in
pres.title = "Digital Asset Provenance";
const W = 10, M = 0.5;

function base(title, kicker) {
  const s = pres.addSlide();
  s.background = { color: C.white };
  s.addShape(pres.ShapeType.rect, { x: 0, y: 0, w: 0.12, h: 5.625, fill: { color: C.purple }, line: { color: C.purple, width: 0 } });
  if (kicker) s.addText(kicker.toUpperCase(), { x: M, y: 0.28, w: 8, h: 0.25, fontFace: BODY, fontSize: 11, bold: true, color: C.purple, charSpacing: 2, margin: 0, isTextBox: true });
  s.addText(title, { x: M, y: 0.52, w: W - 2 * M, h: 0.7, fontFace: HEAD, fontSize: 28, bold: true, color: C.ink, margin: 0, valign: "top", isTextBox: true });
  s.addText("Digital Asset Provenance  |  CS26052", { x: M, y: 5.28, w: 6, h: 0.22, fontFace: BODY, fontSize: 9, color: C.mute, margin: 0, isTextBox: true });
  return s;
}
function card(s, x, y, w, h, fill = C.soft) {
  s.addShape(pres.ShapeType.roundRect, { x, y, w, h, fill: { color: fill }, line: { color: C.line, width: 0.75 }, rectRadius: 0.08 });
}
function bullets(s, items, x, y, w, h, size = 15) {
  s.addText(items.map((t, i) => ({ text: t, options: { bullet: { indent: 16 }, breakLine: i < items.length - 1, paraSpaceAfter: 6 } })),
    { x, y, w, h, fontFace: BODY, fontSize: size, color: C.ink, margin: 0, valign: "top", isTextBox: true });
}

// 1. Title -----------------------------------------------------------------------------------------
{
  const s = pres.addSlide(); s.background = { color: C.navy };
  s.addShape(pres.ShapeType.rect, { x: 0, y: 0, w: 0.12, h: 5.625, fill: { color: C.purple }, line: { color: C.purple, width: 0 } });
  s.addText("PROJECT-I (CEUP 301)  |  CSE, CSPIT, CHARUSAT", { x: 0.7, y: 0.6, w: 8.5, h: 0.3, fontFace: BODY, fontSize: 12, bold: true, color: "9FB0D0", charSpacing: 2, margin: 0, isTextBox: true });
  s.addText("Digital Asset Provenance", { x: 0.7, y: 1.5, w: 8.6, h: 1.0, fontFace: HEAD, fontSize: 44, bold: true, color: C.white, margin: 0, isTextBox: true });
  s.addText("Register your original images. Check suspected copies against them. See the evidence.", { x: 0.7, y: 2.6, w: 8.2, h: 0.8, fontFace: BODY, fontSize: 20, color: "CBD5EE", margin: 0, isTextBox: true });
  s.addText([{ text: "Aayush Malhotra (24CS051)   Vivek Maheshwari (24CS050)   Manav Lathiya (24CS048)", options: { breakLine: true } },
    { text: "Mentor: Prof. Pinal M. Hansora   |   Group Id: CS26052" }],
    { x: 0.7, y: 4.2, w: 8.6, h: 0.7, fontFace: BODY, fontSize: 14, color: "9FB0D0", margin: 0, isTextBox: true });
  s.addNotes("Introduce the team and the one-line idea: register an original, check a suspected copy, see evidence. Keep it to 20 seconds.");
}

// 2. Problem and idea --------------------------------------------------------------------------------
{
  const s = base("A photo is easy to copy and hard to prove", "The problem");
  s.addText("Copies are cropped, recoloured, recompressed or screenshotted. A bare similarity score is hard to defend when someone asks \"why do you say this is a copy?\"",
    { x: M, y: 1.3, w: 9, h: 0.8, fontFace: BODY, fontSize: 16, color: C.mute, margin: 0, isTextBox: true });
  const cards = [["Register", "Fingerprint an original, add it to a tamper-evident chain, timestamp it, issue a certificate.", C.purple],
    ["Check", "Compare a suspected copy only against your own registered works.", C.cyan],
    ["Evidence", "Align the copy to the original, compare pixels, and show images a person can verify.", C.green]];
  cards.forEach((c, i) => {
    const x = M + i * 3.05; card(s, x, 2.4, 2.85, 2.5);
    s.addShape(pres.ShapeType.rect, { x, y: 2.4, w: 2.85, h: 0.08, fill: { color: c[2] }, line: { color: c[2], width: 0 } });
    s.addText(c[0], { x: x + 0.2, y: 2.65, w: 2.45, h: 0.45, fontFace: HEAD, fontSize: 22, bold: true, color: c[2], margin: 0, isTextBox: true });
    s.addText(c[1], { x: x + 0.2, y: 3.2, w: 2.45, h: 1.5, fontFace: BODY, fontSize: 14, color: C.ink, margin: 0, valign: "top", isTextBox: true });
  });
  s.addNotes("Say: the hard part is not finding similar images, it is explaining the result. Our three parts are register, check and evidence.");
}

// 3. How it works (flow) --------------------------------------------------------------------------------
{
  const s = base("How it works", "Two flows");
  const rows = [["REGISTER", C.purple, ["Upload original", "Fingerprint", "Hash chain", "OpenTimestamps", "PDF certificate"]],
    ["CHECK", C.cyan, ["Upload suspect", "Retrieve from your works", "Align", "Compare pixels", "Graded result + images"]]];
  rows.forEach((r, ri) => {
    const y = 1.55 + ri * 1.75;
    s.addText(r[0], { x: M, y, w: 3, h: 0.3, fontFace: BODY, fontSize: 12, bold: true, color: r[1], charSpacing: 2, margin: 0, isTextBox: true });
    r[2].forEach((t, i) => {
      const x = M + i * 1.86;
      s.addShape(pres.ShapeType.roundRect, { x, y: y + 0.4, w: 1.62, h: 0.95, fill: { color: r[1] }, line: { color: r[1], width: 0 }, rectRadius: 0.08 });
      s.addText(t, { x: x + 0.05, y: y + 0.4, w: 1.52, h: 0.95, fontFace: BODY, fontSize: 13, bold: true, color: C.white, align: "center", valign: "middle", margin: 0, isTextBox: true });
      if (i < r[2].length - 1) s.addText("›", { x: x + 1.62, y: y + 0.55, w: 0.24, h: 0.6, fontFace: BODY, fontSize: 24, bold: true, color: C.mute, align: "center", margin: 0, isTextBox: true });
    });
  });
  s.addText("Both run as background jobs; the page shows each stage working on your own photo while it runs.", { x: M, y: 4.85, w: 9, h: 0.3, fontFace: BODY, fontSize: 12, italic: true, color: C.mute, margin: 0, isTextBox: true });
  s.addNotes("Walk the top row, then the bottom row. Mention that a check searches only the user's own works, and that nothing is claimed beyond what the images show.");
}

// 4. Pipeline ------------------------------------------------------------------------------------------
{
  const s = base("The check pipeline in six steps", "Under the hood");
  const steps = [["G0", "Normalise", "Orientation, colour space, borders"], ["G1", "Retrieve", "CLIP + DINOv2 find a few candidate originals"],
    ["G2", "Verify", "SIFT + MAGSAC: is it a transformed copy?"], ["G3", "Compare", "Warp onto the original; measure pixel differences"],
    ["G4", "Grade", "Fixed rules: evidence, lead, or nothing"], ["G5", "Show", "Overlay, heat-map, changed regions"]];
  steps.forEach((st, i) => {
    const col = i % 3, row = Math.floor(i / 3); const x = M + col * 3.05, y = 1.5 + row * 1.85;
    card(s, x, y, 2.85, 1.65);
    s.addText(st[0], { x: x + 0.2, y: y + 0.15, w: 0.8, h: 0.3, fontFace: BODY, fontSize: 12, bold: true, color: C.purple, margin: 0, isTextBox: true });
    s.addText(st[1], { x: x + 0.2, y: y + 0.42, w: 2.5, h: 0.4, fontFace: HEAD, fontSize: 19, bold: true, color: C.ink, margin: 0, isTextBox: true });
    s.addText(st[2], { x: x + 0.2, y: y + 0.88, w: 2.5, h: 0.65, fontFace: BODY, fontSize: 13, color: C.mute, margin: 0, valign: "top", isTextBox: true });
  });
  s.addText("Grades: Tier 1 = pixel evidence of derivation. A \"related image\" is only a lead for a person to review.", { x: M, y: 5.0, w: 9, h: 0.25, fontFace: BODY, fontSize: 12, italic: true, color: C.mute, margin: 0, isTextBox: true });
  s.addNotes("Keep this simple: find candidates, check geometry, compare pixels, grade, show. Say what a Tier 1 means and that a lead is never presented as proof.");
}

// 5. Screens --------------------------------------------------------------------------------------------
{
  const s = base("What the user sees", "The application");
  const shots = [["poster_shot_50.png", 463 / 675, "Register: live steps"], ["poster_shot_53.png", 317 / 520, "Check: result for a cropped copy"], ["poster_shot_56.png", 415 / 445, "Evidence: side by side"]];
  const h = 2.1; let x = M;
  shots.forEach((sh) => {
    const w = h / sh[1];
    s.addShape(pres.ShapeType.rect, { x: x - 0.02, y: 1.68, w: w + 0.04, h: h + 0.04, fill: { color: C.white }, line: { color: C.line, width: 1 } });
    s.addImage({ path: path.join(SHOTS, sh[0]), x, y: 1.7, w, h });
    s.addText(sh[2], { x, y: 1.7 + h + 0.12, w, h: 0.3, fontFace: BODY, fontSize: 12, bold: true, color: C.ink, align: "center", margin: 0, isTextBox: true });
    x += w + 0.22;
  });
  s.addNotes("Real screenshots of the running application. Point out the live steps while a work is registered, the verdict banner for a cropped copy, and the side-by-side evidence view.");
}

// 6. Evidence image ---------------------------------------------------------------------------------------
{
  const s = base("Evidence a person can check", "The output");
  const w = 8.6, h = w * 560 / 1280;
  s.addImage({ path: EVID, x: (W - w) / 2, y: 1.4, w, h });
  s.addText("Aligned images, a difference heat-map and a changed-region overlay (example from our test set).", { x: M, y: 1.4 + h + 0.15, w: 9, h: 0.3, fontFace: BODY, fontSize: 13, italic: true, color: C.mute, align: "center", margin: 0, isTextBox: true });
  s.addNotes("This is the part that makes the result checkable: where the images agree and where they differ. A local edit shows up as a region, not just a number.");
}

// 7. How we tested -----------------------------------------------------------------------------------------
{
  const s = base("How we tested it", "Evaluation");
  const stats = [["100", "original works"], ["1,200", "scripted edits (12 types)"], ["41", "real WhatsApp copies"], ["75", "AI edits (3 strengths)"], ["70", "look-alikes and unrelated images"], ["613", "other images in the registry"]];
  stats.forEach((st, i) => {
    const col = i % 3, row = Math.floor(i / 3); const x = M + col * 3.05, y = 1.4 + row * 1.2;
    card(s, x, y, 2.85, 1.0);
    s.addText(st[0], { x: x + 0.15, y: y + 0.1, w: 1.2, h: 0.8, fontFace: HEAD, fontSize: 28, bold: true, color: C.purple, margin: 0, valign: "middle", isTextBox: true });
    s.addText(st[1], { x: x + 1.3, y: y + 0.1, w: 1.45, h: 0.8, fontFace: BODY, fontSize: 12, color: C.ink, margin: 0, valign: "middle", isTextBox: true });
  });
  bullets(s, ["1,399 test images against a registry of 713 works", "Split by original: no original is on both the tuning and the test side",
    "Labels audited first; confidence bounds reported", "Every number can be re-derived from the stored run"], M, 3.85, 9, 1.35, 13);
  s.addNotes("Explain the dataset in one breath, then the protocol: split by original, audited labels, bounds. Be clear that this is our own dataset.");
}

// 8. Results ---------------------------------------------------------------------------------------------
{
  const s = base("What we measured", "Results");
  const stats = [["86.9%", "of altered copies get pixel-level evidence"], ["95.6%", "get some claim (evidence or lead)"], ["0 of 70", "look-alikes called evidence"], ["4.3 s", "median check on a CPU laptop"]];
  stats.forEach((st, i) => {
    const y = 1.35 + i * 0.95;
    s.addText(st[0], { x: M, y, w: 1.9, h: 0.8, fontFace: HEAD, fontSize: 26, bold: true, color: i === 2 ? C.green : C.purple, margin: 0, valign: "middle", isTextBox: true });
    s.addText(st[1], { x: M + 1.95, y, w: 2.2, h: 0.8, fontFace: BODY, fontSize: 12.5, color: C.ink, margin: 0, valign: "middle", isTextBox: true });
  });
  const labels = ["blur", "crop 10%", "JPEG q10", "crop 30%", "rotate 180", "screenshot", "rotate 90", "crop 50%", "resize 50%", "JPEG q30", "grayscale", "mirror"];
  const vals = [25, 62, 87, 90, 90, 95, 95, 96, 98, 100, 100, 100];
  s.addChart(pres.charts.BAR, [{ name: "Tier 1 %", labels, values: vals }], {
    x: 4.8, y: 1.15, w: 4.9, h: 3.9, barDir: "bar", chartColors: [C.purple], catAxisOrientation: "maxMin",
    showValue: true, dataLabelColor: C.ink, dataLabelFontSize: 10, dataLabelFormatCode: "0",
    catAxisLabelFontSize: 11, catAxisLabelColor: C.ink, valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" },
    valAxisMaxVal: 110, valAxisMinVal: 0, showLegend: false, showTitle: true, title: "Pixel evidence (Tier 1) by edit type, %", titleFontSize: 12, titleColor: C.mute,
  });
  s.addText("Measured on our own test set. Bound for \"0 of 70\": below 4.2% at 95% confidence.", { x: M, y: 5.0, w: 9, h: 0.25, fontFace: BODY, fontSize: 11.5, italic: true, color: C.mute, margin: 0, isTextBox: true });
  s.addNotes("Lead with the two ends of the chart: nearly everything survives JPEG, grayscale and mirror; blur and tiny crops are our weak spots. Always say 'on our own dataset' and give the bound for the zero.");
}

// 9. Limits and next -------------------------------------------------------------------------------------------
{
  const s = base("Honest limits, and what comes next", "Where we are");
  card(s, M, 1.4, 4.4, 3.6); card(s, M + 4.6, 1.4, 4.4, 3.6, "EEF9F4");
  s.addText("Limits today", { x: M + 0.2, y: 1.55, w: 4, h: 0.4, fontFace: HEAD, fontSize: 20, bold: true, color: C.red, margin: 0, isTextBox: true });
  bullets(s, ["Blurred copies and 10% crops are often missed", "Heavy AI regeneration cannot be linked by pixels",
    "Checks search only your own works", "First registration wins; no identity check yet",
    "Own dataset only; not yet compared with public benchmarks or SSCD"], M + 0.2, 2.05, 4.0, 2.9, 13.5);
  s.addText("Next (to 5 December)", { x: M + 4.8, y: 1.55, w: 4, h: 0.4, fontFace: HEAD, fontSize: 20, bold: true, color: C.green, margin: 0, isTextBox: true });
  bullets(s, ["Head-to-head with open baselines and a public benchmark", "A much larger negative set and a blind test set",
    "Faster checks and better blur and crop handling", "Private file storage, hardening, and a deployed demo",
    "Report with every limit stated"], M + 4.8, 2.05, 4.0, 2.9, 13.5);
  s.addNotes("Say the limits plainly before anyone asks. Then the next steps are the direct answer to each limit.");
}

// 10. Team ---------------------------------------------------------------------------------------------------
{
  const s = pres.addSlide(); s.background = { color: C.navy };
  s.addShape(pres.ShapeType.rect, { x: 0, y: 0, w: 0.12, h: 5.625, fill: { color: C.purple }, line: { color: C.purple, width: 0 } });
  s.addText("Thank you", { x: 0.7, y: 0.7, w: 8, h: 0.9, fontFace: HEAD, fontSize: 40, bold: true, color: C.white, margin: 0, isTextBox: true });
  const team = [["Aayush Malhotra", "24CS051"], ["Vivek Maheshwari", "24CS050"], ["Manav Lathiya", "24CS048"]];
  team.forEach((t, i) => {
    const x = 0.7 + i * 3.0;
    s.addShape(pres.ShapeType.roundRect, { x, y: 2.0, w: 2.8, h: 1.1, fill: { color: "1F2A4D" }, line: { color: "33427A", width: 1 }, rectRadius: 0.08 });
    s.addText([{ text: t[0], options: { bold: true, fontSize: 16, color: C.white, breakLine: true } }, { text: t[1], options: { fontSize: 13, color: "9FB0D0" } }],
      { x, y: 2.0, w: 2.8, h: 1.1, fontFace: BODY, align: "center", valign: "middle", margin: 0, isTextBox: true });
  });
  s.addText("Mentor: Prof. Pinal M. Hansora, Professor, CSE Dept.   |   Group Id: CS26052", { x: 0.7, y: 3.5, w: 8.6, h: 0.4, fontFace: BODY, fontSize: 14, color: "CBD5EE", margin: 0, isTextBox: true });
  s.addText("Questions and guidance welcome.", { x: 0.7, y: 4.3, w: 8.6, h: 0.5, fontFace: BODY, fontSize: 18, italic: true, color: "9FB0D0", margin: 0, isTextBox: true });
  s.addNotes("Close by asking for guidance on the next steps: which public benchmark to trust, and how a slow verification stage should sit behind a fast first stage.");
}

pres.writeFile({ fileName: OUT }).then(() => console.log("wrote", OUT));
