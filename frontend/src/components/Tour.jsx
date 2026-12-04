import { useCallback, useEffect, useLayoutEffect, useState } from 'react';
import { IconArrowLeft, IconArrowRight, IconClose } from './Icons';
import './Tour.css';

/* A guided spotlight tour of the landing page. Each step scrolls its element into view, dims everything else
   and explains it in a small card. Arrow keys, Enter and Esc work. Presenter mode advances on its own,
   with a progress bar, so it can run behind someone who is talking. Steps whose element is missing are skipped. */
export const TOUR_STEPS = [
  { sel: '.lp-hero h1', title: 'One promise', body: 'Register your original once. If an edited copy turns up later, Provenance shows, pixel by pixel, that it came from your work.' },
  { sel: '.fs', title: 'The whole pipeline in ten seconds', body: 'This runs on real output. Keypoints are matched, the copy is aligned onto the original, a heat-map shows what changed, and only then is it graded.', place: 'left' },
  { sel: '.lp-strip', title: 'Measured, not claimed', body: 'A sealed test on photographs we never trained or tuned on, run once. The limits are printed right next to the wins.' },
  { sel: '#why-not-a-hash', title: 'Why an exact hash is not enough', body: 'Change one pixel and SHA-256 becomes a different string. Perceptual fingerprints and alignment still recognise the picture.' },
  { sel: '#fool-lab', title: 'Try to fool it yourself', body: 'Crop, rotate, mirror, blur or recolour a registered work right here in the browser, then check it. The system has to find the original.' },
  { sel: '#claims', title: 'Evidence or only a lead', body: 'We call it evidence only when the aligned pixels agree. Anything weaker is a lead for a person to review, never proof.' },
  { sel: '#results', title: 'More evidence, fewer false alarms', body: 'Compared with fingerprint scores alone on the same images, the verification gate raises no false evidence on look-alikes.' },
  { sel: '.lp-links .lp-btn.primary', title: 'Now try it for real', body: 'Register a work, then check a copy. Every result comes with an overlay, a heat-map and a certificate anyone can verify.' },
];
const AUTO_MS = 6500;
const PAD = 10;

function useTargetRect(el, active) {
  const [rect, setRect] = useState(null);
  useLayoutEffect(() => {
    if (!active || !el) { setRect(null); return undefined; }
    let raf;
    const tick = () => {
      const r = el.getBoundingClientRect();
      setRect((p) => (p && p.top === r.top && p.left === r.left && p.width === r.width && p.height === r.height ? p : { top: r.top, left: r.left, width: r.width, height: r.height }));
      raf = requestAnimationFrame(tick);
    };
    tick();
    return () => cancelAnimationFrame(raf);
  }, [el, active]);
  return rect;
}

export default function Tour({ open, presenter = false, onClose }) {
  const [i, setI] = useState(0);
  const [auto, setAuto] = useState(presenter);
  const [list, setList] = useState([]);
  const [el, setEl] = useState(null);

  // Resolve the steps that exist on this page when the tour opens.
  useEffect(() => {
    if (!open) return;
    setList(TOUR_STEPS.filter((s) => document.querySelector(s.sel)));
    setI(0); setAuto(presenter);
  }, [open, presenter]);

  const step = open ? list[i] : null;
  const total = list.length;

  useEffect(() => {
    if (!step) { setEl(null); return; }
    const target = document.querySelector(step.sel);
    setEl(target);
    target?.scrollIntoView({ behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'center' });
  }, [step]);

  const rect = useTargetRect(el, open);
  const next = useCallback(() => (i + 1 >= total ? onClose() : setI(i + 1)), [i, total, onClose]);
  const prev = useCallback(() => setI((v) => Math.max(0, v - 1)), []);

  useEffect(() => {
    if (!open) return undefined;
    const key = (e) => {
      if (e.key === 'Escape') onClose();
      else if (e.key === 'ArrowRight' || e.key === 'Enter') { e.preventDefault(); next(); }
      else if (e.key === 'ArrowLeft') { e.preventDefault(); prev(); }
      else if (e.key === ' ') { e.preventDefault(); setAuto((a) => !a); }
    };
    window.addEventListener('keydown', key);
    return () => window.removeEventListener('keydown', key);
  }, [open, next, prev, onClose]);

  useEffect(() => {
    if (!open || !auto) return undefined;
    const t = setTimeout(next, AUTO_MS);
    return () => clearTimeout(t);
  }, [open, auto, i, next]);

  if (!open || !step) return null;

  // Spotlight box, clamped to the viewport so a tall section still reads as a highlight.
  const vw = window.innerWidth, vh = window.innerHeight;
  const hole = rect && {
    top: Math.max(8, rect.top - PAD), left: Math.max(8, rect.left - PAD),
    width: Math.min(vw - 16, rect.width + PAD * 2), height: Math.min(vh - 16, rect.height + PAD * 2),
  };
  // Card placement: beside the target on wide screens when asked, else below, else above, else docked at the bottom.
  const CW = Math.min(360, vw - 24), CH = 210;
  let card = { left: 12, top: vh - CH - 12 };
  if (hole) {
    if (step.place === 'left' && hole.left > CW + 40) card = { left: hole.left - CW - 20, top: Math.min(vh - CH - 12, Math.max(12, hole.top + 20)) };
    else if (hole.top + hole.height + CH + 20 < vh) card = { left: hole.left, top: hole.top + hole.height + 14 };
    else if (hole.top > CH + 20) card = { left: hole.left, top: hole.top - CH - 14 };
    card.left = Math.min(Math.max(12, card.left), vw - CW - 12);
  }

  return (
    <div className="tour" role="dialog" aria-modal="true" aria-labelledby="tour-title">
      <div className="tour-scrim" onClick={onClose} />
      {hole && <div className="tour-hole" style={hole} />}
      <div className="tour-card" style={{ left: card.left, top: card.top, width: CW }} key={i}>
        <div className="tour-head">
          <span className="tour-count">{String(i + 1).padStart(2, '0')} / {String(total).padStart(2, '0')}</span>
          {auto && <span className="tour-live"><i /> presenting</span>}
          <button className="tour-x" onClick={onClose} aria-label="End the tour"><IconClose size={16} /></button>
        </div>
        <h3 id="tour-title">{step.title}</h3>
        <p>{step.body}</p>
        <div className="tour-dots" aria-hidden="true">
          {list.map((s, n) => <button key={s.sel} className={n === i ? 'on' : n < i ? 'done' : ''} onClick={() => setI(n)} tabIndex={-1} />)}
        </div>
        <div className="tour-actions">
          <button className="tour-btn ghost" onClick={() => setAuto((a) => !a)}>{auto ? 'Pause' : 'Auto-play'}</button>
          <span style={{ flex: 1 }} />
          {i > 0 && <button className="tour-btn ghost" onClick={prev} aria-label="Previous step"><IconArrowLeft size={16} /></button>}
          <button className="tour-btn primary" onClick={next} autoFocus>{i + 1 >= total ? 'Finish' : 'Next'} {i + 1 < total && <IconArrowRight size={16} />}</button>
        </div>
        {auto && <div className="tour-progress"><i key={i} style={{ animationDuration: `${AUTO_MS}ms` }} /></div>}
      </div>
    </div>
  );
}
