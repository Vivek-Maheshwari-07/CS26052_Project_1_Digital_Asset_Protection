"""Final hands-on test, part 2: AI edits. One original and three real Gemini edits of it (light, medium, heavy) from our own
dataset, copied unchanged into dataset_external/final_test/ai_edits/ and graded offline with the frozen gate (G2-G4, v2.0.0).

    python -I backend/eval/make_final_ai_test.py

Why this triplet: of the 17 photo originals with AI edits, the commonest outcome pattern offline is light -> evidence,
medium -> lead, heavy -> nothing (light 11 evidence / 6 lead; medium 9 lead / 8 nothing; heavy 17 nothing), and
orig_093 (a night drone show, no people) follows it. It is development data (the gate was tuned on it), so this run tests
the live platform, not generalisation; the sealed test is the unbiased number."""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_final_test as m  # noqa: E402  (sets UPLOAD_DIR and GATE_CONFIG before the gate is imported)

D = os.path.join(m.ROOT, "dataset")
OUT = os.path.join(m.OUT, "ai_edits")
ORIGINAL = os.path.join(D, "originals", "orig_093__photo_night__drone_trophy.jpg")
EDITS = [  # file, source, what the AI was asked to change, expected, why
    ("A1_ai_light.png", "orig_093__ai_light__gemini__green_lights.png", "Light: recolour the lit lettering under the trophy green", "Evidence",
     "One local change; everything else is untouched, so the aligned pixels still match."),
    ("A2_ai_medium.png", "orig_093__ai_medium__gemini__sunset_clouds.png", "Medium: replace the night sky with sunset clouds", "Lead",
     "The layout survives, but a large part of the image is regenerated, so the pixels no longer prove copying."),
    ("A3_ai_heavy.png", "orig_093__ai_heavy__gemini__fireworks.png", "Heavy: re-imagine the scene as fireworks", "Nothing found (or similarity only)",
     "The AI redrew the whole image; nothing aligns, so no claim is made. At most a similarity-search signal."),
]


def main():
    assert m.settings.version == "2.0.0"
    os.makedirs(OUT, exist_ok=True)
    orig = os.path.join(OUT, "A0_ORIGINAL_register_this.jpg")
    shutil.copyfile(ORIGINAL, orig)
    rows = []
    for k, (name, src, what, expected, why) in enumerate(EDITS, 1):
        dst = os.path.join(OUT, name)
        shutil.copyfile(os.path.join(D, "ai_edits", src), dst)  # unchanged: these are the AI tool's own output files
        rows.append((name, what, expected, why, *m.grade(orig, dst, f"ai{k}")))
    md = ["# Final hands-on test: AI edits", "",
          "Original: `A0_ORIGINAL_register_this.jpg` (dataset `orig_093`, a phone photo of a night drone show). Edits made with "
          "Google Gemini, copied unchanged. Development data: the gate was tuned on this set.", "",
          "1. In the same account as the first test, register `A0_ORIGINAL_register_this.jpg` (the registry then holds two works, so "
          "the search also has to pick the right one).",
          "2. Check `A1`, `A2` and `A3` one at a time and screenshot each result page and its evidence page.", "",
          "| file | what the AI changed | expect on screen | gate offline | internal grade | matched points | leftover shift px | changed area |",
          "|---|---|---|---|---|---|---|---|"]
    print("| file | expected | gate | grade | inliers | flow | changed |")
    for name, what, expected, why, shown, g, inl, _flip, flow, ch in rows:
        print(f"| {name} | {expected} | {shown} | {g} | {inl} | {flow} | {ch} |")
        md.append(f"| `{name}` | {what} | **{expected}** | {shown} | {g} | {inl} | {flow if flow is not None else '-'} | "
                  f"{f'{ch:.1%}' if ch is not None else '-'} |")
    md += ["", *[f"- **{name}**: {why}" for name, _, _, why, *_ in rows], ""]
    with open(os.path.join(OUT, "EXPECTED_AI.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    m.OUT = OUT
    m.overview([("A0_ORIGINAL_register_this.jpg", "A0 original (register)")] + [(r[0], r[0][:-4]) for r in rows],
               os.path.join(OUT, "overview_ai.jpg"))
    print("written to", OUT)


if __name__ == "__main__":
    try:
        main()
    finally:
        shutil.rmtree(os.environ["UPLOAD_DIR"], ignore_errors=True)
