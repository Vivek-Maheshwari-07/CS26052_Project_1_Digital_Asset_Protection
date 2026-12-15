import { useContext, useEffect, useRef } from 'react';
import { Link } from 'react-router-dom';
import { AuthContext } from '../../AuthContext';
import { IconArrowRight } from '../Icons';
import { getBoardScenes } from './boardScenes';

export default function SceneText({ sceneIndex, hideForPanel, onTextRectChange }) {
  const { status } = useContext(AuthContext);
  const scenes = getBoardScenes();
  const primaryCta = status === 'authed' ? '/works/new' : '/signup';
  const activeRef = useRef(null);

  useEffect(() => {
    const el = activeRef.current;
    if (!el || typeof ResizeObserver === 'undefined') return undefined;
    const sync = () => {
      const r = el.getBoundingClientRect();
      onTextRectChange?.({ top: Math.ceil(r.top), bottom: Math.ceil(r.bottom) });
    };
    sync();
    const raf = requestAnimationFrame(sync);
    const ro = new ResizeObserver(sync);
    ro.observe(el);
    el.addEventListener('transitionend', sync);
    window.addEventListener('resize', sync);
    return () => {
      cancelAnimationFrame(raf);
      ro.disconnect();
      el.removeEventListener('transitionend', sync);
      window.removeEventListener('resize', sync);
    };
  }, [sceneIndex, onTextRectChange]);

  return (
    <div
      className={`board-copy-layer ${hideForPanel ? 'is-panel-open' : ''}`}
      aria-hidden={hideForPanel || undefined}
    >
      {scenes.map((scene, idx) => {
        const active = idx === sceneIndex;
        const HeadingTag = idx === 0 ? 'h1' : 'h2';
        return (
          <section
            key={scene.id}
            ref={active ? activeRef : undefined}
            className={`board-scene-card ${active ? 'is-active' : ''}`}
            aria-hidden={hideForPanel || !active}
          >
            <p className="board-scene-kicker">Scene {idx + 1} · {scene.name}</p>
            <HeadingTag className="board-scene-heading">{scene.heading}</HeadingTag>
            <p className="board-scene-body">{scene.body}</p>
            {scene.tag && <p className="board-scene-tag">{scene.tag}</p>}
            {idx === scenes.length - 1 && (
              <div className="board-scene-actions">
                <Link to={primaryCta} className="btn btn-primary" tabIndex={active ? 0 : -1}>
                  Register your first work <IconArrowRight size={16} />
                </Link>
                <Link to="/" className="btn btn-ghost" tabIndex={active ? 0 : -1}>
                  Open the landing page
                </Link>
              </div>
            )}
          </section>
        );
      })}
    </div>
  );
}
