import { IconAlert } from '../Icons';
import Seal from '../Seal';
import { IconNone } from './CardLabels';
import { gradeDisplay } from './boardLayout';

const LEGEND_ROWS = [
  { id: 'evidence', classification: 'TIER1', line: 'solid' },
  { id: 'lead', classification: 'RELATED_DIFFERENT_CAPTURE', line: 'dashed' },
  { id: 'none', classification: null, line: 'cut' },
];

function LineSample({ kind }) {
  if (kind === 'solid') {
    return (
      <svg className="board-legend-line" width="26" height="14" viewBox="0 0 26 14" aria-hidden="true">
        <line x1="2" y1="7" x2="24" y2="7" stroke="var(--ok)" strokeWidth="2.5" strokeLinecap="round" />
      </svg>
    );
  }
  if (kind === 'dashed') {
    return (
      <svg className="board-legend-line" width="26" height="14" viewBox="0 0 26 14" aria-hidden="true">
        <line
          x1="2"
          y1="7"
          x2="24"
          y2="7"
          stroke="var(--warn)"
          strokeWidth="2.5"
          strokeLinecap="round"
          strokeDasharray="5 3"
        />
      </svg>
    );
  }
  return (
    <svg className="board-legend-line" width="26" height="14" viewBox="0 0 26 14" aria-hidden="true">
      <path d="M2 7h7M17 7h7" stroke="var(--edge)" strokeWidth="2.5" strokeLinecap="round" />
    </svg>
  );
}

export function LegendEntries() {
  return (
    <>
      <ul className="board-legend-list">
        {LEGEND_ROWS.map((row) => {
          const info = gradeDisplay(row.classification);
          return (
            <li key={row.id} className="board-legend-item">
              <LineSample kind={row.line} />
              <span className={`board-legend-icon board-legend-icon-${info.grade}`}>
                {info.grade === 'evidence' && <Seal size={14} />}
                {info.grade === 'lead' && <IconAlert size={14} />}
                {info.grade === 'none' && <IconNone size={14} />}
              </span>
              <span className="board-legend-word">{info.short}</span>
            </li>
          );
        })}
      </ul>
      <p className="board-legend-caption">Solid, dashed or cut: what the gate found.</p>
    </>
  );
}

export default function BoardLegend({ variant = 'bar', visible = false, id, popoverRef }) {
  if (variant === 'static') {
    return (
      <div className="board-legend-static" aria-label="Thread legend">
        <LegendEntries />
      </div>
    );
  }

  if (variant === 'popover') {
    return (
      <div
        id={id}
        ref={popoverRef}
        className={`board-legend-popover ${visible ? 'is-open' : ''}`}
        role="region"
        aria-label="Thread legend"
        hidden={!visible}
      >
        <LegendEntries />
      </div>
    );
  }

  return (
    <div className={`board-legend-bar ${visible ? 'is-visible' : ''}`}>
      <LegendEntries />
    </div>
  );
}
