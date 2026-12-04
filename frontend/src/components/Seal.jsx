/** The mark shown next to an Evidence grade: the shield outline draws itself, then the tick. CSS only (see features.css),
 *  and it stays still for people who ask for reduced motion. Used for Evidence only, so a Lead never looks like a pass. */
export default function Seal({ size = 22 }) {
  return (
    <svg className="seal" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path className="seal-shield" pathLength="1" d="M12 2.5 4 5.5v6c0 5 3.4 8.8 8 10 4.6-1.2 8-5 8-10v-6l-8-3Z" />
      <path className="seal-tick" pathLength="1" d="m8.5 12 2.5 2.5 4.5-5" />
    </svg>
  );
}
