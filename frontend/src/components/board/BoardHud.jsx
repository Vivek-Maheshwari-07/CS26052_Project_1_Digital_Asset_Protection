import { Link } from 'react-router-dom';
import { Logo } from '../Icons';
import { SCENE_RANGES } from './useLenisProgress';

function IconKey({ size = 16 }) {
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
      <circle cx="12" cy="12" r="9.5" />
      <path d="M12 10.5v6M12 7.5h.01" />
    </svg>
  );
}

export default function BoardHud({ sceneIndex, onNext, hudRef, legendOpen, onToggleLegend, keyBtnRef }) {
  const total = SCENE_RANGES.length;
  const isLast = sceneIndex >= total - 1;
  const nextScene = isLast ? SCENE_RANGES[0] : SCENE_RANGES[sceneIndex + 1];

  return (
    <header ref={hudRef} className="board-hud">
      <div className="board-hud-left">
        <Link to="/" className="board-skip">
          Skip to the page →
        </Link>
        <Link to="/" className="board-brand" aria-label="Provenance home">
          <Logo size={24} />
          <span>Provenance</span>
        </Link>
      </div>

      <div className="board-hud-right">
        <span className="board-counter" aria-live="polite">
          Scene {sceneIndex + 1} of {total}
        </span>
        <button
          type="button"
          className="board-next-btn"
          onClick={() => onNext(nextScene.target)}
        >
          {isLast ? 'Back to top ↑' : `Next: ${nextScene.name} ↓`}
        </button>
        <button
          ref={keyBtnRef}
          type="button"
          className="board-key-btn"
          aria-expanded={legendOpen}
          aria-controls="board-legend-popover"
          onClick={onToggleLegend}
        >
          <IconKey size={16} />
          <span>Key</span>
        </button>
      </div>
    </header>
  );
}
