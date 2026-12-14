import { Link } from 'react-router-dom';
import { Logo } from '../Icons';
import { SCENE_RANGES } from './useLenisProgress';

export default function BoardHud({ sceneIndex, onNext, hudRef }) {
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
      </div>
    </header>
  );
}
