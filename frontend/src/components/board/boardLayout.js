import { gateMeta } from '../../lib/format';

// Pure layout & keyframe coordinates (no three.js import so HTML-only modules can share it).

export const MOBILE_LAYOUT_MQ = '(max-width: 767px)';

export const ORIGINAL_POS = [0, 0, 0];
export const ORIGINAL_SIZE = { width: 1.52, height: 1.98, depth: 0.024 };
export const CARD_SIZE = { width: 1.22, height: 1.6, depth: 0.022 };

// Clockwise from top-left around the original (radius ~3.2..3.6, z in [-2.1, +0.8]).
// c5 (Sharpened, Lead) and c6 (Nothing found) sit at the bottom nearest the deep-zoom keyframe.
export const CARD_LAYOUT = {
  c1: { pos: [-2.9, 1.45, -1.15], rot: [-0.06, 0.24, 0.03], phase: 0.0 },
  c2: { pos: [-0.75, 2.95, -2.05], rot: [-0.12, 0.06, -0.02], phase: 1.1 },
  c3: { pos: [2.35, 2.35, -1.45], rot: [-0.09, -0.22, -0.03], phase: 2.3 },
  c4: { pos: [3.35, -0.35, -0.2], rot: [0.02, -0.28, 0.02], phase: 3.4 },
  c5: { pos: [1.55, -2.55, 0.75], rot: [0.08, -0.14, -0.02], phase: 4.5 },
  c6: { pos: [-2.05, -2.25, 0.25], rot: [0.08, 0.18, 0.03], phase: 5.6 },
};

// On portrait phones (aspect < 1), lay the ring out as a taller ellipse:
// tighten x spread so labels stay >= 8px from edges and stretch y to use vertical space.
export function getCardPos(id, isPortrait) {
  const base = CARD_LAYOUT[id].pos;
  if (!isPortrait) return base;
  return [base[0] * 0.66, base[1] * 1.16, base[2]];
}

export const CAMERA_KEYFRAMES = [
  { name: 'Hook', pos: [0, 0.05, 4.0], look: [0, 0, 0] },
  { name: 'The spread', pos: [0.1, 0.2, 11.8], look: [0.1, 0.15, -0.5] },
  { name: 'The threads', pos: [-1.05, 0.05, 12.2], look: [-1.05, -0.05, -0.5] },
  { name: 'Deep zoom', pos: [-1.05, -0.05, 11.1], look: [-1.05, -0.10, 0.0] },
  { name: 'Where it stops', pos: [-0.95, -0.45, 12.6], look: [-0.95, -0.55, -0.5] },
];

export function easeOutCubic(t) {
  const c = Math.max(0, Math.min(1, t));
  return 1 - (1 - c) ** 3;
}

export function clamp01(v) {
  return Math.max(0, Math.min(1, v));
}

export function gradeDisplay(classification) {
  const meta = classification ? gateMeta(classification) : null;
  if (!meta) {
    return { grade: 'none', short: 'Nothing found', statement: 'Nothing found', toneClass: 'board-chip-none' };
  }
  if (meta.grade === 'evidence') {
    return { grade: 'evidence', short: 'Evidence', statement: meta.label, toneClass: 'board-chip-evidence' };
  }
  return { grade: 'lead', short: 'Lead, review needed', statement: meta.label, toneClass: 'board-chip-lead' };
}
