import { BOARD_CASES } from '../../data/boardCases';
import { IconAlert } from '../Icons';
import Seal from '../Seal';
import { gradeDisplay } from './boardLayout';

export function IconNone({ size = 14 }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.9"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <circle cx="12" cy="12" r="9" />
      <path d="M8 12h8" />
    </svg>
  );
}

export default function CardLabels({ registerLabelRef, hoveredId, focusedId }) {
  return (
    <div className="board-labels-layer" aria-hidden="true">
      {BOARD_CASES.map((item) => {
        const info = gradeDisplay(item.classification);
        const isHighlighted = hoveredId === item.id || focusedId === item.id;
        return (
          <div
            key={item.id}
            ref={(el) => registerLabelRef(item.id, el)}
            className={`board-pin-label ${info.toneClass} ${isHighlighted ? 'is-hovered' : ''}`}
            style={{ opacity: 0 }}
          >
            {info.grade === 'evidence' && <Seal size={13} />}
            {info.grade === 'lead' && <IconAlert size={13} />}
            {info.grade === 'none' && <IconNone size={13} />}
            <span>{info.short}</span>
          </div>
        );
      })}
    </div>
  );
}
