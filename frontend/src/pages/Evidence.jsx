import { useEffect, useMemo, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { apiClient, mediaUrl, certificateUrl, verifyPath, API_BASE } from '../api/client';
import { useToast } from '../components/Toast';
import Seal from '../components/Seal';
import { IconArrowLeft, IconAlert, IconDownload, IconShield, IconCopy, IconFingerprint, IconSparkle } from '../components/Icons';
import { gateMeta, pct, formatDate } from '../lib/format';

const hexToBits = (hex) =>
  hex.split('').flatMap((h) => parseInt(h, 16).toString(2).padStart(4, '0').split('').map(Number));

/** Plain-language reading of the two scores. When the gate graded this work, the scores only explain how it was found,
 *  so the text never contradicts the grade (a cropped copy can score low and still be pixel evidence). */
function explain(p, e, grade) {
  if (p == null || e == null) return 'The search scores were not recorded for this check.';
  if (grade === 'evidence' || grade === 'lead') {
    const low = e < 0.85 || p < 0.75;
    return `${low ? 'These scores are moderate because the copy is cropped, framed, mirrored, filtered or edited, which moves both of them. '
      : 'Both search scores are high. '}They only decided which registered work to examine; the ${grade === 'evidence' ? 'evidence grade' : 'lead'} above comes from aligning the two images and comparing their pixels.`;
  }
  if (e >= 0.9 && p >= 0.85) return 'Near-identical. Both the pixel structure and the content match, which is typical of a direct repost, resize or recompression.';
  if (e >= 0.85 && p < 0.75) return 'Same content, altered pixels. The AI embedding recognises the subject and composition, but the pixel structure changed. That pattern fits cropping, rotation, flipping, colour filters or an AI re-render.';
  if (e >= 0.85) return 'Strong match on both signals with some editing, such as colour or contrast changes, light cropping or compression.';
  if (e >= 0.7) return 'Related imagery. The subject and composition are similar, but not enough to say it is the same work. It may be a heavy edit or a different image of the same scene.';
  return 'Weak similarity. The images share some visual features, but this is unlikely to be a copy.';
}

function HashGrid({ a, b }) {
  const A = hexToBits(a), B = hexToBits(b);
  const diff = A.filter((bit, i) => bit !== B[i]).length;
  const grid = (bits, other) => (
    <div className="bit-grid">
      {bits.map((bit, i) => <span key={i} className={`${bit ? 'on' : ''} ${bit !== other[i] ? 'diff' : ''}`} />)}
    </div>
  );
  return (
    <div className="hash-compare">
      <div><small>Suspected copy</small>{grid(A, B)}<code>{a}</code></div>
      <div><small>Registered original</small>{grid(B, A)}<code>{b}</code></div>
      <p className="muted small"><strong>{diff} of 64 bits differ</strong> (Hamming distance). Outlined cells are the bits that changed.</p>
    </div>
  );
}

/** The inspection viewer: the two images, then (when the gate produced them) the proof images in the same large frame. */
function CompareView({ copy, original, proof }) {
  const [mode, setMode] = useState('side');
  const [pos, setPos] = useState(50);
  const modes = [['side', 'Side by side'], ['slider', 'Slider'],
    ...EVIDENCE_IMAGES.filter(([k]) => proof?.[k]).map(([k, title]) => [k, title.replace('Aligned overlay', 'Overlay').replace('Difference heatmap', 'Heat-map')])];
  const proofItem = EVIDENCE_IMAGES.find(([k]) => k === mode);
  return (
    <div className="compare panel">
      <div className="compare-head">
        <span className="compare-label">Inspect</span>
        <div className="segmented" role="tablist" aria-label="Inspection view">
          {modes.map(([k, label]) => (
            <button key={k} role="tab" aria-selected={mode === k} className={mode === k ? 'active' : ''} onClick={() => setMode(k)}>{label}</button>
          ))}
        </div>
      </div>
      {mode === 'side' && (
        <div className="compare-side">
          <figure><div className="frame"><img src={copy} alt="Suspected copy" /></div><figcaption>Suspected copy</figcaption></figure>
          <figure><div className="frame"><img src={original} alt="Registered original" /></div><figcaption>Registered original</figcaption></figure>
        </div>
      )}
      {mode === 'slider' && (
        <div className="compare-slider">
          <img src={original} alt="Registered original" />
          <img src={copy} alt="Suspected copy" style={{ clipPath: `inset(0 ${100 - pos}% 0 0)` }} />
          <span className="slider-line" style={{ left: `${pos}%` }} />
          <span className="slider-tag left">Copy</span><span className="slider-tag right">Original</span>
          <input type="range" min="0" max="100" value={pos} onChange={(e) => setPos(+e.target.value)} aria-label="Reveal" />
        </div>
      )}
      {proofItem && (
        <figure className="compare-proof">
          <div className="frame"><img src={mediaUrl(proof[mode])} alt={proofItem[1]} /></div>
          <figcaption><strong>{proofItem[1]}.</strong> {proofItem[2]}</figcaption>
        </figure>
      )}
    </div>
  );
}

const EVIDENCE_IMAGES = [
  ['overlay', 'Aligned overlay', '50/50 blend of your original and the suspected copy after alignment.'],
  ['heatmap', 'Difference heatmap', 'Where the aligned images still differ (red is a large difference).'],
  ['changes', 'Changed regions', 'Areas that differ strongly after alignment are tinted red.'],
  ['matches', 'Matched points', 'Points matched between the two images that agree on one transform.'],
];

/** Geometric verification: what the alignment found, with the images and numbers behind it. */
function GatePanel({ gate, claim, candidate, showImages }) {
  const m = candidate?.metrics || {};
  const gm = claim && gateMeta(claim.classification);
  // capture times are shown as plain facts for the reviewer; they never change a grade (metadata can be missing or edited)
  const ct = gate.capture_times;
  const wt = ct?.works?.[candidate?.work_id];
  const gap = ct?.gap_seconds?.[candidate?.work_id];
  let captureNote = null;
  if (claim && ct) {
    if (ct.suspect && wt) {
      captureNote = `Capture times: this file ${ct.suspect.text}, registered original ${wt.text}`
        + (gap === 0 ? ' (the same capture time).' : ` (${gap < 1 ? gap.toFixed(3) : gap.toFixed(1)} s apart; different capture times point to a different shot, though metadata can be edited).`);
    } else if (!ct.suspect) {
      captureNote = 'This file carries no capture time (shared copies usually lose it), which says nothing either way.';
    } else {
      captureNote = 'The registered original has no capture time on record.';
    }
  }
  // every claim carries its own visible proof; older results only have the images of the strongest candidate
  const proofUrls = gate.evidence_urls_by_work?.[candidate?.work_id] || (showImages ? gate.evidence_urls : null);
  return (
    <section className="panel gate-panel">
      <div className="gate-text">
      <h3 className="panel-title"><IconShield size={16} /> Alignment and pixel comparison</h3>
      {gm ? (
        <p className="muted small">What was measured after aligning the suspected copy onto the registered original. The images on the right are the proof.</p>
      ) : (
        <p className="muted small">
          {m.credible
            ? 'The images align, but the differences were too large to report evidence or a lead.'
            : 'No consistent alignment between the two images was found.'}
        </p>
      )}
      {captureNote && <p className="muted small">{captureNote}</p>}
      {m.credible && (
        <ul className="explainer">
          <li><span>Matched points: <b>{m.inlier_count}</b> ({pct(m.tight_inlier_frac ?? 0, 0)} fit tightly){m.flipped ? ', copy is mirrored' : ''}</span></li>
          {m.residual_p90 !== undefined && <li><span>Pixel difference (90th percentile): <b>{m.residual_p90.toFixed(0)}</b> of 255</span></li>}
          {m.flow_median_px !== undefined && <li><span>Median leftover shift: <b>{m.flow_median_px.toFixed(2)} px</b></span></li>}
          {m.edge_corr_fine !== undefined && <li><span>Edge structure agreement: <b>{pct(m.edge_corr_fine, 0)}</b></span></li>}
        </ul>
      )}
      {gate.origin && (
        <p className="muted small">
          Origin metadata: {gate.origin.details?.map((d) => d.replace(/\.+$/, '')).join('; ')}. This is only what the file declares, and absence of metadata does not mean the image is real.
        </p>
      )}
      </div>
      {proofUrls && (
        <div className="gate-images">
          {EVIDENCE_IMAGES.filter(([k]) => proofUrls[k]).map(([k, title, note]) => (
            <figure key={k}>
              <img src={mediaUrl(proofUrls[k])} alt={title} loading="lazy" style={{ width: '100%' }} />
              <figcaption><strong>{title}.</strong> <span className="muted small">{note}</span></figcaption>
            </figure>
          ))}
        </div>
      )}
    </section>
  );
}

/** The answer first: grade, one-line statement and the few measurements a reviewer needs, each checkable below. */
function VerdictStrip({ gm, claim, metrics, gap, registeredBefore, registeredAt, aiDeclared }) {
  const tone = gm ? gm.tone : 'neutral';
  const tiles = [];
  if (metrics.credible) {
    tiles.push(['Matched points', `${metrics.inlier_count}`, `${pct(metrics.tight_inlier_frac ?? 0, 0)} fit one transform`]);
    if (metrics.flow_median_px !== undefined) tiles.push(['Leftover shift', `${Number(metrics.flow_median_px).toFixed(2)} px`, 'median, after alignment']);
    if (metrics.residual_p90 !== undefined) tiles.push(['Pixel difference', `${Number(metrics.residual_p90).toFixed(0)} / 255`, '90th percentile']);
  }
  if (gap !== undefined && gap !== null) tiles.push(['Capture-time gap', gap === 0 ? 'same time' : `${gap < 1 ? gap.toFixed(3) : gap.toFixed(1)} s`, 'from file metadata (editable)']);
  tiles.push(['Registered first', registeredBefore ? 'Yes' : 'No', formatDate(registeredAt, { dateStyle: 'medium' })]);
  const headline = gm ? gm.label : 'Similar image, no pixel evidence';
  const sub = gm ? claim.statement : 'A similarity search found this work, but aligned pixels did not show that the image derives from it. Compare the images yourself before acting.';
  return (
    <section className={`verdict-strip tone-${tone}`} aria-label="Result">
      <div className="vs-main">
        <span className="vs-grade">{gm?.grade === 'evidence' && <Seal size={15} />}{gm ? (gm.grade === 'evidence' ? 'Evidence' : gm.strong ? 'Strong lead' : 'Lead') : 'No evidence'}</span>
        <h2>{headline}</h2>
        <p>{sub}</p>
        {gm?.grade === 'evidence' && <p className="vs-limit">Limit: pixel agreement cannot tell a copy from a nearly identical frame taken moments apart. Check the capture times and the images.</p>}
        {gm && gm.grade !== 'evidence' && <p className="vs-limit">A lead for human review, not proof of copying.</p>}
        {aiDeclared && (
          <p className="vs-limit"><span className="chip chip-notary">Declares AI generation</span> The suspected copy&apos;s own metadata says AI made or edited it. That is what the file declares, not a detection.</p>
        )}
      </div>
      <dl className="vs-tiles">
        {tiles.map(([k, v, n]) => (
          <div key={k}><dt>{k}</dt><dd>{v}</dd><small>{n}</small></div>
        ))}
      </dl>
    </section>
  );
}

function ScoreBar({ label, value, color, children }) {
  return (
    <div className="score-bar">
      <div className="sb-head"><strong>{label}</strong><span>{value == null ? 'not recorded' : pct(value)}</span></div>
      <div className="sb-track"><span style={{ width: `${Math.max(0, value ?? 0) * 100}%`, background: color }} /></div>
      <p className="muted small">{children}</p>
    </div>
  );
}

/** The case-file header: a case number, the two exhibits and the chain of custody, in the order it happened. */
function CaseFile({ check, match, gm, meta }) {
  const caseNo = `PRV-${check.id.replace(/-/g, '').slice(0, 4)}-${check.id.replace(/-/g, '').slice(4, 8)}`.toUpperCase();
  const d = (x) => formatDate(x, { dateStyle: 'medium' });
  const steps = [
    ['Registered', d(match.registered_at)],
    ['Chained', match.entry_hash ? `${match.entry_hash.slice(0, 10)}…` : 'registry entry'],
    ['Timestamp', 'submitted to OpenTimestamps'],
    ['Checked', d(check.created_at)],
    ['Graded', gm ? gm.label : meta.label],
  ];
  return (
    <section className={`casefile tone-${meta.tone}`} aria-label="Case file">
      <div className="cf-top">
        <span className="cf-no"><small>Case file</small>{caseNo}</span>
        <span className={`cf-stamp tone-${meta.tone}`}>{gm?.grade === 'evidence' ? 'Evidence' : gm?.strong ? 'Strong lead · review' : gm ? 'Lead · review' : 'Similar only'}</span>
      </div>
      <div className="cf-body">
        <div className="cf-exhibits">
          <figure><span>Exhibit A</span><img src={mediaUrl(match.image_url)} alt="Registered original" /><figcaption>Registered original</figcaption></figure>
          <figure><span>Exhibit B</span><img src={mediaUrl(check.query_image_url)} alt="Suspected copy" /><figcaption>Suspected copy</figcaption></figure>
        </div>
        <ol className="cf-chain">
          {steps.map(([t, v], i) => <li key={t} style={{ '--i': i }}><i /><b>{t}</b><small>{v}</small></li>)}
        </ol>
      </div>
    </section>
  );
}

export default function Evidence() {
  const { checkId, matchWorkId } = useParams();
  const toast = useToast();
  const [check, setCheck] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    apiClient(`/api/checks/${checkId}`).then(setCheck).catch((err) => setError(err.message));
  }, [checkId]);

  const match = useMemo(() => check?.results.find((r) => r.work_id === matchWorkId), [check, matchWorkId]);

  if (error) return <div className="empty-state"><span className="empty-icon error"><IconAlert size={28} /></span><h3>Evidence not found</h3><p>{error}</p><Link className="btn btn-ghost" to="/check">Back to check</Link></div>;
  if (!check) return <div className="full-loader inline"><span className="spinner" /></div>;
  if (!match) return <div className="empty-state"><h3>This match isn't part of that check</h3><Link className="btn btn-ghost" to={`/check/${checkId}`}>Back to results</Link></div>;

  const gate = check.gate && !check.gate.error ? check.gate : null;
  const claim = gate?.claims?.find((c) => c.candidate_work_id === matchWorkId) || null;
  const candidate = gate?.candidates?.find((c) => c.work_id === matchWorkId) || null;
  const gm = claim && gateMeta(claim.classification);
  const meta = gm || { label: 'Similar image', tone: 'neutral' };
  const verifyLink = `${window.location.origin}${verifyPath(match.work_id)}`;

  // The exported note states the grade, the measured numbers, the capture times and the limit. It carries no fused similarity score.
  const cm = candidate?.metrics || {};
  const ct = gate?.capture_times;
  const wt = ct?.works?.[match.work_id];
  const gap = ct?.gap_seconds?.[match.work_id];
  const captureLine = !ct ? null
    : (ct.suspect && wt
      ? `Capture times: suspected copy ${ct.suspect.text}, registered original ${wt.text}${gap === 0 ? ' (the same capture time)' : ` (${gap} s apart)`}`
      : 'Capture times: not available for both files (shared copies usually lose them, and metadata can be edited)');
  const summary = [
    gm?.grade === 'evidence' ? 'IMAGE COMPARISON EVIDENCE' : gm ? 'IMAGE COMPARISON LEAD (NOT PROOF)' : 'SIMILAR IMAGE (SEARCH SIGNAL, NOT PROOF)',
    `Registered work: "${match.title}" by ${match.owner_name}`,
    `Registered on: ${formatDate(match.registered_at, { dateStyle: 'long', timeStyle: 'long' })}`,
    `Registry hash: ${match.entry_hash}`,
    `Public record: ${verifyLink}`,
    '',
    `Suspected copy checked: ${formatDate(check.created_at, { dateStyle: 'long', timeStyle: 'long' })}`,
    gm ? `Result: ${gm.label}. ${claim.statement}` : 'Result: found by a similarity search; the alignment test did not show pixel evidence.',
    cm.credible ? `Alignment: ${cm.inlier_count} matched points; median leftover shift ${Number(cm.flow_median_px ?? 0).toFixed(2)} px; pixel difference (90th percentile) ${Number(cm.residual_p90 ?? 0).toFixed(0)} of 255` : null,
    captureLine,
    gm?.grade === 'evidence'
      ? 'LIMIT: pixel agreement cannot tell a copy from a nearly identical frame taken moments apart; compare the capture times and the images before relying on this.'
      : 'NOTE: this is a lead for human review, not proof that the image was copied.',
  ].filter((line) => line !== null).join('\n');

  const copySummary = async () => {
    try {
      await navigator.clipboard.writeText(summary);
      toast(gm?.grade === 'evidence'
        ? 'Evidence summary copied. Paste it into a takedown request.'
        : 'Report copied. It is a lead for review, not proof of copying.');
    } catch {
      toast('Could not copy to clipboard', 'error');
    }
  };

  return (
    <div className="page-enter evidence">
      <Link to={`/check/${checkId}`} className="back-link"><IconArrowLeft size={15} /> Back to results</Link>
      <div className="print-only report-head">
        <strong>Provenance · Image comparison report</strong>
        <span>Generated {formatDate(new Date().toISOString(), { dateStyle: 'long', timeStyle: 'short' })} · Check {check.id}</span>
        <span>Public record of the registered work: {verifyLink}</span>
      </div>

      <CaseFile check={check} match={match} gm={gm} meta={meta} />

      <header className={`evidence-head tone-${meta.tone}`}>
        <div>
          <p className="eyebrow">Comparison with a registered work</p>
          <h1 className="page-title">“{match.title}”</h1>
          <p className="muted">
            {match.is_own ? 'Your registered work' : `Registered by ${match.owner_name}`} · {formatDate(match.registered_at)}
          </p>
        </div>
        <div className="evidence-actions">
          <button className="btn btn-primary" onClick={copySummary}><IconCopy size={16} /> {gm?.grade === 'evidence' ? 'Copy evidence summary' : 'Copy review note'}</button>
          <button className="btn btn-ghost" onClick={() => window.print()}><IconDownload size={16} /> Download report (PDF)</button>
          <a className="btn btn-ghost" href={certificateUrl(match.work_id)} target="_blank" rel="noreferrer"><IconShield size={16} /> Certificate</a>
        </div>
      </header>

      <VerdictStrip gm={gm} claim={claim} metrics={cm} gap={ct?.suspect && wt ? gap : null}
        registeredBefore={new Date(match.registered_at) < new Date(check.created_at)} registeredAt={match.registered_at}
        aiDeclared={gate?.origin?.ai_generated_declared === true} />

      <div className="evidence-stack">
        <CompareView copy={mediaUrl(check.query_image_url)} original={mediaUrl(match.image_url)}
          proof={gate?.evidence_urls_by_work?.[matchWorkId] || (gate?.evidence_work_id === matchWorkId ? gate?.evidence_urls : null)} />
        {gate && (
          <GatePanel gate={gate} claim={claim} candidate={candidate}
            showImages={gate.evidence_work_id === matchWorkId} />
        )}
        <div className="evidence-lower">
          <section className="panel">
            <h3 className="panel-title"><IconShield size={16} /> Registration record</h3>
            <p className="muted small">The original was in the registry before this check. Its record and Bitcoin timestamp can be verified independently.</p>
            <div className="hash-value static"><code>{match.entry_hash}</code></div>
            <div className="action-row">
              <Link className="btn btn-ghost" to={verifyPath(match.work_id)}>Open public record</Link>
              <a className="btn btn-ghost" href={`${API_BASE}/api/public/works/${match.work_id}/record.json`}>record.json</a>
            </div>
          </section>
          <details className="panel tech-details">
            <summary><IconSparkle size={16} /> Technical details: the search signals</summary>
            <p className="muted small">These scores only found this work among your registered works. They are not evidence of copying; the alignment and pixel comparison above is.</p>
            <p className="explain">{explain(match.phash_score, match.embedding_score, gm?.grade)}</p>
            <ScoreBar label="AI embedding" value={match.embedding_score} color="var(--brand)">
              Compares what the image shows (subject, composition, style) using a CLIP vision model.
            </ScoreBar>
            <ScoreBar label="Perceptual hash" value={match.phash_score} color="var(--brand-2)">
              Compares the coarse pixel structure. It drops quickly after crops, rotations and flips.
            </ScoreBar>
            <ScoreBar label="Combined search score" value={match.confidence} color="var(--brand)">
              Weighted toward the embedding, so edits that only break the hash are still found.
            </ScoreBar>
            <h4 className="tech-sub"><IconFingerprint size={14} /> Perceptual hash comparison</h4>
            {check.query_phash && match.work_phash && <HashGrid a={check.query_phash} b={match.work_phash} />}
          </details>
        </div>
      </div>
      <p className="print-only report-foot">
        What this report shows: whether the suspected copy's pixels agree with the registered original after alignment, with the images that prove it.
        It does not establish who created either image. Evidence is shown only when aligned pixels agree; a lead needs a person to review it.
        Pixel agreement cannot tell a copy from a nearly identical frame taken moments apart. Registry hash {match.entry_hash}.
      </p>
    </div>
  );
}
