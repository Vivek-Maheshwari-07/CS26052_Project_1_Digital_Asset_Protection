# Documentation index

Files keep their original names and locations because the final report, the decks and the build scripts cite them by path.
This page is the map.

## Start here
| Read | For |
|---|---|
| [FINAL_REPORT.md](FINAL_REPORT.md) | The project report (also as `.docx` / `.pdf`) |
| [PROJECT_RECORD.md](PROJECT_RECORD.md) | Consolidated, report-ready record of what was built and decided |
| [GATE_PIPELINE.md](GATE_PIPELINE.md) | How the verification gate works, step by step |
| [DEMO_SCRIPT.md](DEMO_SCRIPT.md) | Live demo script and fallback pack |

## Deploy and run
| Read | For |
|---|---|
| [DEPLOY_TUNNEL.md](DEPLOY_TUNNEL.md) | **Free, no signup:** run on your computer and share a public HTTPS link (Cloudflare quick tunnel) |
| [DEPLOY_ORACLE.md](DEPLOY_ORACLE.md) | **Free:** the whole app on one Oracle Cloud Always Free server with HTTPS |
| [DEPLOY_HF.md](DEPLOY_HF.md) | Hugging Face Space (backend, needs PRO) + Vercel (frontend) + MongoDB Atlas |
| [DEPLOYMENT.md](DEPLOYMENT.md) | Local `docker compose up`, one-server notes, what is checked in tests |
| [DEPLOY_STEPS.md](DEPLOY_STEPS.md) | Earlier (14 Nov) deployment plan, kept as a record |
| [TEST_PLAN.md](TEST_PLAN.md) | Live test plan run before Round 2 (results in `evidence/round2/`) |

## Results and evaluation
| Read | For |
|---|---|
| [BLIND_PROTOCOL.md](BLIND_PROTOCOL.md), [BLIND_RESULTS.md](BLIND_RESULTS.md) | Sealed blind test: protocol written first, then results |
| [BASELINES.md](BASELINES.md) | pHash, PDQ, CLIP, DINOv2, SSCD versus the gate |
| [EXTERNAL_DATA_RESULTS.md](EXTERNAL_DATA_RESULTS.md) | Real platform copies, print-and-scan, AI edits |
| [GATE_AUDIT.md](GATE_AUDIT.md), [AI_EDIT_GRADE.md](AI_EDIT_GRADE.md) | Gate v2.1: AI-image audit and the "likely edited copy" grade |
| [FLAW_CATALOGUE.md](FLAW_CATALOGUE.md), [CLAIMS_AUDIT.md](CLAIMS_AUDIT.md) | Known flaws and an audit of every claim |
| [MODEL_CARD.md](MODEL_CARD.md), [DATA_CARD.md](DATA_CARD.md), [DATASET_SPEC.md](DATASET_SPEC.md) | Model card, data card, dataset layout |
| [THIRD_PARTY_DOWNLOADS.md](THIRD_PARTY_DOWNLOADS.md), [AI_USE_DISCLOSURE.md](AI_USE_DISCLOSURE.md) | What was downloaded and how it was verified; AI tools used |

## Planning history (records, not instructions)
[IMPLEMENTATION_PLAN_OCT21.md](IMPLEMENTATION_PLAN_OCT21.md), [PLAN_DEC5.md](PLAN_DEC5.md), [PLAN_FINAL_SPRINT.md](PLAN_FINAL_SPRINT.md),
[PLAN_LOG.md](PLAN_LOG.md) (one entry per working day), [PIPELINE_STATUS_REPORT.md](PIPELINE_STATUS_REPORT.md), [FRONTEND_AUDIT.md](FRONTEND_AUDIT.md),
[VAULT_BUILD_PLAN.md](VAULT_BUILD_PLAN.md), [VAULT_WORLD.md](VAULT_WORLD.md), [GEMINI_BRIEF.md](GEMINI_BRIEF.md).

## Presentation material
Generated files, rebuilt by the scripts in `tools/`:
- Final deck: `Digital_Asset_Provenance_Final_Deck.pdf` (source `deck/final_deck.html`); short deck `Digital_Asset_Provenance_Short_Deck.pptx`; A3 poster `Digital_Asset_Provenance_A3_Poster.pdf` / `.pptx`.
- Report: `Digital_Asset_Provenance_Final_Report.docx` / `.pdf`. Q&A: [QA_FINAL.md](QA_FINAL.md), `Presentation_QA_Final.docx` / `.pdf`, `Presentation_Prep_QA.pdf`.
- `hackathon/` holds the Trident Round 1 deck (`TridentRound1.pptx`, slide previews).

## Folders
| Folder | Holds |
|---|---|
| `evidence/` | Stored, checksummed run outputs behind every reported number (`SHA256SUMS.txt` per run); `round2/` is the live test run |
| `tools/` | Scripts that build the decks, report, poster and number tables |
| `figures/`, `deck/`, `short_deck/`, `hackathon/` | Images and sources for the presentation material |
