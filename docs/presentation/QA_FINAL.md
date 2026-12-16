# Final presentation: Q&A sheet

Group CS26052, 5 Dec 2026. Short, honest answers. Every number is from the stored results (`docs/evaluation/BLIND_RESULTS.md`, `docs/evaluation/BASELINES.md`, `docs/report/FINAL_REPORT.md`). If a question is not here, say what was measured and what was not; never guess a number.

## Numbers to know by heart

| Fact | Number |
|---|---|
| Sealed blind test | 1,400 checks, 160 photos from 4 unseen phones, run once per version |
| Real Facebook and WhatsApp copies shown as evidence | 151 of 160 (94.4%), every one claimed |
| Collages and picture-in-picture: original found | 105 of 120 (87.5%), was 33.3% |
| Unrelated photos wrongly claimed | 0 of 2,000 (upper bound 0.15%) |
| Same-scene photos wrongly called evidence | 6 of 160: three near-identical frame pairs, 0.1, 3 and 0 s apart |
| Wrong-work proofs on true copies | 17 (was 29) |
| Median check time | 4.16 s on a laptop CPU (was 3.48 s) |
| Development set | 1,399 checks, evidence 84.4%, any claim 95.6%, 0 of 70 negatives as evidence |
| Tests | 168 automated backend tests; configuration pinned by its hash |

## The idea

**What does the system do, in one sentence?**
It keeps a dated record of your original images and checks a suspected copy against them, showing pixel-level evidence when there is some and saying "lead" when there is not.

**Why not just use a similarity score?**
A score cannot answer "why do you say this is a copy?". We align the copy onto the original and compare pixels, and we show the overlay, heat-map, changed regions and matched points, so a person can check the claim.

**How is this different from Google Lens or TinEye?**
A reverse image search finds similar pictures on the web. We answer a narrower question for your own registered works: does this suspect derive from your original, with pixel-level proof and a dated record. We do not search the web.

**Does the certificate prove I made the work?**
No. It proves when the file was registered (a hash chain plus an OpenTimestamps proof anchored in Bitcoin). It does not prove authorship, and it is not legal advice.

## Method

**How do you know you did not tune on the test?**
We wrote the blind protocol and seven pass/fail expectations before the run, checksummed them, used four phones never seen in development, ran each version once, and tuned nothing afterwards. Results are reported as they came out, including the failures.

**What is leave-one-out?**
When a photo is used as a suspect, it is removed from the registry for that check, so it can never match itself. We verified this on all 800 baseline rows.

**Where does the data come from?**
Our own dataset (100 originals in 18 categories, 1,200 scripted edits, real WhatsApp copies, Gemini AI edits), plus public sets: VISION phone photographs with real Facebook and WhatsApp copies, INRIA Copydays, MagicBrush AI edits and 2,000 COCO photographs as unrelated images.

**Why should we trust the bounds?**
They are one-sided Clopper-Pearson 95% upper bounds. Zero out of 2,000 still means up to 0.15% could happen; we report the bound, not "zero".

## The results and the decision

**The pre-registered rule picked v1.3.0. Why did you deploy v2.0.0?**
The rule's bar on same-scene false evidence (at most 3%) failed for both versions equally, 6 of 160 each, so it could not tell them apart. After the run we chose v2.0.0 by judgement, and we say so: it finds far more collages (33% to 87.5%), makes fewer wrong-work proofs (29 to 17, none introduced, sign test p = 0.0005) and keeps every claim, at the cost of about 6 points of evidence (58 proofs became leads) and 0.7 s per check.

**Isn't choosing after seeing the results a problem?**
It is a judgement, not a passed test, and the report labels it that way. The decomposition was recomputed exactly from stored runs; it shows the collage gain comes from the query tiles and the wrong-work gain from the stricter rule. Any further change needs fresh data.

**Which expectations failed?**
Expectation 1 (same-scene false evidence at most 3%) failed for both versions. The evidence part of expectation 4 failed for v2.0.0 (76.5% against 82.5%; the any-claim part passed, 905 = 905). The other five passed.

**What are the six false evidences?**
Three pairs of frames taken 0.1, 3 and 0 seconds apart: the camera barely moved, so the pixels agree as if one were a copy. Every baseline also matches these pairs. The evidence page now shows both capture times and the gap, and says that pixel agreement cannot separate such frames.

**Why not use the capture time to downgrade them?**
It would separate only two of the three pairs (one pair has identical timestamps), none of 179 sampled shared copies keeps a capture time, and anyone can rewrite metadata. So it is shown for review and never used to grade.

## Against other methods

**Is SSCD not better?**
SSCD puts the true work first more often (96.3% top-1) and is much faster. But at 1% false positives it finds 49.2%, it found no work inside a collage, and it cannot show pixel-level proof. Different question: "related?" against "can the derivation be shown?".

**Why is the gate slower?**
It aligns and compares pixels: about 4 seconds per check on a laptop CPU. The live view shows each stage while it runs. A fast first stage (SSCD) in front of the slow proof is the next step.

## Limits

**What does the system miss?**
Heavy blur (14% evidence, 98% any claim on the development set), very small crops (62%), print-and-scan and paint, large AI edits (lead only) and fully regenerated images (cannot be linked by pixels). Each is listed in the flaw catalogue, F1 to F12.

**What about AI-generated images?**
Light AI edits usually still give evidence for the unchanged regions (68% on our set); larger edits give a lead; regenerated images are not linked. Declared AI metadata (C2PA, IPTC) is shown when the file carries it; all 75 Gemini edits declared it.

**Why is a recolour barely visible in the heat-map?**
The pixel comparison works on brightness. A change of colour at similar brightness (the green lettering in our AI-edit demo) hardly registers, so the changed-regions map under-reports it. The grade is unaffected: the rest of the image still matches. A colour-aware comparison is future work.

**How big a registry did you test?**
Up to 2,890 works in the scale test; the deployed demo is small. 5,000+ works needs an approximate-nearest-neighbour index (future work).

## Engineering and privacy

**Can other users see my images?**
No. A check searches only your own works, and images are served only through signed links that expire after six hours. Security headers and rate limits are on every request.

**What happens if the server restarts during a check?**
Finished jobs are stored in the database for an hour, so the result is still there; a check that was running must be started again.

**How is it deployed?**
Docker images for the backend (CPU, models built in) and the frontend, plus MongoDB, via one compose file. The host needs about 3 GB of memory.

**What is Mark?**
The in-app assistant. It answers questions about the results and limits from the measured facts, instantly, and carries out app commands. Open questions go to a small language model running locally (Qwen 2.5, 1.5B) when one is available. The microphone is used only when you press the mic or turn on "Hey Mark".

**Is Mark an LLM that can make things up?**
The answers about results come from pre-written facts, not from the model. The model is told to use only those facts, and every reply says where it came from.

## If something goes wrong in the demo

- **A check is slow:** the first check after start-up loads the models (up to a minute). Say so and keep talking over the live view.
- **The deployment is down:** switch to the recorded video and the local build.
- **A result is a lead, not evidence:** that is the system working as designed; explain why from the measurements on the page.
