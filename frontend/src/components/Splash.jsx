import { useEffect, useState } from 'react';
import { useLocation } from 'react-router-dom';
import './Splash.css';

/* Brand intro: the mark is drawn, the seal is stamped, the name rises, a scan line passes, then the curtain lifts.
   Once per browser session, skipped by any click or key, never on the booth phone pages or verify links,
   and never for people who ask for reduced motion. */
const KEY = 'pv-intro-seen';
const SKIP = /^\/(booth|verify|board)/;
const NAME = 'Provenance';

function shouldShow(pathname) {
  try {
    if (SKIP.test(pathname)) return false;
    if (window.matchMedia?.('(prefers-reduced-motion: reduce)').matches) return false;
    return sessionStorage.getItem(KEY) !== '1';
  } catch { return false; }
}

export default function Splash() {
  const { pathname } = useLocation();
  const [state, setState] = useState(() => (shouldShow(pathname) ? 'play' : 'gone'));

  useEffect(() => {
    if (state !== 'play') return undefined;
    try { sessionStorage.setItem(KEY, '1'); } catch { /* private mode: show it once per load */ }
    const leave = () => setState((s) => (s === 'play' ? 'leave' : s));
    const t = setTimeout(leave, 2300);
    window.addEventListener('keydown', leave);
    return () => { clearTimeout(t); window.removeEventListener('keydown', leave); };
  }, [state]);

  useEffect(() => {
    if (state !== 'leave') return undefined;
    window.dispatchEvent(new Event('pv:splash-done')); // the landing hero starts its entrance as the curtain lifts
    const t = setTimeout(() => setState('gone'), 750);
    return () => clearTimeout(t);
  }, [state]);

  if (state === 'gone') return null;
  return (
    <div className={`splash ${state === 'leave' ? 'is-leaving' : ''}`} onClick={() => setState('leave')} role="presentation">
      <div className="splash-grid" aria-hidden="true" />
      <div className="splash-center">
        <svg className="splash-mark" viewBox="0 0 32 32" width="92" height="92" aria-hidden="true">
          <defs>
            <linearGradient id="splash-g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#2563eb" /><stop offset="1" stopColor="#1e40af" /></linearGradient>
          </defs>
          <rect className="splash-tile" width="32" height="32" rx="9" fill="url(#splash-g)" />
          <path className="splash-p" pathLength="1" d="M10 22V10h6.5a4.5 4.5 0 0 1 0 9H13" fill="none" stroke="#fff" strokeWidth="2.6" strokeLinecap="round" strokeLinejoin="round" />
          <circle className="splash-ring" cx="22.5" cy="22.5" r="2.8" fill="none" stroke="#38bdf8" strokeWidth="1" />
          <circle className="splash-dot" cx="22.5" cy="22.5" r="2.8" fill="#38bdf8" stroke="#fff" strokeWidth="1.4" />
        </svg>
        <h1 className="splash-name" aria-label={NAME}>
          {NAME.split('').map((ch, i) => <span key={i} style={{ '--i': i }} aria-hidden="true">{ch}</span>)}
        </h1>
        <p className="splash-tag">Forensic provenance for digital art</p>
        <div className="splash-bar" aria-hidden="true"><i /></div>
      </div>
      <div className="splash-beam" aria-hidden="true" />
      <span className="splash-skip">Click or press any key to skip</span>
    </div>
  );
}
