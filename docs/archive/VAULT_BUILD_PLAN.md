# Build plan: the Living Provenance Board (3D landing experience)

Written 13 Dec 2026 for building in Antigravity (or any coding agent). It is self-contained: you do not need the `worldsite` skill to follow it, but the skill's notes help (section 14). Supersedes the Archive Vault sketch in `docs/archive/VAULT_WORLD.md`.

**Decision (13 Dec 2026): concept #5, the Living Provenance Board, is final.** The glass-plate Monolith (#1) is not part of the build; revisit only if everything in section 12 is green early. Implementation starts 14 Dec. Day 1 in section 13 moves to 14 Dec, so: 14 Dec = day 1 and day 2 work, 15 Dec = day 3 work, 16 Dec = fixes only.

**Round 2 closes 17 Dec 2026, 05:29 IST.** Target: working on a phone and laptop by **15 Dec**, leaving 16 Dec for fixes and the deploy check. The core app must not break at any point.

---

## 1. What we are building

A new public page at **`/board`** (lazy-loaded, separate from the app) where a visitor scrolls through five scenes and sees one registered original, several copies of it, and how the system grades each one. It is an interactive accuracy demo: Evidence, Lead and "Nothing found" are shown side by side, including the case where the system declines to claim.

It does **not** replace the landing page. The landing page stays as it is and is the "Skip to the page" fallback.

Non-goals: no change to the backend, the gate, auth, the dashboard, the booth, or any existing route behaviour. No new claims. No live upload on this page (the live check stays in `/check`).

## 2. Hard rules (do not break; check at the end)

1. **Honesty.** Only a gate Evidence grade is called evidence. A Lead says "review needed". Nothing found says "Nothing found". No "proof of authorship", "100%", "legal evidence", "unforgeable". No similarity percentage as a headline. The certificate proves *when* a file was registered, not *who* made it.
2. **Real data only.** Every card uses a real image and the real grade and measurements stored in `dataset/evidence-edits/report.json` (section 4). Do not invent results. Any case without a stored result must be verified by running a real check first (section 4.3).
3. **Not colour alone.** Each grade has its own thread shape, icon and word (section 6.4).
4. **Accessibility.** WCAG AA text contrast, visible focus rings, full keyboard use, `prefers-reduced-motion` respected, all text is real HTML, content works without WebGL.
5. **Light theme.** Reuse the tokens in `frontend/src/index.css` (`--bg`, `--surface`, `--ink`, `--brand`, `--signal`, `--ok`, `--warn`, `--seal`, fonts). No dark-neon look.
6. **No new network dependencies at runtime.** Fonts are already bundled; do not load fonts, textures or models from a CDN (the booth has poor Wi-Fi).
7. **Bundle isolation.** three.js loads only on `/board`. Verify the main bundle does not grow (section 12).

## 3. The five scenes

One sticky full-viewport canvas behind HTML text. Scroll progress `0..1` is split into five scenes. The camera rides a path; text for each scene fades in after the camera settles.

| Scene | Progress | What happens | Heading (HTML) | Body (HTML) |
|---|---|---|---|---|
| 1 Hook | 0.00 to 0.15 | One original photo card floats alone on a linen-coloured field, with a small "Registered" seal and the first 10 characters of its SHA-256 on a tag. Cursor tilts it slightly. | "One original. Everything that came after." | "Register it once. Then see what happens to copies." |
| 2 The spread | 0.15 to 0.40 | Six copies fly out and pin themselves at staggered depths around the original. | "Six copies arrive." | "Cropped, mirrored, recompressed, screenshotted, sharpened, and one photo that has nothing to do with it." |
| 3 The threads | 0.40 to 0.70 | Threads run from the original to each card, drawn one by one: solid for Evidence, dashed for Lead, none for Nothing found (a short snapped stub that falls away). Each card gets its grade label. | "Evidence only when the pixels agree." | "After alignment the unchanged regions must match. Otherwise it is a lead for a person, or nothing." |
| 4 Deep zoom | 0.70 to 0.88 | Camera flies to one pair (default: the sharpened copy, because it shows a Lead). A detail panel shows the measurements. Visitor can click any other card to fly there. The loupe (section 7) works here. | "Look closer." | Per-case statement and measurements (section 4.2). |
| 5 Where it stops | 0.88 to 1.00 | Board pulls back. One card is added: a locked "Same-scene frames" tag. CTA appears. | "Where it stops." | "Near-identical frames taken seconds apart can pass pixel checks: 6 of 160 in the sealed test. The evidence page shows capture times and says so." |

Primary CTA in scene 5: **Register your first work** (`/signup`, or `/works/new` if signed in, same as landing's `cta`). Secondary: **Open the landing page** (`/`).

HUD (always visible): scene counter "Scene 2 of 5", a "Next: The threads ↓" button, a **Skip to the page →** link (to `/`), and the existing Provenance brand link. Keep it small.

Numbers in copy come from `frontend/src/data/results.json` (as `Landing.jsx` does). Do not hard-code them.

## 4. Data: the cases

### 4.1 Source images (already in the repo, but the folder is gitignored)
`dataset/evidence-edits/photo1_bridge/` has `ORIGINAL.jpg` and edits with real grades in `dataset/evidence-edits/report.json` (`photo1_bridge → <edit name> → grade, inliers, residual_median, changed_frac, flow_px, hp_ncc`).

Use photo 1 (bridge). The "nothing found" card is the original of a *different* photo (`photo4_lake/ORIGINAL.jpg`).

### 4.2 The six cards

| # | Card label | File | Stored grade | UI grade | Measurements shown |
|---|---|---|---|---|---|
| 1 | Cropped to 80% | `photo1_bridge/evidence/01_crop_center_80.jpg` | TIER1 | Evidence | 979 matched points, residual 2.0 px, changed 0.0 |
| 2 | Mirrored | `.../08_mirror.jpg` | TIER1 | Evidence | 2146 matched points, residual 1.0 px |
| 3 | JPEG quality 10 | `.../12_jpeg_q10.jpg` | TIER1 | Evidence | 978 matched points, residual 4.0 px |
| 4 | Screenshot | `.../25_screenshot.jpg` | TIER1 | Evidence | 975 matched points, residual 2.0 px |
| 5 | Sharpened | `photo1_bridge/not_evidence/23_sharpen.jpg` | RELATED_DIFFERENT_CAPTURE | **Lead, review needed** | 679 matched points, residual 5.0 px |
| 6 | A different photo | `photo4_lake/ORIGINAL.jpg` | (verify, 4.3) | Nothing found | none |

Grade wording comes from `frontend/src/lib/format.js` (`GATE_CLAIMS`): TIER1 → "Pixel evidence of copying"; RELATED_DIFFERENT_CAPTURE → "Related image, review needed". Nothing found → "Nothing found". Reuse `gateMeta` instead of retyping.

Do not show `inliers` as a "confidence". Label it "matched points". Do not show any percentage headline.

### 4.3 Verify card 6 (and card 5) with a real check
Before shipping, run the real app: register `photo1_bridge/ORIGINAL.jpg`, then check card 6's file and card 5's file, and screenshot each result. If card 6 returns anything other than "Nothing found", replace it with another unrelated image that does. Save the screenshots in `docs/evidence/round2/board_verification/`. If card 5 does not come back as a Lead on the deployed config, update its row to the real result.

### 4.4 Asset script (run once; commit only the outputs)
Create `scripts/make_board_assets.py` that reads the six source files, resizes the long side to 1024 px, saves JPEG quality 78 to `frontend/src/assets/board/` as `original.jpg`, `c1-crop.jpg`, `c2-mirror.jpg`, `c3-jpeg.jpg`, `c4-screenshot.jpg`, `c5-sharpen.jpg`, `c6-other.jpg`. Target under 120 KB each and under 800 KB in total. Use Pillow (already in the backend venv).

### 4.5 Data file
`frontend/src/data/boardCases.js` exports one array of cases: `{ id, label, image, classification, measurements: { matched, residualPx, changedFrac }, note }` plus the original's `{ title, shaShort, registeredLabel }`. Take `shaShort` from the real SHA-256 of `ORIGINAL.jpg` (compute it in the asset script and write it into the file). `registeredLabel` is the text "Registered, example", since this is a demonstration, not a live record.

## 5. Tech

**Installed 13 Dec 2026 (approved), pinned exactly:** `three` 0.187.0, `@react-three/fiber` 9.8.2 (React `>=19 <19.4`), `@react-three/drei` 10.7.9, `lenis` 1.3.30. Do not add others. Baseline before any board code: `npm run build` main chunk `index-*.js` 483.71 kB (152.00 kB gzip); `/board` must not raise it.

Originally planned as: `three`, `@react-three/fiber`, `@react-three/drei`, `lenis`. The frontend is React 19, so use versions that support React 19 (React Three Fiber 9 and drei 10 at the time of writing; confirm with `npm view @react-three/fiber peerDependencies`). Pin exact versions. Do not add postprocessing, GSAP or any other package.

Keep using plain CSS and the existing tokens. No Tailwind.

## 6. Scene design

### 6.1 Look
- Background: the page token `--bg` (`#f5f8fc`) with a very soft linen noise (a tiny tiling canvas texture, 2 to 4% contrast) on a big back plane. Fog in the same colour so far cards fade softly.
- Light: one warm-neutral key light from the upper left, a soft hemisphere fill, no shadows maps (fake a soft contact shadow with a blurred plane under each card).
- Cards: a thin white frame (`BoxGeometry` ~0.02 deep) with the photo texture on the front. Gentle idle sway (±1.5° rotation, ±0.03 position) from a seeded sine, each card with its own phase.
- Seal: a small cobalt circle on the original with a white check glyph, drawn on a canvas texture.

### 6.2 Layout
Original at the origin facing +Z. Six cards on a loose ring at radius 3.2 to 4.2, z between -2.5 and +1.0, each rotated slightly toward the centre. Order around the ring (clockwise from top-left): c1, c2, c3, c4, c5, c6. Put c5 (the Lead) and c6 (Nothing found) where the deep-zoom flights are shortest.

### 6.3 Camera path (scroll → camera)
Five keyframes `{ pos, look }`, one per scene, plus a free "focus" mode that flies to a clicked card. Use a damped progress value (`THREE.MathUtils.damp(current, target, 4, dt)`) and `CatmullRomCurve3` for position and look-at. Add a very small handheld drift. Scroll comes from one Lenis instance, created once and destroyed on unmount. Progress is stored in a ref; scrolling must not re-render React.

### 6.4 Threads and grade language (not colour alone)

| Grade | Thread | Icon | Label (HTML pinned to the card) | Colour accent |
|---|---|---|---|---|
| Evidence | Solid, 2.4 px equivalent, slightly taut | Seal (the existing `Seal` component glyph) | "Evidence" | `--ok` / ink |
| Lead | Dashed (short segments with gaps), gently swaying | Alert triangle (`IconAlert`) | "Lead, review needed" | `--warn` |
| Nothing found | A 20% stub that detaches and falls away; card gets no thread | Circle with dash | "Nothing found" | neutral `--edge` |

Threads are `TubeGeometry` along a `CatmullRomCurve3` from the original's edge to the card's edge, drawn in with an animated `drawRange`/dash offset over scene 3. Dashes for Lead: build as several short tube segments, not a shader, to keep it simple.

Labels are HTML elements projected from 3D positions (`Vector3.project`) and positioned with `transform`, so text is real, selectable and screen-reader friendly.

## 7. Interaction

1. **Click or press Enter on a card**: the camera flies to it (focus mode, 900 ms), the detail panel opens (HTML, right side on desktop, bottom sheet on phone) with: label, grade chip (icon + word), the statement from `gateMeta`, the three measurements, and a one-line plain-English explanation. `Esc` closes and returns the camera to the scroll path.
2. **Loupe (scene 4 and in focus mode)**: a circular lens follows the pointer over the focused card (on touch: a draggable lens). Inside it shows the same photo at 3x. Implementation: a second quad with a circular alpha mask using the same texture with scaled UVs (a tiny fragment shader or a `CanvasTexture` of the cropped region); keep it simple. No keypoint overlays unless a real stored image exists. If time is short, ship without the loupe.
3. **Keyboard**: `Tab` reaches every card (cards are `<button>`s overlaid on the canvas with the same positions, or a visually hidden list); arrow keys move to the next or previous card in focus mode; `Esc` closes; the HUD buttons are normal buttons.
4. **Hover**: card lifts 0.15 toward the camera and its label gets a stronger outline.

## 8. Components and files

```
frontend/src/
  pages/Board.jsx                  lazy route; wraps everything, owns Lenis + progress ref + focus state
  pages/Board.css                  all styles for the page (tokens only; no hex literals except texture colours)
  components/board/
    BoardScene.jsx                 <Canvas> setup: dpr, lights, fog, frameloop handling
    Rig.jsx                        camera rig (damped progress + keyframes + focus fly-to)
    Card.jsx                       one photo card (mesh, frame, sway, hover)
    Original.jsx                   the registered original with seal and SHA tag
    Threads.jsx                    the three thread styles, draw-in by progress
    Loupe.jsx                      optional lens
    BoardHud.jsx                   counter, next button, skip link, brand
    SceneText.jsx                  per-scene HTML copy (headings and bodies from section 3)
    CasePanel.jsx                  detail panel for a focused card
    Fallback.jsx                   static version (reduced motion, no WebGL, small phones)
    useLenisProgress.js            Lenis lifecycle + progress ref
    useWebGLSupport.js             feature detection
  data/boardCases.js               the cases (section 4.5)
  assets/board/*.jpg               the seven images (section 4.4)
scripts/make_board_assets.py
```

Edits to existing files (keep them minimal):
- `frontend/src/App.jsx`: add `const Board = lazy(() => import('./pages/Board'))`, a `<Route path="/board" element={<Suspense fallback={<FullPageLoader />}><Board /></Suspense>} />` next to `/how-it-works`, and add `/board` to the Mark exclusion check only if the orb overlaps the HUD (otherwise leave Mark alone).
- `frontend/src/components/Splash.jsx`: add `board` to the `SKIP` regex so the intro does not play over the board loader.
- `frontend/src/pages/Landing.jsx`: one new link in the hero actions and the nav: "See the board". Do not move or restyle anything else.
- `frontend/package.json` and lock file: the four packages.

## 9. Loader, HUD, mobile, reduced motion

- **Loader**: a short themed loader ("Pinning the copies · 40%") driven by the real texture load (`useProgress` from drei, or a manual counter over the seven images). Fade out after the first frame renders. 4 second timeout: show the page with the fallback if textures are slow.
- **Phones** (`(pointer: coarse)` or width under 768 px): `dpr` 1 to 1.25, no loupe, ring radius reduced, labels bigger, detail panel as a bottom sheet, scene text sits below the canvas area, never over the card being discussed.
- **Reduced motion** (`prefers-reduced-motion: reduce`), **no WebGL**, **very small or low-power devices**: render `Fallback.jsx`: a normal scrolling page with the original at the top, the six cards in a grid with grade chips and measurements, the same copy, and the same CTAs. No Lenis, no canvas.
- Always provide the "Skip to the page" link in the first tab stop.

## 10. Performance budget

- One canvas, one draw per card (plus thread tubes). No postprocessing, no shadow maps.
- Textures at most 1024 px on the long side, `anisotropy` 4, `colorSpace = SRGBColorSpace`, mipmaps on.
- `dpr={[1, 1.5]}`; render continuously only while the camera is moving, the pointer moves, or a transition runs; otherwise `frameloop="demand"` with manual `invalidate()`.
- Pause when the tab is hidden or the canvas is off-screen.
- Dispose geometries, materials and textures on unmount; destroy Lenis on unmount.
- Target: first meaningful render under 3 s on a mid laptop on a throttled connection; 50+ fps on an integrated GPU; page chunk (excluding three) under 120 KB gzip; three + R3F chunk loads only on `/board`.

## 11. Accessibility details

- Canvas has `aria-hidden="true"`. The real content is the HTML: headings in order (`h1` once), the case list as a real `<ul>` of buttons, the detail panel as `role="dialog"` with focus moved into it and returned on close.
- Grade chips use text plus icon plus shape; contrast AA against the card label background.
- Focus ring: reuse `--ring`.
- Announce focus changes with an `aria-live="polite"` region: "Sharpened copy: Lead, review needed".
- Respect `prefers-reduced-motion` and `prefers-reduced-data` (if set, use the fallback).

## 12. Acceptance checks (run before calling it done)

Commands (from `frontend/`):
- `npm run lint` passes (no blanket rule disables; if `react-hooks/immutability` complains in R3F `useFrame`, add a single scoped `eslint-disable-next-line` with a reason in the files that mutate three.js objects, not a file-wide disable).
- `npm run build` passes. Compare the main chunk size before and after: it must not grow by more than the Landing link edits (a few hundred bytes). `/board` must be its own chunk.

Manual:
- [ ] `/board` loads on desktop Chrome and on a phone-width viewport; the loader finishes.
- [ ] Scrolling moves through all five scenes in order; the counter and headings match.
- [ ] Every card shows the right grade; Evidence, Lead and Nothing found are distinguishable in greyscale (screenshot in greyscale to check).
- [ ] Clicking each card flies to it and opens the panel; `Esc` closes; keyboard-only run works end to end.
- [ ] No percentage headline anywhere; no "proof of authorship" wording; the limits scene says 6 of 160 (read from `results.json`).
- [ ] Reduced motion on, and WebGL disabled (Chrome flag or devtools): the fallback shows the full content.
- [ ] Navigating away and back ten times does not grow memory (renderer disposed) and leaves no extra scroll listeners.
- [ ] `/`, `/dashboard`, `/check`, `/booth` behave as before (open each once).
- [ ] The "Skip to the page" link and both CTAs go to the right routes.

## 13. Order of work (for 13 to 15 Dec)

1. **Day 1 (13 Dec evening)**: install packages; asset script and `boardCases.js`; verify card 5 and 6 with a real check (4.3); scaffold the route, loader, HUD and an empty scene with the camera path and counter. Check: scrolling moves the camera between five empty keyframes; the main bundle is unchanged.
2. **Day 2 (14 Dec)**: original, cards, sway, seal; threads and labels; scene copy; detail panel and click-to-focus; keyboard. Check: sections 3 and 7 behave.
3. **Day 3 (15 Dec)**: fallback, phone layout, reduced motion, performance pass, optional loupe, Landing link, `Splash` skip; run all of section 12; fix. Leave the loupe out if anything above is not green.
4. **16 Dec**: only fixes, the deploy check, and a screen recording for the submission if wanted.

If time runs out, cut in this order: loupe, idle sway, thread draw-in animation (show threads fully drawn), scene 5's locked card. Never cut the fallback or the honesty rules.

## 14. Using the `worldsite` skill and prompts for Antigravity

The skill lives in `.claude/skills/worldsite/` (Claude Code) and, if you copy it, `.agent/skills/worldsite/` (Antigravity reads workspace skills from `.agent/skills/`; if it does not pick it up, check Antigravity's skills documentation for the current folder, or just point the agent at the folder). Useful commands for this build: `worldsite path` (camera rig), `worldsite three` (scene craft and performance), `worldsite mobile`, `worldsite audit`. Heavier notes are in `references/modules/three.md`.

Paste these into Antigravity, one at a time, and review the diff after each.

**Prompt 1: scaffold**
> Read `docs/archive/VAULT_BUILD_PLAN.md` fully, plus `frontend/src/App.jsx`, `frontend/src/index.css` (tokens only), `frontend/src/lib/format.js` and `frontend/src/lib/motion.jsx`. Do section 4 (assets, data file) and section 13 day 1: add the four packages to `frontend/package.json` with pinned versions, create `scripts/make_board_assets.py` and run it, create `frontend/src/data/boardCases.js`, and scaffold the lazy `/board` route with the loader, HUD, scene counter and an empty R3F scene whose camera moves along five keyframes as the page scrolls (Lenis, damped, progress in a ref). Do not touch any other behaviour. Then run `npm run lint` and `npm run build`, and report the main chunk size before and after.

**Prompt 2: the scene**
> Continue from the plan, section 13 day 2. Build `Original`, `Card`, `Threads`, the HTML labels projected from 3D, `SceneText`, `CasePanel`, click-to-focus with the camera fly-to, and keyboard access (section 7). Follow the grade language table in section 6.4 exactly: Evidence solid, Lead dashed, Nothing found a snapped stub, each with its icon and word, not colour alone. Use `gateMeta` from `format.js` for wording. No percentages. Real data only from `boardCases.js`. Keep one canvas, no postprocessing, dispose everything on unmount.

**Prompt 3: finish and audit**
> Continue from the plan, section 13 day 3. Build `Fallback.jsx` (reduced motion, no WebGL, `prefers-reduced-data`), the phone layout, and the performance rules in section 10. Add the "See the board" link on `Landing.jsx` and `board` to the `Splash` skip list. Then run every check in section 12, fix what fails, and give me a table of each check with pass or fail and evidence (screenshots or numbers). Also run the checklist in `.agent/skills/worldsite/SKILL.md` section 9 (audit) and report failures.

## 15. Risks and what to do

| Risk | What to do |
|---|---|
| Dataset folder is gitignored, so images are not in git | The asset script writes the 7 small JPEGs into `frontend/src/assets/board/`; commit those, not the dataset. |
| Card 5 or 6 does not give the expected result on the deployed config | Verify in 4.3 and change the card; never ship an unverified grade. |
| Antigravity adds packages or restyles the app | Review `package.json` and `git diff --stat` after each prompt; revert anything outside section 8's file list. |
| Low-power judge laptop or phone | The fallback and `dpr` cap; test with the browser's CPU throttle (4x slowdown). |
| Time | Cut list in section 13. The fallback page alone is already a useful, honest page. |
