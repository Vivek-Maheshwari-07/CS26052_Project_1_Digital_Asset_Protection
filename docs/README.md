# Documentation

This is the map of the project's documentation. The top-level [README](../README.md) has the overview, setup and screenshots.

## Report
| Read | For |
|---|---|
| [report/FINAL_REPORT.md](report/FINAL_REPORT.md) | The project report (also `.docx` and `.pdf` in the same folder) |
| [report/PROJECT_RECORD.md](report/PROJECT_RECORD.md) | Consolidated record of what was built and decided |
| [report/AI_USE_DISCLOSURE.md](report/AI_USE_DISCLOSURE.md) | AI tools used during the project |

## Technical
| Read | For |
|---|---|
| [technical/ARCHITECTURE.md](technical/ARCHITECTURE.md) | System architecture: components, flows, data, security, deployment |
| [technical/GATE_PIPELINE.md](technical/GATE_PIPELINE.md) | How the verification gate works, step by step |
| [technical/MODEL_CARD.md](technical/MODEL_CARD.md) | Model card: intended use, metrics, limits |
| [technical/DATA_CARD.md](technical/DATA_CARD.md) | Data card: sources, licences, splits |
| [technical/DATASET_SPEC.md](technical/DATASET_SPEC.md) | Dataset folder layout used by the evaluation scripts |

## Evaluation
| Read | For |
|---|---|
| [evaluation/TESTING_AND_BENCHMARKS.md](evaluation/TESTING_AND_BENCHMARKS.md) | All test and benchmark evidence in one place (Round 2) |
| [evaluation/BLIND_PROTOCOL.md](evaluation/BLIND_PROTOCOL.md), [evaluation/BLIND_RESULTS.md](evaluation/BLIND_RESULTS.md) | Sealed blind test: the protocol was written first, then the results |
| [evaluation/STRESS_TEST_R3.md](evaluation/STRESS_TEST_R3.md) | Round 3 stress test: 48 unseen Commons photos, 24 new edit types, plus a live rehearsal through the running app |
| [evaluation/BASELINES.md](evaluation/BASELINES.md) | pHash, PDQ, CLIP, DINOv2 and SSCD compared with the gate |
| [evaluation/EXTERNAL_DATA_RESULTS.md](evaluation/EXTERNAL_DATA_RESULTS.md) | Real platform copies, print-and-scan, AI edits |
| [evaluation/GATE_AUDIT.md](evaluation/GATE_AUDIT.md), [evaluation/AI_EDIT_GRADE.md](evaluation/AI_EDIT_GRADE.md) | Gate v2.1: AI-image audit and the "likely edited copy" grade |
| [evaluation/FLAW_CATALOGUE.md](evaluation/FLAW_CATALOGUE.md), [evaluation/CLAIMS_AUDIT.md](evaluation/CLAIMS_AUDIT.md) | Known flaws, and an audit of every claim made in the app |
| [evaluation/TESTING_AND_BENCHMARKS.md](evaluation/TESTING_AND_BENCHMARKS.md) | Testing and benchmark evidence (Round 2) |
| [evaluation/TEST_PLAN.md](evaluation/TEST_PLAN.md) | Live end-to-end test plan (results in `evidence/round2/`) |
| [evaluation/THIRD_PARTY_DOWNLOADS.md](evaluation/THIRD_PARTY_DOWNLOADS.md) | Downloaded datasets and models, and how each was verified |

## Deployment
| Read | For |
|---|---|
| [deployment/DEPLOYMENT.md](deployment/DEPLOYMENT.md) | Local `docker compose up`, host requirements, secrets |
| [deployment/DEPLOY_HF.md](deployment/DEPLOY_HF.md) | Vercel (frontend) + hosted backend + MongoDB Atlas |
| [deployment/DEPLOY_ORACLE.md](deployment/DEPLOY_ORACLE.md) | The whole app on one Oracle Cloud Always Free server with HTTPS |
| [deployment/DEPLOY_TUNNEL.md](deployment/DEPLOY_TUNNEL.md) | Run on your computer and share a public HTTPS link (Cloudflare quick tunnel) |

## Presentation
[presentation/DEMO_SCRIPT.md](presentation/DEMO_SCRIPT.md) is the live demo script, [presentation/VIDEO_SCRIPT.md](presentation/VIDEO_SCRIPT.md) the Round 2 video script, and [presentation/QA_FINAL.md](presentation/QA_FINAL.md) holds the prepared questions and answers.
The final deck, short deck, A3 poster, Q&A sheets and hackathon decks are in `presentation/`. The scripts in `tools/` rebuild them, and the deck source is `presentation/deck/final_deck.html`.

## Folders
| Folder | Holds |
|---|---|
| `screenshots/` | Current screenshots of the app (used in the README) |
| `figures/` | Figures for the report and decks |
| `evidence/` | Stored run outputs behind every reported number, with a `SHA256SUMS.txt` per run. These files are kept exactly as recorded: their checksums still use the paths from before `docs/` was split into subfolders |
| `tools/` | Scripts that build the report, decks, poster and number tables |
| `archive/` | Planning history and working notes ([PLAN_LOG.md](archive/PLAN_LOG.md) has one entry per working day). Kept as a record, not as instructions |
