"""Render docs/presentation/deck/final_deck.html into the presentation files (headless Chrome + python-pptx, no downloads).

    python build_final_deck.py        (run with the system Python, which has python-pptx and websockets? see below)

Outputs: docs/presentation/Digital_Asset_Provenance_Final_Deck.pdf (vector text, for presenting from a PDF viewer),
docs/presentation/deck/slides/slide_NN.png (one image per slide) and docs/presentation/Digital_Asset_Provenance_Final_Deck.pptx
(one full-slide image per slide, with speaker notes; edit the HTML and re-run to change content)."""
import asyncio
import base64
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request

DOCS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML = os.path.join(DOCS, "presentation", "deck", "final_deck.html")
SLIDES = os.path.join(DOCS, "presentation", "deck", "slides")
PDF = os.path.join(DOCS, "presentation", "Digital_Asset_Provenance_Final_Deck.pdf")
PPTX = os.path.join(DOCS, "presentation", "Digital_Asset_Provenance_Final_Deck.pptx")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

NOTES = [
    "Introduce the team in one line each. The idea in one sentence: register an original, check a suspected copy, see evidence, and its limits. 20 seconds.",
    "The hard part is not finding similar images; it is explaining the result. Our three parts: register, check, evidence. Stress 'only your own works'.",
    "Walk left to right. Each stage exists because a test failed without it. Mention the frozen v2.0.0 config pinned by its hash.",
    "Landing page, dashboard, check result. Point out that the landing page shows the limit (6 of 160) next to the good numbers, and that the grade comes first.",
    "A real result from the gate's own code on a dataset pair: 836 matched points, 0.04 px leftover shift. Every number on the page links to an image. The limit is printed under every evidence claim.",
    "The four proof images: overlay, heat-map, changed regions, matched points. This is what a reviewer looks at; the grade is only a summary of it.",
    "At the mid-term we promised six things. Five are done; faster checks is not, and we say so: the collage search costs 0.7 s.",
    "We wrote the protocol and the pass/fail expectations before the blind run, checksummed them, ran each version once and did not tune afterwards.",
    "Read the table top to bottom. Expectation 1 failed for both versions; the single-edit evidence part of 4 failed for v2.0.0. Everything else passed.",
    "Read the quote. The rule's outcome only says v2.0.0 did not clear a bar that neither version clears. The decomposition shows which part of v2.0.0 does what.",
    "Baselines are much faster and beat our evidence rate on blur and shrinking. None found a work inside a collage and none can show pixel-level proof. Different question, different cost.",
    "The six false evidences are three pairs of near-identical frames, 0.1, 3 and 0 seconds apart. Say the other limits before anyone asks. A certificate proves when, not who.",
    "Private by design, verifiable, reproducible. Mark answers from the measured results; the local model is optional. Only aligned-pixel agreement is called evidence.",
    "Next steps map to the stated limits. Everything new needs fresh data: the blind set is spent.",
    "Thank the mentor and the panel; invite questions and guidance.",
]


async def render():
    import websockets
    os.makedirs(SLIDES, exist_ok=True)
    prof = tempfile.mkdtemp(prefix="deck_")
    proc = subprocess.Popen([CHROME, "--headless=new", "--remote-debugging-port=9335", f"--user-data-dir={prof}", "--allow-file-access-from-files",
                             "--hide-scrollbars", "--force-color-profile=srgb", "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:
                ws_url = next(t["webSocketDebuggerUrl"] for t in json.load(urllib.request.urlopen("http://127.0.0.1:9335/json")) if t["type"] == "page")
                break
            except Exception:
                time.sleep(0.3)
        async with websockets.connect(ws_url, max_size=300_000_000) as ws:
            n = [0]

            async def cmd(m, **pa):
                n[0] += 1
                i = n[0]
                await ws.send(json.dumps({"id": i, "method": m, "params": pa}))
                while True:
                    r = json.loads(await ws.recv())
                    if r.get("id") == i:
                        if "error" in r:
                            raise RuntimeError(r["error"])
                        return r.get("result", {})

            await cmd("Page.enable")
            await cmd("Emulation.setDeviceMetricsOverride", width=1280, height=720, deviceScaleFactor=1.5, mobile=False)
            await cmd("Page.navigate", url="file:///" + HTML.replace("\\", "/"))
            await asyncio.sleep(3)
            count = (await cmd("Runtime.evaluate", expression="document.querySelectorAll('.slide').length", returnByValue=True))["result"]["value"]
            for k in range(count):
                await cmd("Runtime.evaluate", expression=f"document.querySelectorAll('.slide')[{k}].scrollIntoView()")
                await asyncio.sleep(0.25)
                y = (await cmd("Runtime.evaluate", expression=f"document.querySelectorAll('.slide')[{k}].getBoundingClientRect().top + window.scrollY",
                               returnByValue=True))["result"]["value"]
                shot = await cmd("Page.captureScreenshot", format="png", captureBeyondViewport=True,
                                 clip={"x": 0, "y": y, "width": 1280, "height": 720, "scale": 1})
                open(os.path.join(SLIDES, f"slide_{k + 1:02d}.png"), "wb").write(base64.b64decode(shot["data"]))
            pdf = await cmd("Page.printToPDF", printBackground=True, preferCSSPageSize=True)
            open(PDF, "wb").write(base64.b64decode(pdf["data"]))
            return count
    finally:
        proc.terminate()


def build_pptx(count):
    from pptx import Presentation
    from pptx.util import Emu
    prs = Presentation()
    prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)
    blank = prs.slide_layouts[6]
    for k in range(count):
        s = prs.slides.add_slide(blank)
        s.shapes.add_picture(os.path.join(SLIDES, f"slide_{k + 1:02d}.png"), 0, 0, width=prs.slide_width, height=prs.slide_height)
        s.notes_slide.notes_text_frame.text = NOTES[k] if k < len(NOTES) else ""
    prs.core_properties.title = "Digital Asset Provenance: final presentation"
    prs.save(PPTX)


if __name__ == "__main__":
    if sys.argv[1:] == ["pptx"]:
        build_pptx(len([f for f in os.listdir(SLIDES) if f.endswith(".png")]))
        print("pptx written")
    else:
        print("slides:", asyncio.run(render()))
