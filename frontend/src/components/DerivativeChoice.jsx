/** What happens when someone registers an EDITED version of this work (an exact copy is always refused). */
export const DERIVATIVE_OPTIONS = [
  ['ask', 'Ask me', 'Held until you approve or reject it.'],
  ['allow', 'Allow, with credit', 'Registered at once; their certificate credits your work as the original.'],
  ['deny', 'Don\u2019t allow', 'Refused automatically; you are never asked.'],
];

export default function DerivativeChoice({ value, onChange, disabled, label = 'If someone registers an edited version of this work' }) {
  const hint = DERIVATIVE_OPTIONS.find(([v]) => v === value)?.[2];
  return (
    <div className="deriv-choice">
      <span className="deriv-label">{label}</span>
      <div className="segmented" role="radiogroup" aria-label={label}>
        {DERIVATIVE_OPTIONS.map(([v, text]) => (
          <button key={v} type="button" role="radio" aria-checked={value === v} className={value === v ? 'active' : ''}
            disabled={disabled} onClick={() => onChange(v)}>{text}</button>
        ))}
      </div>
      {hint && <small className="muted">{hint}</small>}
    </div>
  );
}
