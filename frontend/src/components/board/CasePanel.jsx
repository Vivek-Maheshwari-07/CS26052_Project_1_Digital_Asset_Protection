import { useEffect, useRef } from 'react';
import { IconAlert, IconChevronLeft, IconChevronRight, IconClose } from '../Icons';
import Seal from '../Seal';
import { IconNone } from './CardLabels';
import { gradeDisplay } from './boardLayout';

export default function CasePanel({ item, onClose, onStep, onHeightChange }) {
  const closeBtnRef = useRef(null);
  const panelRef = useRef(null);

  useEffect(() => {
    if (item) {
      closeBtnRef.current?.focus();
    }
  }, [item]);

  useEffect(() => {
    const el = panelRef.current;
    if (!item || !el || typeof ResizeObserver === 'undefined') {
      onHeightChange?.(0);
      return undefined;
    }
    const sync = () => onHeightChange?.(Math.ceil(el.getBoundingClientRect().height));
    sync();
    const ro = new ResizeObserver(sync);
    ro.observe(el);
    return () => {
      ro.disconnect();
      onHeightChange?.(0);
    };
  }, [item, onHeightChange]);

  if (!item) return null;

  const info = gradeDisplay(item.classification);
  const m = item.measurements;

  return (
    <aside
      ref={panelRef}
      className="board-case-panel"
      role="dialog"
      aria-modal="false"
      aria-labelledby="board-case-panel-title"
    >
      <div className="board-case-panel-head">
        <span className={`board-chip ${info.toneClass}`}>
          {info.grade === 'evidence' && <Seal size={14} />}
          {info.grade === 'lead' && <IconAlert size={14} />}
          {info.grade === 'none' && <IconNone size={14} />}
          <span>{info.short}</span>
        </span>
        <button
          ref={closeBtnRef}
          type="button"
          className="board-panel-close"
          onClick={onClose}
          aria-label="Close detail panel"
        >
          <IconClose size={18} />
        </button>
      </div>

      <h2 id="board-case-panel-title" className="board-panel-title">
        {item.label}
      </h2>
      <p className="board-panel-statement">{info.statement}</p>

      {m ? (
        <dl className="board-panel-metrics">
          <div>
            <dt>matched points</dt>
            <dd>{m.matched.toLocaleString('en-US')}</dd>
          </div>
          <div>
            <dt>residual (px)</dt>
            <dd>{m.residualPx.toFixed(1)}</dd>
          </div>
          <div>
            <dt>changed fraction</dt>
            <dd>{m.changedFrac.toFixed(1)}</dd>
          </div>
        </dl>
      ) : (
        <p className="board-panel-empty">No alignment measurements</p>
      )}

      <p className="board-panel-note">{item.note}</p>

      <div className="board-panel-nav">
        <button
          type="button"
          className="board-panel-step"
          onClick={() => onStep(-1)}
          aria-label="Previous card"
        >
          <IconChevronLeft size={16} /> Prev
        </button>
        <span className="board-panel-hint">Esc to close · ← → to step</span>
        <button
          type="button"
          className="board-panel-step"
          onClick={() => onStep(1)}
          aria-label="Next card"
        >
          Next <IconChevronRight size={16} />
        </button>
      </div>
    </aside>
  );
}
