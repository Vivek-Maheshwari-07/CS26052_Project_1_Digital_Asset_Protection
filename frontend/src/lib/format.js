// Search-signal verdicts (fused similarity score). They are NOT evidence: wording and colour are deliberately neutral so that only a
// pixel-evidence claim from the verification gate is ever presented as evidence of copying.
export const VERDICTS = {
  likely_match: { label: 'Similar image', tone: 'neutral' },
  possible_match: { label: 'Weakly similar', tone: 'neutral' },
  no_match: { label: 'No match', tone: 'ok' },
};

export const verdictMeta = (v) => VERDICTS[v] || VERDICTS.no_match;

// Geometric-verification claims. Only `evidence` grade may be called proof of derivation;
// `lead` grade always needs a person to look at the images.
export const GATE_CLAIMS = {
  TIER1: { label: 'Pixel evidence of copying', tone: 'evidence', grade: 'evidence' },
  TIER2: { label: 'Structural evidence of derivation', tone: 'evidence', grade: 'evidence' },
  // v2.1: a strong lead, never pixel evidence (a photo taken moments later can look the same)
  AI_DERIVATIVE: { label: 'Likely an edited copy (AI or retouch), review needed', tone: 'warn', grade: 'lead', strong: true },
  RELATED_DIFFERENT_CAPTURE: { label: 'Related image, review needed', tone: 'warn', grade: 'lead' },
  TIER3: { label: 'Similar content, review needed', tone: 'warn', grade: 'lead' },
};

export const gateMeta = (classification) => GATE_CLAIMS[classification] || null;

const CLAIM_ORDER = ['TIER1', 'AI_DERIVATIVE', 'TIER2', 'RELATED_DIFFERENT_CAPTURE', 'TIER3'];
const claimRank = (c) => { const i = CLAIM_ORDER.indexOf(c.classification); return i < 0 ? CLAIM_ORDER.length : i; };

/** Every claim the gate made on a check, strongest first. A collage can carry several (one per work found in it). */
export const claimsOf = (check) => [...(check?.gate?.claims || [])].sort((a, b) => claimRank(a) - claimRank(b));

/** The gate's claim for each work, keyed by work id. */
export const claimsByWork = (check) => {
  const byWork = new Map();
  claimsOf(check).forEach((c) => { if (!byWork.has(c.candidate_work_id)) byWork.set(c.candidate_work_id, c); });
  return byWork;
};

/** What a check shows as its outcome: the gate's grade first; a similarity-only result is never called a copy. */
export const outcomeMeta = (check) => {
  const gm = check?.gate_claim && gateMeta(check.gate_claim.classification);
  if (gm) return { ...gm, short: gm.grade === 'evidence' ? 'Evidence' : 'Lead' };
  if (check?.top_verdict && check.top_verdict !== 'no_match') return { label: 'Similar image, no pixel evidence', tone: 'neutral', grade: 'similar', short: 'Similar' };
  return { label: 'Nothing found', tone: 'ok', grade: 'none', short: 'None' };
};

export const pct = (x, digits = 1) => `${(x * 100).toFixed(digits)}%`;

export const formatDate = (iso, opts = { dateStyle: 'medium', timeStyle: 'short' }) =>
  new Date(iso).toLocaleString(undefined, opts);

export const relativeTime = (iso) => {
  const diff = (Date.now() - new Date(iso).getTime()) / 1000;
  if (diff < 60) return 'just now';
  const units = [['year', 31536000], ['month', 2592000], ['week', 604800], ['day', 86400], ['hour', 3600], ['minute', 60]];
  const [unit, secs] = units.find(([, s]) => diff >= s);
  return new Intl.RelativeTimeFormat(undefined, { numeric: 'auto' }).format(-Math.floor(diff / secs), unit);
};
