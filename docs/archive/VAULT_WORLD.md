# World plan: The Archive Vault (Provenance)

Made with the `worldsite world` command. Status: **proposal, nothing built yet.** Needs two decisions (section 8).

## 1. The metaphor
Provenance is a quiet evidence vault. Your original is filed and sealed; a suspected copy is carried in, laid over the original under a lab lamp, and graded. You walk the vault by scrolling.

## 2. The stops (7)
Each stop is a real section of the product and a physical place in the scene.

| # | Stop | Place in the scene | Real content | Links to |
|---|---|---|---|---|
| 1 | Entrance | Vault door opening onto a corridor, one desk lamp | Hero: "Prove it's yours. Even after it's edited." | Get started |
| 2 | Registering | A work is placed in a drawer; a seal is stamped | Six fingerprints, timestamp (Bitcoin via OpenTimestamps), certificate | `/works/new` |
| 3 | The chain | Drawers linked along a long corridor, each hashed to the next | Hash-chained registry, public verify page | `/verify/:id` |
| 4 | The lab | A copy slides over the original on a light table; keypoints, overlay, heat-map | Align, compare pixels, changed regions | `/check` |
| 5 | The grades | Three glass cases: Evidence, Lead, No match | The three grades, each with an icon and a word, not colour alone | Landing grades section |
| 6 | The limits | A locked case labelled "Where it stops" | Same-scene frames (6 of 160), collages, blur, light AI edits | Results section |
| 7 | The window | A window with a QR tag | Public verification, certificate, booth demo | `/verify`, `/booth/screen` |

Ending (CTA lives at stop 7): **Register your first work.**

## 3. Voice
Dry, precise, official in headings and labels: "Filed", "Sealed", "Examined", "Next: The lab". Plain language for anything a visitor must act on. The headline numbers keep their limits beside them, read from `src/data/results.json` as the landing page does today.

## 4. Honesty rules that the story must not break
- Only a gate Evidence claim is called evidence; Lead is "review needed"; a similarity score alone is "a search signal".
- No "proof of authorship", "100%", "legal evidence", "unforgeable".
- The certificate proves *when* a file was registered, not *who* created it.
- The grade cases are separated by icon + word + shape, not colour alone.

## 5. Look (reuses the existing tokens)
- Colours from `src/index.css`: ink navy `#0b1b33` ground, cobalt `#1d4ed8` brand, scanner sky `#38bdf8` for the lamp and scan lines, status green / amber / rose only on the three grade cases.
- Fonts already bundled: Space Grotesk (display), IBM Plex Sans (body), IBM Plex Mono (labels, stop counter), Instrument Serif (accent).
- Hero light: one lamp at stop 1 and the lab lamp at stop 4; fog in the navy background colour.
- Credits: none needed while the set is built from code (boxes, planes, shader glow). Any model added gets a line in `CREDITS.md`.

## 6. Build approach
- Set built **from code**, no model files. Plain three.js or React Three Fiber, canvas fixed behind real HTML text.
- Camera rides a curve through 7 stops with damped scroll (`worldsite path`), Lenis for smooth scroll.
- HUD: "Stop 3 of 7", "Next: The lab ↓", a menu, an always-visible Get started button, an "In a hurry?" link to the current landing page.
- Mobile and reduced motion: still posters per stop, normal scroll, identical copy (`worldsite mobile`).
- Fonts bundled, no external requests (the booth has poor Wi-Fi).

## 7. Constraints from this repo
- The frontend has **no 3D or animation library today** (plain React + CSS). A world site needs `three` (and, for React Three Fiber, `@react-three/fiber` and `@react-three/drei`) plus `lenis`.
- To keep the main bundle light, the world lives on its **own route, lazy-loaded**, so the app, dashboard and booth pages never download three.js.
- The existing landing hero (`ForensicScan.jsx`) already shows the real pipeline on real output images in the DOM. Keep it as the fast, accessible fallback and as the "In a hurry?" target.
- Dev laptop is CPU-only with limited free memory; the scene must hold a steady frame rate on integrated graphics (`worldsite three` performance rules).
- Do not break: routes, auth, job polling, booth guest limits, the printable report.

## 8. Decisions needed
1. **Dependencies:** approve adding `three`, `@react-three/fiber`, `@react-three/drei`, `lenis` to `frontend/package.json` (plain three.js without R3F is an option: fewer packages, more imperative code).
2. **Placement:** (a) a new lazy route `/vault`, linked from the landing hero and nav, landing page unchanged (recommended: low risk before the viva); (b) replace the landing page; (c) only the hero becomes 3D.

## 9. Phases once approved
1. Scaffold the route, loader, HUD and an empty scene with the camera path and stop counter.
2. Build stops 1 to 3 (door, drawers, chain corridor).
3. Build stops 4 to 7 (lab with the real overlay and heat-map images as textures, grade cases, limits case, window).
4. Mobile and reduced-motion versions, accessibility pass, `worldsite audit`.
5. Optional: launch film with `worldsite video`.
