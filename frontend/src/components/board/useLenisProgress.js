import { useCallback, useEffect, useRef } from 'react';
import Lenis from 'lenis';

export const SCENE_RANGES = [
  { name: 'Hook', start: 0.0, end: 0.15, target: 0.05 },
  { name: 'The spread', start: 0.15, end: 0.4, target: 0.275 },
  { name: 'The threads', start: 0.4, end: 0.7, target: 0.55 },
  { name: 'Deep zoom', start: 0.7, end: 0.88, target: 0.79 },
  { name: 'Where it stops', start: 0.88, end: 1.0, target: 0.96 },
];

export function sceneIndexForProgress(p) {
  for (let i = SCENE_RANGES.length - 1; i >= 0; i -= 1) {
    if (p >= SCENE_RANGES[i].start) return i;
  }
  return 0;
}

export function useLenisProgress({ enabled, onSceneChange, onScroll }) {
  const progressRef = useRef(0);
  const sceneRef = useRef(0);
  const lenisRef = useRef(null);
  const onSceneChangeRef = useRef(onSceneChange);
  const onScrollRef = useRef(onScroll);

  useEffect(() => {
    onSceneChangeRef.current = onSceneChange;
    onScrollRef.current = onScroll;
  }, [onSceneChange, onScroll]);

  useEffect(() => {
    if (!enabled) return undefined;

    const lenis = new Lenis({
      duration: 1.15,
      smoothWheel: true,
    });
    lenisRef.current = lenis;

    const handleScroll = ({ progress }) => {
      const clamped = Math.max(0, Math.min(1, Number.isFinite(progress) ? progress : 0));
      progressRef.current = clamped;
      onScrollRef.current?.(clamped);
      const nextScene = sceneIndexForProgress(clamped);
      if (nextScene !== sceneRef.current) {
        sceneRef.current = nextScene;
        onSceneChangeRef.current?.(nextScene);
      }
    };

    lenis.on('scroll', handleScroll);

    let rafId = 0;
    const raf = (time) => {
      lenis.raf(time);
      rafId = requestAnimationFrame(raf);
    };
    rafId = requestAnimationFrame(raf);

    return () => {
      cancelAnimationFrame(rafId);
      lenis.off('scroll', handleScroll);
      lenis.destroy();
      lenisRef.current = null;
    };
  }, [enabled]);

  const scrollToProgress = useCallback((targetProgress) => {
    const maxScroll = Math.max(0, document.documentElement.scrollHeight - window.innerHeight);
    const y = Math.max(0, Math.min(1, targetProgress)) * maxScroll;
    if (lenisRef.current) {
      lenisRef.current.scrollTo(y);
    } else {
      window.scrollTo({ top: y, behavior: 'smooth' });
    }
  }, []);

  return { progressRef, scrollToProgress };
}
