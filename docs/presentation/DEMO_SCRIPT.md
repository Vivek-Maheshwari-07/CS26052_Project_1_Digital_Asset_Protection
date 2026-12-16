# Demo script and fallback pack (5 Dec 2026)

Files: `dataset_external/demo_pack/1_register/` (six originals) and `dataset_external/demo_pack/2_check/` (seven suspects), built by
`python -I backend/eval/make_demo_pack.py`, which also re-checks every expected grade with the gate's own code (frozen v2.0.0).
The folder is git-ignored: the photos come from our dataset and from VISION (CC BY-SA 4.0), Copydays-style edits of Unsplash images,
and COCO; they are not redistributed.

## Before the demo (the day before, and again 30 minutes before)
1. Fresh account on the demo system (deployed or local). Register the six originals in `1_register/` (title = file name without the letter, creator = your name). Wait for each certificate.
2. Run one check (any suspect) to load the models: the **first check after start-up can take up to a minute**. Do this before the audience arrives.
3. Close other heavy programs on the laptop (the models need about 1.5 GB of free memory).
4. If Mark's local model will be shown: start Ollama and ask Mark one open question to load it. Otherwise ask only the chips (they answer from the measured results without the model).
5. Open in tabs: the landing page, the dashboard, the tutorial page, and the recorded video (fallback).

## The live run (about 6 minutes)
| # | Upload in "Check a copy" | Expected result (verified) | What to say |
|---|---|---|---|
| 1 | `1_cropped_copy.jpg` | **Evidence** on "valley at sunset" (836 matched points, 0.04 px) | "A 30% crop. The copy snaps into place and the pixels agree. Here are the four proof images." Open the evidence page, then **Download report (PDF)**. |
| 2 | `2_screenshot.jpg` | **Evidence** (3,055 points) | "A phone screenshot with a status bar and frame: still pixel evidence." |
| 3 | `3_whatsapp_copy.jpg` | **Evidence** (3,125 points) | "A real WhatsApp round-trip from a public phone dataset." |
| 4 | `4_blurred_repost.jpg` | **Lead** (144 points, 0.32 px) | "Blur destroys fine detail, so the system refuses to call it proof. A person reviews it." |
| 5 | `5_same_hall_other_photo.jpg` | **Lead** (247 points, 1.65 px) | "A different photo of the same hall. Related, never called evidence. This is the failure we fixed in v2.0.0." |
| 6 | `6_collage.jpg` | **Evidence**, original found inside the 2 x 2 grid | "The work fills a quarter of a collage. None of the five baselines found these; we find 87.5%." |
| 7 | `7_unrelated_photo.jpg` | **Nothing found** | "An unrelated photo: no claim. Zero of 2,000 on the sealed test." |

Then: the public verify page of one work (QR on the certificate), the tutorial film for 20 seconds, and Mark: "How accurate is it?" and "What are the limits?".

The verification above ran alignment, comparison and grading directly on each pair. The live system first has to **find** the original among your works (CLIP/DINOv2, plus collage tiles for 6); that step is checked in the end-to-end run the day before. If a live result differs, show it and explain it from the measurements on the page; do not re-run until it "works".

## If something goes wrong
- **A check is slow:** keep talking over the live view; it shows each stage on the photo. The first check loads the models.
- **The deployment is down or the Wi-Fi fails:** switch to the local build (below), or to the recorded video.
- **The laptop runs out of memory:** close the browser tabs you do not need; if the backend stops, restart it (one command below) and use the video meanwhile.

## Fallback pack
- **Recorded video** of this exact script (full cut and a 90-second cut), recorded 17 to 19 Nov, kept on the laptop and on a USB stick.
- **Local build that runs offline:** MongoDB running locally, then in `backend`: `venv\Scripts\python -m uvicorn app.main:app --port 8000` (with `GATE_CONFIG=config_v2.yaml`), and in `frontend`: `npm run build` once, then `npm run preview -- --port 5173`. The demo account and the six registered works must already exist in the local database.
- **Static material:** `docs/presentation/Digital_Asset_Provenance_Final_Deck.pdf` (presents without PowerPoint), `docs/figures/screens/` (screenshots of every page), `docs/figures/screens/sample_evidence_report.pdf`.
