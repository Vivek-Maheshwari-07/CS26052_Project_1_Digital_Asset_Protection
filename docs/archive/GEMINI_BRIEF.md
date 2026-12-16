# Project brief for a UI/UX redesign discussion

Paste this whole file into Gemini. It describes the product, the current frontend, and the constraints a redesign has to respect.

---

## 1. What the product is

**Name:** Provenance (repo: "Digital Asset Provenance"). A university project (PROJECT-I, CSE, CSPIT, CHARUSAT, group CS26052; team Aayush Malhotra, Vivek Maheshwari, Manav Lathiya; mentor Prof. Pinal M. Hansora). It is a working web app, shown at a viva and at a demo booth.

**One-line pitch:** "Prove it's yours. Even after it's edited." A creator registers an original image; later they upload a suspected copy and the app shows evidence a person can inspect, with every limit stated.

**Audience:** independent illustrators and photographers; rights reviewers; researchers; and examiners/visitors at a demo booth.

**Tone the product must keep (important for any redesign):** forensic, sober, honest. It never says "proof of who made it", "100%", "legal evidence" or "unforgeable". A certificate proves *when a file was registered*, not *who created it*. Colour and wording must make a clear difference between three grades:
- **Evidence** (green): after aligning the copy onto the original, the unchanged pixels agree. The only grade called evidence.
- **Lead** (amber): related image, pixels differ (edited, re-rendered, or a second photo of the same scene). Review needed, never proof.
- **No match / similar image** (rose or neutral): similarity score alone is only a "search signal".

## 2. Core features (the user journeys)

1. **Register** – upload an original. It is fingerprinted six ways (file SHA-256, perceptual hash, CLIP embedding, DINOv2 embedding, SIFT features, plus metadata), appended to a SHA-256 hash chain, timestamped in Bitcoin through OpenTimestamps. Output: a 2-page PDF certificate with a QR code. A live "pipeline" view shows job progress while it runs.
2. **Check a copy** – upload a suspected copy. It is compared against **the user's own registered works only** (privacy). Pipeline ("the gate"): normalise, retrieve candidates (CLIP + DINOv2), align (SIFT + MAGSAC), compare pixels, grade, build evidence images. Median 4.2 s on a laptop CPU.
3. **Evidence page** (`/evidence/:checkId/:workId`) – "case file" layout: the answer first (grade, statement, limit, measurements), the two images, then proof (aligned overlay, difference heat-map, changed regions, matched keypoints), capture times, registration record, a collapsible technical-details section, and a printable PDF report.
4. **Public verify page** (`/verify/:workId`) – no login; linked from the certificate QR code. Re-checks the record and offers `record.json` and the `.ots` proof for independent verification.
5. **Dashboard** – "Your dashboard": two action cards (Register your work / Check a suspected copy), stats, tabs (My works, Check history), search, masonry/grid of works.
6. **Mark** – a floating in-app assistant (orb button, bottom-right) that answers from measured results, can navigate the app, optional voice (push-to-talk or "Hey Mark" wake word, off by default), small local LLM via Ollama for open questions.
7. **Landing page** (`/`) – marketing + proof page: hero with animated forensic-scan visual, headline numbers, "Hash vs perceptual" explainer, "Try to fool it" lab, 4-step process, evidence grades, results chart, test data, who it's for, about/team, final CTA, guided Tour (also an auto-advancing presenter mode).
8. **How it works / Tutorial** (`/how-it-works`) – a 90-second cinematic film plus a guided walkthrough of the pipeline, the stack, and "where it stops".
9. **Booth mode** – demo-booth flow: `/booth/screen` is a projector-style screen with a QR code; visitors scan it on their phone and land on `/booth` ("Can you fool us?"), upload an edited copy as a guest, see a live gallery and a score. Guest users can only see `/check` and `/evidence`.
10. **Auth** – login, sign-up with 6-digit email OTP, forgot-password. Split layout: art/showcase panel left, form right.

## 3. Headline numbers shown in the UI (sealed blind test, run once)

- 151 of 160 real Facebook/WhatsApp copies shown as pixel evidence
- 0 of 2,000 unrelated photographs wrongly claimed
- 6 of 160 near-identical same-scene frames wrongly shown as evidence (a stated limit, shown openly)
- original found in 105 of 120 collages
- median check time 4.2 s on a laptop CPU

These come from `src/data/results.json`; the landing page reads them, so a redesign should keep the "numbers with their limits next to them" pattern.

## 4. Tech stack

- **Frontend:** React 19, Vite 8, react-router-dom 7, plain CSS (no Tailwind, no component library, no TypeScript). Lint: oxlint. About 6,300 lines across 50 files. Served by nginx in Docker.
- **Fonts (bundled via Fontsource):** Space Grotesk Variable (display/headings), IBM Plex Sans (body), IBM Plex Mono (labels, eyebrows, hashes), Instrument Serif (accent).
- **Backend:** FastAPI (Python), MongoDB, OpenCLIP, DINOv2, OpenCV, OpenTimestamps. CPU only.
- **API surface the UI talks to** (all under `/api`): `auth/*` (signup/start, signup/verify, otp/resend, login, password/forgot, password/reset, me), `works` (register, list), `works/register/start` and `works/check/start` + `jobs/{id}` (progress polling), `works/check`, `checks`, `checks/{id}`, `public/works/{id}` (+ `record.json`, `proof.ots`), `registry/status`, `discover`, `booth/*`, `mark/chat`.

## 5. Current frontend structure

Routes (`src/App.jsx`):

| Route | Page | Access |
|---|---|---|
| `/` | Landing | public |
| `/how-it-works` | Tutorial (DigitalTwin.jsx) | public |
| `/booth`, `/booth/screen` | Booth (phone), BoothScreen (projector QR) | public |
| `/verify/:workId` | Public registration record | public |
| `/login`, `/signup`, `/forgot-password` | Auth (split layout) | logged-out only |
| `/dashboard` | Dashboard | login |
| `/works/new` | Register | login |
| `/check`, `/check/:checkId` | Check | login or booth guest |
| `/evidence/:checkId/:matchWorkId` | Evidence | login or booth guest |

App shell for logged-in pages: sticky top bar with logo + "Provenance", nav pills (Dashboard, Register, Check a copy, Phone demo; guests only see Gallery + Check), and an avatar menu. Content sits in `.app-container`. Mark orb floats on every member page. A brand **Splash** intro plays once per session (draws the logo, stamps a seal, name rises, scan line, curtain lifts); skipped for reduced-motion, booth and verify pages.

Key component files: `Splash`, `ForensicScan` (hero animation), `Tour` (guided tour + presenter mode), `FoolLab`, `HashVsPerceptual`, `PipelineLive` (job progress), `ScoreRing`, `Seal`, `Stamp`, `Masonry`, `WorkModal`, `Dropzone`, `FormControls`, `Toast`, `AuthLayout`, `DigitalTwin/CinematicFilm`, `Mark/MarkOrb`.

Styling files: `src/index.css` (1,089 lines: tokens, buttons, auth, forms, app shell), `src/features.css` (525 lines: landing, dashboard, live view), plus per-component CSS (`BoothScreen.css`, `Splash.css`, `Tour.css`, `ForensicScan.css`, `FoolLab.css`, `AuthLayout.css`, `Mark/mark.css`, `DigitalTwin/tutorial.css`).

## 6. Current design language: "Cobalt Blueprint" (light theme)

A cool, blueprint-white light theme. Cobalt is the brand; sky blue is the "scanner" signal colour; green = Evidence, amber = Lead, rose = no match. Text contrast meets WCAG AA (ink 16:1, muted 6.4:1).

Design tokens (CSS custom properties in `:root`):

- Surfaces: `--bg #f5f8fc`, `--surface #fff`, `--surface-2 #eaf0f8`, lines `#dde6f2` / `#c3d0e3`, control edge `#7d8ca6`
- Text: `--ink #0b1b33`, `--ink-2 #22344f`, `--muted #4a5b75`, `--faint #56677f`
- Brand: `--brand #1d4ed8`, `--brand-2 #2563eb`, `--brand-ink #1e40af`, `--brand-soft #eaf1fe`; gradient `135deg #2563eb → #1d4ed8 → #1e40af`
- Signal (scanner light, never body text): `#38bdf8`; as text `#0369a1`; seal/stamp colour `#0369a1`
- Dark inspection surface (only dark area): `--viewer #0b1b33`
- Status: ok `#047857` on `#e3f8ef`; warn `#b45309` on `#fff4e0`; bad `#e11d48` (ink `#9f1239`) on `#ffe8ee`
- Radii: 10 / 14 / 20 px; soft navy-tinted shadows; focus ring `0 0 0 4px rgb(37 99 235 / .28)`
- Type: headings Space Grotesk 600, tight tracking (-0.025em); body IBM Plex Sans; mono eyebrows like "01 · The process" in IBM Plex Mono, uppercase, letter-spaced, in seal blue

Visual motifs already in use: faint 32 px blueprint grid behind the hero, a forensic scan line/beam, a "seal"/"stamp" for registration, hash-chain-style linked step cards, case-file header on the Evidence page, pointer-parallax tilt on the hero visual, count-up numbers, scroll reveal, section "eyebrows" with numbers.

Landing section rhythm: sticky blurred nav → hero (copy left, animated scan card + floating chips right) → 4-number strip → Hash vs Perceptual → Fool Lab → 01 process → 02 grades (tinted band) → 03 results (bar chart) → 04 test data (band) → 05 who it's for → 06 about (band) → final CTA → footer.

## 7. Design history (so Gemini does not re-propose what was already tried)

The palette has been redone several times: violet/dark landing → "Ledger & Seal" → "Indigo Mist" → **Cobalt Blueprint** (current). An earlier frontend audit (`docs/archive/FRONTEND_AUDIT.md`) already removed: gradients on buttons in the audit's plan (the code still has one on primary buttons), the Discover/sample tab, repeated 3D-simulator mentions, a fake "Match detected 94.2%" card, similarity-score verdict banners, and the always-listening microphone. The 3D "digital twin" was renamed **Tutorial / How it works**.

## 8. Known UX issues and open questions

- Landing page is long and dense (about 12 sections); possible to tighten.
- Dashboard still has several stacked blocks above the content (action cards, stats, tabs).
- Mark orb sits on every page; it docks beside the page on wide screens but can still compete with content on phones.
- Many one-off CSS files and some hard-coded colours (Mark, Tutorial/film, auth art) sit outside the token system, so a theme change must touch them separately.
- Phone layouts exist (nav collapses to icons + current page label) but the booth flow is the only truly phone-first part.
- The Evidence page carries the most content (verdict, images, overlay, heat-map, regions, keypoints, capture times, registration record, technical details) and is the hardest to make scannable.

## 9. Hard constraints for any redesign

1. **Keep the honesty rules:** no "proof of authorship", no percentage headline for similarity-only results, Evidence/Lead/No-match must stay visually distinct and not rely on colour alone (colour-blind safe: also icon + word).
2. **Accessibility:** WCAG AA text contrast, visible focus rings, 3:1 edges for inputs and controls, respect `prefers-reduced-motion` (the Splash and hero motion already do).
3. **Responsive:** must work from phone width to wide desktop; the booth pages are used on phones.
4. **No new heavy dependencies:** currently no UI library; prefer staying with React + CSS custom properties. Fonts must be bundled (no external requests at the booth).
5. **Don't break behaviour:** routes, auth flow, job-progress polling, guest booth restrictions, and the printable evidence report.
6. **Don't invent numbers or claims**; results come from `src/data/results.json`.

## 10. Questions worth asking Gemini

- Should the theme stay light, or add a proper dark mode driven by the same tokens?
- A tighter landing page order and a shorter hero for a first-time creator audience.
- A cleaner Evidence page hierarchy (verdict, then proof, then detail).
- A calmer dashboard, and a better empty state for new users.
- A more distinct grade system (Evidence / Lead / No match) that works without colour.
- A restrained motion plan (what animates, what must not).
- A consolidated token set so Mark, Tutorial and auth art can follow the theme.
