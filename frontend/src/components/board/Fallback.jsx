import { useContext } from 'react';
import { Link } from 'react-router-dom';
import { AuthContext } from '../../AuthContext';
import { BOARD_CASES, BOARD_ORIGINAL } from '../../data/boardCases';
import { IconAlert, IconArrowRight, Logo } from '../Icons';
import Seal from '../Seal';
import BoardLegend from './BoardLegend';
import { IconNone } from './CardLabels';
import { gradeDisplay } from './boardLayout';
import { getBoardScenes } from './boardScenes';

function GradeChip({ classification }) {
  const info = gradeDisplay(classification);
  return (
    <span className={`board-chip ${info.toneClass}`}>
      {info.grade === 'evidence' && <Seal size={15} />}
      {info.grade === 'lead' && <IconAlert size={15} />}
      {info.grade === 'none' && <IconNone size={15} />}
      <span>{info.short}</span>
    </span>
  );
}

export default function Fallback() {
  const { status } = useContext(AuthContext);
  const scenes = getBoardScenes();
  const primaryCta = status === 'authed' ? '/works/new' : '/signup';

  return (
    <div className="board-fallback">
      <header className="board-hud board-hud-static">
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
          <span className="board-counter">Static view</span>
        </div>
      </header>

      <main className="board-fallback-main">
        <section className="board-fallback-hero">
          <p className="board-scene-kicker">Scene 1 · {scenes[0].name}</p>
          <h1>{scenes[0].heading}</h1>
          <p className="board-scene-body">{scenes[0].body}</p>

          <article className="board-original-card">
            <img src={BOARD_ORIGINAL.image} alt={BOARD_ORIGINAL.title} className="board-card-img" />
            <div className="board-card-meta">
              <div className="board-chip board-chip-seal">
                <Seal size={15} />
                <span>{BOARD_ORIGINAL.registeredLabel}</span>
              </div>
              <h2>{BOARD_ORIGINAL.title}</h2>
              <p className="board-sha">SHA-256 {BOARD_ORIGINAL.shaShort}</p>
            </div>
          </article>
        </section>

        <section className="board-fallback-section" aria-labelledby="board-spread-heading">
          <p className="board-scene-kicker">Scene 2 · {scenes[1].name}</p>
          <h2 id="board-spread-heading">{scenes[1].heading}</h2>
          <p className="board-scene-body">{scenes[1].body}</p>
        </section>

        <section className="board-fallback-section" aria-labelledby="board-threads-heading">
          <p className="board-scene-kicker">Scene 3 · {scenes[2].name}</p>
          <h2 id="board-threads-heading">{scenes[2].heading}</h2>
          <p className="board-scene-body">{scenes[2].body}</p>

          <BoardLegend variant="static" />

          <ul className="board-fallback-grid">
            {BOARD_CASES.map((item) => (
              <li key={item.id} className="board-case-card">
                <img src={item.image} alt={item.label} className="board-card-img" />
                <div className="board-case-body">
                  <GradeChip classification={item.classification} />
                  <h3>{item.label}</h3>
                  <p className="board-case-note">{item.note}</p>
                  {item.measurements ? (
                    <dl className="board-case-metrics">
                      <div>
                        <dt>matched points</dt>
                        <dd>{item.measurements.matched.toLocaleString('en-US')}</dd>
                      </div>
                      <div>
                        <dt>residual (px)</dt>
                        <dd>{item.measurements.residualPx.toFixed(1)}</dd>
                      </div>
                      <div>
                        <dt>changed fraction</dt>
                        <dd>{item.measurements.changedFrac.toFixed(1)}</dd>
                      </div>
                    </dl>
                  ) : (
                    <p className="board-case-empty">No alignment measurements</p>
                  )}
                </div>
              </li>
            ))}
          </ul>
        </section>

        <section className="board-fallback-section" aria-labelledby="board-zoom-heading">
          <p className="board-scene-kicker">Scene 4 · {scenes[3].name}</p>
          <h2 id="board-zoom-heading">{scenes[3].heading}</h2>
          <p className="board-scene-body">{scenes[3].body}</p>
        </section>

        <section className="board-fallback-section" aria-labelledby="board-limits-heading">
          <p className="board-scene-kicker">Scene 5 · {scenes[4].name}</p>
          <h2 id="board-limits-heading">{scenes[4].heading}</h2>
          <p className="board-scene-body">{scenes[4].body}</p>
          <div className="board-scene-actions">
            <Link to={primaryCta} className="btn btn-primary">
              Register your first work <IconArrowRight size={16} />
            </Link>
            <Link to="/" className="btn btn-ghost">
              Open the landing page
            </Link>
          </div>
        </section>
      </main>
    </div>
  );
}
