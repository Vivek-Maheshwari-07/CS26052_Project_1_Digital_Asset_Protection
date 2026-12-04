import { useEffect, useRef, useState } from 'react';

const reduced = () => typeof window !== 'undefined' && window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;

/** Adds `is-in` to every `.reveal` element under `root` when it scrolls into view (once). Content is never left hidden:
 *  without IntersectionObserver, with reduced motion, or after 2.5 s, everything is shown. */
export function useReveal(rootRef) {
  useEffect(() => {
    const root = rootRef.current;
    if (!root) return undefined;
    const els = [...root.querySelectorAll('.reveal')];
    const showAll = () => els.forEach((el) => el.classList.add('is-in'));
    if (reduced() || typeof IntersectionObserver === 'undefined') { showAll(); return undefined; }
    root.classList.add('reveal-ready');
    const io = new IntersectionObserver((entries) => entries.forEach((e) => {
      if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); }
    }), { rootMargin: '0px 0px -8% 0px' });
    els.forEach((el) => io.observe(el));
    const safety = setTimeout(showAll, 2500);
    return () => { io.disconnect(); clearTimeout(safety); };
  }, [rootRef]);
}

/** A number that counts up once when it first becomes visible; shows the final value immediately for reduced motion. */
export function CountUp({ value, decimals = 0, duration = 900 }) {
  const ref = useRef(null);
  const [shown, setShown] = useState(reduced() ? value : 0);
  useEffect(() => {
    if (reduced() || typeof IntersectionObserver === 'undefined') { setShown(value); return undefined; }
    let raf;
    const io = new IntersectionObserver(([e]) => {
      if (!e.isIntersecting) return;
      io.disconnect();
      const t0 = performance.now();
      const tick = (now) => {
        const p = Math.min(1, (now - t0) / duration);
        setShown(value * (1 - Math.pow(1 - p, 3)));
        if (p < 1) raf = requestAnimationFrame(tick);
      };
      raf = requestAnimationFrame(tick);
    });
    if (ref.current) io.observe(ref.current);
    const safety = setTimeout(() => setShown(value), 3000);
    return () => { io.disconnect(); cancelAnimationFrame(raf); clearTimeout(safety); };
  }, [value, duration]);
  return <span ref={ref}>{Number(shown).toLocaleString('en-US', { minimumFractionDigits: decimals, maximumFractionDigits: decimals })}</span>;
}
