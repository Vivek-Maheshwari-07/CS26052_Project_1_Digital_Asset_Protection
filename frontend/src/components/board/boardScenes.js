import { BOARD_CASES, BOARD_ORIGINAL } from '../../data/boardCases';
import results from '../../data/results.json';
import { gateMeta } from '../../lib/format';

const DEFAULT_FOCUS_CASE = BOARD_CASES.find((c) => c.id === 'c5') || BOARD_CASES[0];

export function getBoardScenes(focusedCase = DEFAULT_FOCUS_CASE) {
  const sameScene = results?.blind?.v2_0_0?.groups?.same_scene;
  const sameSceneFalse = sameScene?.false_evidence ?? 6;
  const sameSceneTotal = sameScene?.n ?? 160;

  const meta = focusedCase?.classification ? gateMeta(focusedCase.classification) : null;
  const gradeLabel = meta ? meta.label : 'Nothing found';
  const m = focusedCase?.measurements;
  const caseSummary = m
    ? `${focusedCase.label} — ${gradeLabel}. ${m.matched.toLocaleString('en-US')} matched points, residual ${m.residualPx.toFixed(1)} px, changed ${m.changedFrac.toFixed(1)}.`
    : `${focusedCase.label} — ${gradeLabel}. ${focusedCase.note}`;

  return [
    {
      id: 'hook',
      name: 'Hook',
      heading: 'One original. Everything that came after.',
      body: 'Register it once. Then see what happens to copies.',
      tag: `${BOARD_ORIGINAL.registeredLabel} · SHA-256 ${BOARD_ORIGINAL.shaShort}`,
    },
    {
      id: 'spread',
      name: 'The spread',
      heading: 'Six copies arrive.',
      body: 'Cropped, mirrored, recompressed, screenshotted, sharpened, and one photo that has nothing to do with it.',
    },
    {
      id: 'threads',
      name: 'The threads',
      heading: 'Evidence only when the pixels agree.',
      body: 'After alignment the unchanged regions must match. Otherwise it is a lead for a person, or nothing.',
    },
    {
      id: 'zoom',
      name: 'Deep zoom',
      heading: 'Look closer.',
      body: caseSummary,
    },
    {
      id: 'limits',
      name: 'Where it stops',
      heading: 'Where it stops.',
      body: `Near-identical frames taken seconds apart can pass pixel checks: ${sameSceneFalse} of ${sameSceneTotal} in the sealed test. The evidence page shows capture times and says so.`,
    },
  ];
}
