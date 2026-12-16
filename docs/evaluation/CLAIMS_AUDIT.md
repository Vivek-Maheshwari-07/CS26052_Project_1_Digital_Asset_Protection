# Claims audit (Day 2, 26 Oct 2026)

Every user-facing statement that could be challenged, where it was, what the evidence says, and what was done.
Rule going forward: a statement must be true of the code, labelled as an example, or labelled as not tested here.
Numbers come from `backend/eval/results_gate/20261011_final` (via `frontend/src/data/results.json`) unless noted.

## Fixed

| # | statement (before) | where | evidence | fix |
|---|---|---|---|---|
| 1 | "Prove you made it first, and catch every altered copy" | landing hero | the system proves existence at a time, not authorship; 86.9% Tier 1, not "every" | "Keep a dated record of your work, and check suspected copies against it" |
| 2 | "no way today to prove who came first" | landing | unsupported market claim | "want a dated record ... and a way to review suspected copies" |
| 3 | "Same coverage, far fewer false alarms" | landing | gate evidence 86.8% vs classic strict 72.6% (not "same") | "More evidence, fewer false alarms"; "70% of the 20 near-identical look-alikes in our test" |
| 4 | "Tested on a dataset built to break it"; "978 distractor works" | landing | 978 files but 613 distinct (365 byte duplicates) | "Tested on a varied dataset"; "613 other distinct works" |
| 5 | "published dataset", "monitor for altered copies", "under a minute" | landing | dataset not published; no monitoring; cold start can exceed a minute | "our own test dataset"; "check suspected copies"; "see how a check works" |
| 6 | "A takedown request should never rest on a guess", "From upload to proof" | landing | implies legal use | "A dispute ...", "From upload to evidence" |
| 7 | "timestamp it in Bitcoin" | landing | submitted via OpenTimestamps; confirms hours later | "through OpenTimestamps (anchored in Bitcoin)" |
| 8 | "Legal Evidence", "Conclusive pixel proof", "LEGAL PROVENANCE SECURED", "DMCA takedowns" | twin data, 3D viewport | legal weight not reviewed; Tier 1 is evidence of derivation | "Evidence of derivation, not legal proof"; "REGISTRATION RECORDED" |
| 9 | "False Positive Rate 0.0% (Verified)", "Zero false evidence", "0.0% false accusations" | twin data | 0 of 70 tested, 95% upper bound 4.2% | "0 of 70 look-alikes called evidence" |
| 10 | "tamper-proof", "immutable", "guaranteed", "cryptographically unforgeable" | twin data, 3D viewport | a hash chain is tamper-evident; C2PA is signed but easily stripped | "tamper-evident"; "Each entry includes the previous entry hash, so changes are detectable" |
| 11 | "MAGSAC++ ... 4000 iterations", "100% precision in homography" | Mark prompt, twin data | config: 4,000 SIFT features; OpenCV USAC MAGSAC with 5 px threshold; no such precision measured | "MAGSAC"; settings quoted from `config.yaml` |
| 12 | "Top-8 retrieved", "Rank #1 (score 0.941)", "Rank #1 even in large registries" | twin data | `k_candidates: 3` per model, merged; true original in the list for 99.7% of scripted edits (10% crops 97%) | measured numbers used |
| 13 | "Bitcoin Mainnet", "Merkle root ... confirmed" | twin data, viewport | we submit the entry hash to OpenTimestamps calendars; confirmation takes hours | "Bitcoin timestamp: submitted" |
| 14 | "descriptors pre-cached in MongoDB", "instant sub-second" | twin data | cached as files on disk; no latency measured for this | "cached on disk" |
| 15 | "Instagram/WhatsApp compression", "Competitor tools ... falsely accuse artists", "gold standard", "ORB failed our crop benchmark" | twin data | no competitor or ORB/AKAZE/RAFT test was run | removed; every alternative now says "Not tested here" unless we tested it |
| 16 | sibling pairs separated by "sensor noise correlation" | twin data | `noise_ncc` is logged but not used to grade | text says so; limit stated (tripod frames may pass) |
| 17 | "Stored copies are re-encoded without EXIF" (my first draft of the new text) | twin data | the stored original keeps its EXIF/GPS | stated as a known gap |
| 18 | "Resolution 1024×1024", "1,420 pts", "312 pairs", "0.84 px", "Work #38906" | 3D viewport and cards | illustrative numbers | header tag "EXAMPLE VALUES FOR ILLUSTRATION"; some labels changed to limits or "(example)" |
| 19 | Mark: pages `/works` and `/discover` | Mark prompt, replies | routes do not exist (redirected to the landing page) | real routes only (`/dashboard`, `?tab=works`, `?tab=checks`); server-side and client-side allowlists; tests |
| 20 | Mark: "two-tier pHash and SIFT-MAGSAC++ pipeline", "survives watermarks", "detect AI inpainting", "mint certificate" | Mark replies | wrong description of the pipeline; overstated | replies rewritten; the prompt forbids accuracy, legal and authorship claims |
| 21 | Mark: "running on local Qwen", "Thinking on GPU", "Active" | Mark UI | voice input uses the browser speech service (may be cloud); GPU not guaranteed | greeting states what is local and what is not; "Thinking..." |
| 22 | film title "How a photo becomes proof"; dashboard "certificate of proof"; evidence "Proof of prior registration" | film, dashboard, evidence page | certificate records registration time | "evidence", "certificate of registration", "Registration record" |
| 23 | "Comparison with Industry Alternatives" | tech modal | not a benchmark | "Alternatives, and what we know about them" with a tested / not tested column |

## Still open (not wording problems)

- "Pixel evidence of copying" is the label for Tier 1 in the product. It means evidence of derivation, not proof of infringement; the statement text already says "evidence of derivation". Consider "Pixel evidence of derivation" with the Day 34 UI pass.
- ~~A duplicate-registration refusal returns another creator's `owner_name` and work id~~ fixed on Day 3: the refusal now returns only `confidence` for another creator's work.
- Stored originals keep EXIF/GPS (Day 31 with the chain v4 work).
- Twin cards still use example values (now labelled). Day 34 decides whether to keep them or generate the page from the real config.

## Checks run

`pytest` (116 passed), `ruff` (backend, F and E9 rules clean for changed files), `vite build` (ok), `oxlint` (only the earlier style warnings), manual browser check of the landing page and a technique modal.
