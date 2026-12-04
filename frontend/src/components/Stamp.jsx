import { useId } from 'react';

/** A notary stamp pressed onto a registered work: the ring, the circular text and the date land together with a small
 *  overshoot, then an ink ring spreads and fades. CSS only (features.css); it stays still for reduced motion. */
export default function Stamp({ date, label = 'Registered', size = 132 }) {
  const id = useId().replace(/:/g, '');
  const d = date ? new Date(date) : new Date();
  const day = d.toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' }).toUpperCase();
  return (
    <span className="stamp" style={{ width: size, height: size }} role="img" aria-label={`${label} on ${day}`}>
      <span className="stamp-ink" aria-hidden="true" />
      <svg viewBox="0 0 120 120" aria-hidden="true">
        <defs><path id={`${id}-arc`} d="M60 60 m-43 0 a43 43 0 1 1 86 0 a43 43 0 1 1 -86 0" /></defs>
        <circle cx="60" cy="60" r="55" className="stamp-ring" />
        <circle cx="60" cy="60" r="34" className="stamp-ring thin" />
        <text className="stamp-arc"><textPath href={`#${id}-arc`} startOffset="0">{`PROVENANCE · ${label.toUpperCase()} · PROVENANCE · ${label.toUpperCase()} ·`}</textPath></text>
        <text x="60" y="58" textAnchor="middle" className="stamp-day">{day.slice(0, 6)}</text>
        <text x="60" y="73" textAnchor="middle" className="stamp-year">{day.slice(7)}</text>
      </svg>
    </span>
  );
}
