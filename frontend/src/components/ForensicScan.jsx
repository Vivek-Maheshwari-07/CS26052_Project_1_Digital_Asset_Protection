import { useEffect, useRef, useState } from 'react';
import catOrig from '../assets/cat-orig.png';
import catFlip from '../assets/cat-flip.png';
import catHeat from '../assets/cat-heatmap.png';
import './ForensicScan.css';

/* The landing hero: a looping, self-explaining run of the real pipeline on real output images.
   register -> a mirrored copy arrives -> keypoints are matched -> the copy is aligned -> pixels are compared -> graded.
   Stage geometry is a 1000 x 618 box: two 426:560 panes, 470 wide, 60 apart. */
const W = 470, H = 618, GAP = 60;
const PTS = [[31, 11], [37, 24], [14, 31], [27, 40], [41, 29], [44, 36], [66, 12], [84, 21], [62, 31], [91, 39], [74, 46], [57, 50], [18, 70], [47, 86], [71, 76], [86, 61]];
const STEPS = [
  { at: 0, key: 'register', label: 'Register', log: 'original.png · SHA-256 a3f9…7c21 · sealed 4 Dec 2026' },
  { at: 900, key: 'arrive', label: 'Upload copy', log: 'suspect.jpg · mirrored, re-encoded · searching your works' },
  { at: 2000, key: 'match', label: 'Match', log: 'SIFT keypoints · 472 matched' },
  { at: 4500, key: 'align', label: 'Align', log: 'MAGSAC homography · 100% inliers · shift 0.09 px' },
  { at: 5800, key: 'scan', label: 'Compare', log: 'pixel residual · 90th percentile 13 / 255' },
  { at: 7500, key: 'verdict', label: 'Grade', log: 'verdict · EVIDENCE: unchanged regions match pixel for pixel' },
];
const LOOP = 11000;
const reduced = () => window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;

export default function ForensicScan() {
  const rootRef = useRef(null);
  // Reduced motion: show the finished state and never start the clock.
  const [still] = useState(reduced);
  const [step, setStep] = useState(still ? STEPS.length - 1 : 0);
  const [cycle, setCycle] = useState(0);
  const [points, setPoints] = useState(still ? 472 : 0);

  // Phase clock: restarts every LOOP ms, pauses while the hero is off screen or the tab is hidden.
  useEffect(() => {
    if (still) return undefined;
    let timers = [], visible = true;
    const run = (first) => {
      timers.forEach(clearTimeout); timers = [];
      if (!first) { setStep(0); setPoints(0); setCycle((c) => c + 1); }
      STEPS.forEach((s, i) => { if (i) timers.push(setTimeout(() => setStep(i), s.at)); });
      timers.push(setTimeout(() => { if (visible && !document.hidden) run(); else timers = []; }, LOOP));
    };
    const io = new IntersectionObserver(([e]) => {
      const was = visible; visible = e.isIntersecting;
      if (visible && !was && timers.length === 0) run();
    }, { threshold: 0.2 });
    if (rootRef.current) io.observe(rootRef.current);
    run(true);
    return () => { timers.forEach(clearTimeout); io.disconnect(); };
  }, [still]);

  // Matched-points counter during the match phase.
  useEffect(() => {
    if (still || STEPS[step].key !== 'match') return undefined;
    let raf; const t0 = performance.now();
    const tick = (now) => { const p = Math.min(1, (now - t0) / 1500); setPoints(Math.round(472 * (1 - Math.pow(1 - p, 3)))); if (p < 1) raf = requestAnimationFrame(tick); };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [step, cycle, still]);

  const k = STEPS[step].key;
  const on = (name) => step >= STEPS.findIndex((s) => s.key === name);
  const cls = ['fs', on('arrive') && 'is-arrive', on('match') && 'is-match', on('align') && 'is-align', on('scan') && 'is-scan', on('verdict') && 'is-verdict', still && 'is-still'].filter(Boolean).join(' ');

  return (
    <figure className={cls} ref={rootRef} aria-label="Animated walkthrough: a mirrored copy is matched, aligned and compared with a registered original, and graded as evidence">
      <div className="fs-top">
        <span className="fs-dot" /><span className="fs-dot" /><span className="fs-dot" />
        <span className="fs-title">provenance · forensic check</span>
        <span className="fs-live"><i /> live</span>
      </div>

      <div className="fs-stage" key={cycle}>
        <div className="fs-pane fs-left">
          <img src={catOrig} alt="" />
          <span className="fs-tag">Registered original</span>
          <span className="fs-stamp-sm">sealed · 4 dec 2026</span>
        </div>
        <div className="fs-pane fs-right">
          <div className="fs-slot">Waiting for a suspected copy</div>
          <div className="fs-copy">
            <img src={catFlip} alt="" className="fs-copy-img" />
            <div className="fs-heat"><img src={catHeat} alt="" /></div>
            <div className="fs-beam" />
          </div>
          <span className="fs-tag fs-tag-copy">{on('align') ? 'Aligned copy' : 'Suspected copy'}</span>
        </div>

        <svg className="fs-links" viewBox={`0 0 ${W * 2 + GAP} ${H}`} preserveAspectRatio="none" aria-hidden="true">
          <defs>
            <linearGradient id="fs-g" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2={W * 2 + GAP} y2="0"><stop offset="0" stopColor="#2563eb" /><stop offset="1" stopColor="#38bdf8" /></linearGradient>
          </defs>
          {PTS.map(([x, y], i) => {
            const x1 = (x / 100) * W, y1 = (y / 100) * H, x2 = W + GAP + ((100 - x) / 100) * W;
            return (
              <g key={i} style={{ '--i': i }}>
                <line className="fs-line" x1={x1} y1={y1} x2={x2} y2={y1} pathLength="1" />
                <circle className="fs-kp" cx={x1} cy={y1} r="7" />
                <circle className="fs-kp" cx={x2} cy={y1} r="7" />
              </g>
            );
          })}
        </svg>

        <div className="fs-verdict" aria-hidden={!on('verdict')}>
          <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round"><path d="M12 2.5 4 5.5v6c0 5 3.4 8.8 8 10 4.6-1.2 8-5 8-10v-6l-8-3Z" /><path d="m8.5 12 2.5 2.5 4.5-5" /></svg>
          <span><b>Evidence</b><small>pixel match after alignment</small></span>
        </div>
      </div>

      <div className="fs-hud">
        <div><small>Matched points</small><b>{points}</b></div>
        <div><small>Leftover shift</small><b>{on('align') ? '0.09 px' : '—'}</b></div>
        <div><small>Pixel diff</small><b>{on('scan') ? '13 / 255' : '—'}</b></div>
      </div>

      <ol className="fs-steps">
        {STEPS.map((s, i) => <li key={s.key} className={i < step ? 'done' : i === step ? 'now' : ''}><i />{s.label}</li>)}
      </ol>
      <figcaption className="fs-log"><span className="fs-prompt">›</span> <span key={k} className="fs-log-text">{STEPS[step].log}</span></figcaption>
    </figure>
  );
}
