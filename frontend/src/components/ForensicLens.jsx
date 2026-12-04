import { useState } from 'react';

/** Draggable before/after inspection lens in a viewfinder frame. Real images only; the scan beam is decorative and stops for reduced motion. */
export default function ForensicLens({ before, after, beforeLabel, afterLabel, caption, chips = [] }) {
  const [pos, setPos] = useState(56);
  return (
    <figure className="lens">
      <div className="lens-frame">
        <img src={after} alt={afterLabel} className="lens-img" draggable="false" />
        <img src={before} alt={beforeLabel} className="lens-img lens-top" style={{ clipPath: `inset(0 ${100 - pos}% 0 0)` }} draggable="false" />
        <span className="lens-divider" style={{ left: `${pos}%` }} aria-hidden="true">
          <span className="lens-handle">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round"><path d="M9 6l-6 6 6 6M15 6l6 6-6 6" /></svg>
          </span>
        </span>
        <span className="lens-tag left">{beforeLabel}</span>
        <span className="lens-tag right">{afterLabel}</span>
        <span className="vf tl" aria-hidden="true" /><span className="vf tr" aria-hidden="true" />
        <span className="vf bl" aria-hidden="true" /><span className="vf br" aria-hidden="true" />
        <span className="lens-beam" aria-hidden="true" />
        <input className="lens-range" type="range" min="0" max="100" value={pos} onChange={(e) => setPos(+e.target.value)}
          aria-label={`Drag to compare: ${beforeLabel} and ${afterLabel}`} />
      </div>
      {caption && <figcaption>{caption}</figcaption>}
      {chips.length > 0 && <div className="lp-chips">{chips.map((c) => <span key={c}>{c}</span>)}</div>}
    </figure>
  );
}
