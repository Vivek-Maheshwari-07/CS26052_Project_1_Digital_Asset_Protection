"""Capture deck screenshots of the running app with headless Chrome (DevTools protocol; no extra downloads).

usage: python capture_screens.py <out_dir> <token> <evidence_url> <lead_url> <check_url>
The app must be running (frontend on :5173, backend on :8000). The token is put in localStorage, as the app does after a login.
Pass the evidence/lead/check paths of real gate results to screenshot (see docs/archive/PLAN_LOG.md, 13 Nov)."""
import asyncio
import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request

import websockets

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
BASE = "http://localhost:5173"
OUT, TOKEN, EVID, LEAD, CHECK = sys.argv[1:6]
SHOTS = [  # (file, path, width, height, scroll_y, full_page, needs_login)
    ("01_landing_hero.png", "/", 1440, 900, 0, False, False),
    ("02_landing_sealed_test.png", "/#results", 1440, 900, 0, False, False),
    ("03_sign_in.png", "/login", 1440, 900, 0, False, False),
    ("04_dashboard.png", "/dashboard", 1440, 900, 0, False, True),
    ("05_check_result.png", CHECK, 1440, 900, 0, False, True),
    ("06_evidence_verdict.png", EVID, 1440, 900, 0, False, True),
    ("07_evidence_proof.png", EVID, 1440, 900, 760, False, True),
    ("08_evidence_full.png", EVID, 1440, 900, 0, True, True),
    ("09_lead_verdict.png", LEAD, 1440, 900, 0, False, True),
    ("10_tutorial.png", "/how-it-works", 1440, 900, 0, False, False),
    ("11_mobile_landing.png", "/", 390, 844, 0, False, False),
    ("12_mobile_evidence.png", EVID, 390, 844, 0, False, True),
]


async def main():
    os.makedirs(OUT, exist_ok=True)
    prof = tempfile.mkdtemp(prefix="cdp_")
    proc = subprocess.Popen([CHROME, "--headless=new", "--remote-debugging-port=9333", f"--user-data-dir={prof}", "--no-first-run",
                             "--hide-scrollbars", "--force-color-profile=srgb", "about:blank"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            try:
                tabs = json.load(urllib.request.urlopen("http://127.0.0.1:9333/json"))
                ws_url = next(t["webSocketDebuggerUrl"] for t in tabs if t.get("type") == "page")
                break
            except Exception:
                time.sleep(0.3)
        async with websockets.connect(ws_url, max_size=200_000_000) as ws:
            n = 0

            async def cmd(method, **params):
                nonlocal n
                n += 1
                my = n
                await ws.send(json.dumps({"id": my, "method": method, "params": params}))
                while True:
                    msg = json.loads(await ws.recv())
                    if msg.get("id") == my:
                        if "error" in msg:
                            raise RuntimeError(msg["error"])
                        return msg.get("result", {})

            await cmd("Page.enable")
            await cmd("Runtime.enable")
            await cmd("Page.navigate", url=BASE + "/")
            await asyncio.sleep(2)
            for name, path, w, h, sy, full, login in SHOTS:
                await cmd("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=2, mobile=w < 600)
                await cmd("Runtime.evaluate", expression=(f"localStorage.setItem('token', {json.dumps(TOKEN)})" if login
                                                         else "localStorage.removeItem('token')"))
                await cmd("Page.navigate", url=BASE + path)
                await asyncio.sleep(12 if "how-it-works" in path else 2.5)
                if path.endswith("#results"):
                    await cmd("Runtime.evaluate", expression="window.scrollTo(0, document.querySelector('.lp-strip').getBoundingClientRect().top + window.scrollY - 330)")
                elif sy:
                    await cmd("Runtime.evaluate", expression=f"window.scrollTo(0, {sy})")
                await asyncio.sleep(0.8)
                params = {"format": "png", "captureBeyondViewport": full}
                if full:
                    dims = await cmd("Runtime.evaluate", expression="JSON.stringify([document.documentElement.scrollWidth, document.documentElement.scrollHeight])",
                                     returnByValue=True)
                    sw, sh = json.loads(dims["result"]["value"])
                    params["clip"] = {"x": 0, "y": 0, "width": sw, "height": sh, "scale": 1}
                shot = await cmd("Page.captureScreenshot", **params)
                open(os.path.join(OUT, name), "wb").write(base64.b64decode(shot["data"]))
                print("saved", name)
            # the evidence page printed to PDF, exactly as "Download report (PDF)" does in a browser
            await cmd("Emulation.setDeviceMetricsOverride", width=1240, height=1754, deviceScaleFactor=1, mobile=False)
            await cmd("Runtime.evaluate", expression=f"localStorage.setItem('token', {json.dumps(TOKEN)})")
            await cmd("Page.navigate", url=BASE + EVID)
            await asyncio.sleep(3)
            pdf = await cmd("Page.printToPDF", printBackground=True, preferCSSPageSize=True)
            open(os.path.join(OUT, "sample_evidence_report.pdf"), "wb").write(base64.b64decode(pdf["data"]))
            print("saved sample_evidence_report.pdf")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
        shutil.rmtree(prof, ignore_errors=True)  # the throwaway Chrome profile (about 240 MB)


asyncio.run(main())
