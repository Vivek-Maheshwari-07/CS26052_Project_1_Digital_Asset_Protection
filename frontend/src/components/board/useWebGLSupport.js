import { useEffect, useState } from 'react';

let cachedWebGLSupported = null;

function checkWebGL() {
  if (cachedWebGLSupported !== null) return cachedWebGLSupported;
  if (typeof window === 'undefined' || typeof document === 'undefined') {
    cachedWebGLSupported = false;
    return false;
  }
  let canvas = null;
  try {
    canvas = document.createElement('canvas');
    const gl =
      window.WebGLRenderingContext &&
      (canvas.getContext('webgl2') || canvas.getContext('webgl') || canvas.getContext('experimental-webgl'));
    cachedWebGLSupported = !!gl;
    if (gl) {
      gl.getExtension('WEBGL_lose_context')?.loseContext();
    }
  } catch {
    cachedWebGLSupported = false;
  } finally {
    canvas = null;
  }
  return cachedWebGLSupported;
}

function shouldUseFallback() {
  if (typeof window === 'undefined') return true;
  if (window.matchMedia?.('(prefers-reduced-motion: reduce)').matches) return true;
  if (window.matchMedia?.('(prefers-reduced-data: reduce)').matches) return true;
  if (!checkWebGL()) return true;
  if (window.innerWidth < 360) return true;
  const cores = navigator.hardwareConcurrency;
  if (typeof cores === 'number' && cores > 0 && cores <= 2) return true;
  const mem = navigator.deviceMemory;
  if (typeof mem === 'number' && mem > 0 && mem <= 2) return true;
  return false;
}

export function useWebGLSupport() {
  const [fallback, setFallback] = useState(() => shouldUseFallback());

  useEffect(() => {
    const mqMotion = window.matchMedia?.('(prefers-reduced-motion: reduce)');
    const mqData = window.matchMedia?.('(prefers-reduced-data: reduce)');
    const update = () => setFallback(shouldUseFallback());
    mqMotion?.addEventListener?.('change', update);
    mqData?.addEventListener?.('change', update);
    window.addEventListener('resize', update);
    return () => {
      mqMotion?.removeEventListener?.('change', update);
      mqData?.removeEventListener?.('change', update);
      window.removeEventListener('resize', update);
    };
  }, []);

  return { webglSupported: !fallback, useFallback: fallback };
}
