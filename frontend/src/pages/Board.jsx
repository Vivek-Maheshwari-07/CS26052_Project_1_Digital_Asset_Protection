import { lazy, Suspense, useCallback, useEffect, useRef, useState } from 'react';
import BoardHud from '../components/board/BoardHud';
import CardLabels from '../components/board/CardLabels';
import { gradeDisplay } from '../components/board/boardLayout';
import CasePanel from '../components/board/CasePanel';
import Fallback from '../components/board/Fallback';
import SceneText from '../components/board/SceneText';
import { useLenisProgress } from '../components/board/useLenisProgress';
import { useWebGLSupport } from '../components/board/useWebGLSupport';
import { BOARD_CASES } from '../data/boardCases';
import './Board.css';

const BoardScene = lazy(() => import('../components/board/BoardScene'));

export default function Board() {
  const { useFallback } = useWebGLSupport();
  const [sceneIndex, setSceneIndex] = useState(0);
  const [loadPct, setLoadPct] = useState(0);
  const [firstFrame, setFirstFrame] = useState(false);
  const [timedOut, setTimedOut] = useState(false);
  const [focusedId, setFocusedId] = useState(null);
  const [hoveredId, setHoveredId] = useState(null);
  const [announcement, setAnnouncement] = useState('');
  const [isMobile, setIsMobile] = useState(
    () => typeof window !== 'undefined' && window.matchMedia?.('(max-width: 767px)').matches
  );

  const invalidateRef = useRef(null);
  const labelRefs = useRef({});
  const cardBtnRefs = useRef({});
  const lastFocusedIdRef = useRef(null);
  const pageRef = useRef(null);
  const hudRef = useRef(null);
  const hudHeightRef = useRef(0);
  const sheetHeightRef = useRef(0);
  const textBottomRef = useRef(0);

  const handleScroll = useCallback(() => {
    if (!document.hidden) {
      invalidateRef.current?.();
    }
  }, []);

  const { progressRef, scrollToProgress } = useLenisProgress({
    enabled: !useFallback,
    onSceneChange: setSceneIndex,
    onScroll: handleScroll,
  });

  useEffect(() => {
    const pageEl = pageRef.current;
    const hudEl = hudRef.current;
    if (!pageEl || !hudEl || typeof ResizeObserver === 'undefined') return undefined;
    const sync = () => {
      const h = Math.ceil(hudEl.getBoundingClientRect().height);
      hudHeightRef.current = h;
      pageEl.style.setProperty('--board-hud-h', `${h}px`);
    };
    sync();
    const ro = new ResizeObserver(sync);
    ro.observe(hudEl);
    return () => ro.disconnect();
  }, [useFallback]);

  useEffect(() => {
    const onVis = () => {
      if (!document.hidden) invalidateRef.current?.();
    };
    document.addEventListener('visibilitychange', onVis);
    return () => document.removeEventListener('visibilitychange', onVis);
  }, []);

  const registerLabelRef = useCallback((id, el) => {
    if (el) labelRefs.current[id] = el;
    else delete labelRefs.current[id];
  }, []);

  const selectCard = useCallback((id) => {
    setFocusedId(id);
    if (id) {
      lastFocusedIdRef.current = id;
      const item = BOARD_CASES.find((c) => c.id === id);
      if (item) {
        const info = gradeDisplay(item.classification);
        setAnnouncement(`${item.label}: ${info.short}`);
      }
    } else {
      setAnnouncement('');
    }
    invalidateRef.current?.();
  }, []);

  const closePanel = useCallback(() => {
    const prevId = lastFocusedIdRef.current;
    setFocusedId(null);
    setAnnouncement('');
    invalidateRef.current?.();
    if (prevId) {
      requestAnimationFrame(() => {
        cardBtnRefs.current[prevId]?.focus();
      });
    }
  }, []);

  const stepCard = useCallback(
    (delta) => {
      if (!focusedId) return;
      const idx = BOARD_CASES.findIndex((c) => c.id === focusedId);
      if (idx < 0) return;
      const nextIdx = (idx + delta + BOARD_CASES.length) % BOARD_CASES.length;
      selectCard(BOARD_CASES[nextIdx].id);
    },
    [focusedId, selectCard]
  );

  useEffect(() => {
    if (!focusedId) return undefined;
    const onKeyDown = (e) => {
      if (e.key === 'Escape') {
        e.preventDefault();
        closePanel();
      } else if (e.key === 'ArrowRight') {
        e.preventDefault();
        stepCard(1);
      } else if (e.key === 'ArrowLeft') {
        e.preventDefault();
        stepCard(-1);
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [focusedId, closePanel, stepCard]);

  useEffect(() => {
    const mq = window.matchMedia?.('(max-width: 767px)');
    if (!mq) return undefined;
    const onChange = () => setIsMobile(mq.matches);
    onChange();
    mq.addEventListener?.('change', onChange);
    return () => mq.removeEventListener?.('change', onChange);
  }, []);

  const handleTextBottom = useCallback((bottom) => {
    textBottomRef.current = bottom;
    invalidateRef.current?.();
  }, []);

  const handleSheetHeight = useCallback((h) => {
    sheetHeightRef.current = h;
    pageRef.current?.style.setProperty('--board-sheet-h', `${h}px`);
    invalidateRef.current?.();
  }, []);

  const handleLoadProgress = useCallback((pct) => {
    setLoadPct(pct);
  }, []);

  const handleFirstFrame = useCallback(() => {
    setFirstFrame(true);
  }, []);

  useEffect(() => {
    if (useFallback) return undefined;
    const timer = setTimeout(() => setTimedOut(true), 4000);
    return () => clearTimeout(timer);
  }, [useFallback]);

  if (useFallback) {
    return <Fallback />;
  }

  const ready = timedOut || (loadPct >= 100 && firstFrame);
  const focusedItem = focusedId ? BOARD_CASES.find((c) => c.id === focusedId) : null;

  return (
    <div ref={pageRef} className="board-page">
      <div className={`board-loader ${ready ? 'is-done' : ''}`} aria-hidden={ready}>
        <div className="board-loader-box">
          <p className="board-loader-text">Pinning the copies · {loadPct}%</p>
          <div className="board-loader-bar">
            <span style={{ transform: `scaleX(${Math.max(0.05, loadPct / 100)})` }} />
          </div>
        </div>
      </div>

      <div className="board-stage">
        <Suspense fallback={null}>
          <BoardScene
            progressRef={progressRef}
            focusedId={focusedId}
            labelRefs={labelRefs}
            onSelectCard={selectCard}
            onHoverCard={setHoveredId}
            onLoadProgress={handleLoadProgress}
            onFirstFrame={handleFirstFrame}
            invalidateRef={invalidateRef}
            hudHeightRef={hudHeightRef}
            sheetHeightRef={sheetHeightRef}
            textBottomRef={textBottomRef}
          />
        </Suspense>

        <CardLabels
          registerLabelRef={registerLabelRef}
          hoveredId={hoveredId}
          focusedId={focusedId}
        />

        <BoardHud hudRef={hudRef} sceneIndex={sceneIndex} onNext={scrollToProgress} />

        <ul className="board-sr-cards" aria-label="Inspectable copies on the board">
          {BOARD_CASES.map((item) => {
            const info = gradeDisplay(item.classification);
            return (
              <li key={item.id}>
                <button
                  ref={(el) => {
                    if (el) cardBtnRefs.current[item.id] = el;
                  }}
                  type="button"
                  className="board-sr-card-btn"
                  onClick={() => selectCard(item.id)}
                >
                  {item.label} — {info.short}
                </button>
              </li>
            );
          })}
        </ul>

        <div className="board-sr-live" aria-live="polite" aria-atomic="true">
          {announcement}
        </div>

        <SceneText
          sceneIndex={sceneIndex}
          hideForPanel={isMobile && Boolean(focusedItem)}
          onTextBottomChange={handleTextBottom}
        />
        <CasePanel item={focusedItem} onClose={closePanel} onStep={stepCard} onHeightChange={handleSheetHeight} />
      </div>

      <div className="board-scroll-track" aria-hidden="true" />
    </div>
  );
}
