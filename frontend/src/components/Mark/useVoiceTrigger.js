import { useState, useEffect, useRef, useCallback } from 'react';

/**
 * Voice for Mark, opt-in only.
 * - Nothing touches the microphone until the person presses the mic button or turns on "Hey Mark".
 * - Push to talk: one phrase is recognised and sent.
 * - "Hey Mark" (off by default): listens continuously for the wake word while the switch is on.
 * Speech recognition is the browser's own (Chrome sends the audio to its speech service); replies are spoken by the browser.
 */
const WAKE = /\b(hey|hi|ok|okay|hello)\s+(mark|marc|mac)\b/i;

const clean = (t) => (t || '').replace(/^[\s,.;:!?'"-]+/, '').replace(/[\s,.;:!?'"-]+$/, '').trim();

function chime() {
  try {
    const Ctx = window.AudioContext || window.webkitAudioContext;
    if (!Ctx) return;
    const ctx = new Ctx();
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.frequency.setValueAtTime(660, ctx.currentTime);
    osc.frequency.exponentialRampToValueAtTime(990, ctx.currentTime + 0.12);
    gain.gain.setValueAtTime(0.06, ctx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.2);
    osc.connect(gain); gain.connect(ctx.destination);
    osc.start(); osc.stop(ctx.currentTime + 0.2);
  } catch { /* audio blocked until a user gesture */ }
}

export function useVoiceTrigger({ onCommand, onWake, wakeEnabled }) {
  const Recognition = typeof window !== 'undefined' ? (window.SpeechRecognition || window.webkitSpeechRecognition) : null;
  const supported = Boolean(Recognition);
  const [listening, setListening] = useState(false);
  const [speaking, setSpeaking] = useState(false);
  const [interim, setInterim] = useState('');
  const recRef = useRef(null);
  const modeRef = useRef('off'); // 'off' | 'once' | 'wake'
  const cmdRef = useRef(onCommand);
  const wakeRef = useRef(onWake);
  useEffect(() => { cmdRef.current = onCommand; wakeRef.current = onWake; }, [onCommand, onWake]);

  const ensure = useCallback(() => {
    if (!supported) return null;
    if (recRef.current) return recRef.current;
    const rec = new Recognition();
    rec.lang = 'en-US';
    rec.interimResults = true;
    rec.onstart = () => setListening(true);
    rec.onerror = () => {};
    rec.onend = () => {
      setInterim('');
      if (modeRef.current === 'wake') { try { rec.start(); } catch { /* already running */ } return; }
      modeRef.current = 'off';
      setListening(false);
    };
    rec.onresult = (e) => {
      let text = '';
      let final = '';
      for (let i = e.resultIndex; i < e.results.length; i += 1) {
        text += e.results[i][0].transcript;
        if (e.results[i].isFinal) final += e.results[i][0].transcript;
      }
      setInterim(text);
      if (!final) return;
      if (modeRef.current === 'once') {
        const c = clean(final);
        if (c.length > 1) cmdRef.current?.(c, { voice: true });
        return;
      }
      if (modeRef.current === 'wake' && WAKE.test(final)) {
        chime();
        wakeRef.current?.();
        const c = clean(final.replace(WAKE, ''));
        if (c.length > 1) cmdRef.current?.(c, { voice: true });
      }
    };
    recRef.current = rec;
    return rec;
  }, [Recognition, supported]);

  const stop = useCallback(() => {
    modeRef.current = 'off';
    try { recRef.current?.stop(); } catch { /* not running */ }
    setListening(false);
  }, []);

  /** Push to talk: listen for one phrase, send it, stop. */
  const listenOnce = useCallback(() => {
    const rec = ensure();
    if (!rec) return;
    if (listening && modeRef.current === 'once') { stop(); return; }
    try { rec.stop(); } catch { /* idle */ }
    modeRef.current = 'once';
    rec.continuous = false;
    setTimeout(() => { try { rec.start(); } catch { /* starting */ } }, 120);
  }, [ensure, listening, stop]);

  // "Hey Mark" listens only while the switch is on
  useEffect(() => {
    if (!wakeEnabled) {
      if (modeRef.current === 'wake') stop();
      return undefined;
    }
    const rec = ensure();
    if (!rec) return undefined;
    modeRef.current = 'wake';
    rec.continuous = true;
    try { rec.start(); } catch { /* already running */ }
    return () => { if (modeRef.current === 'wake') stop(); };
  }, [wakeEnabled, ensure, stop]);

  useEffect(() => () => { modeRef.current = 'off'; try { recRef.current?.abort(); } catch { /* gone */ } window.speechSynthesis?.cancel(); }, []);

  const speak = useCallback((text) => {
    if (!window.speechSynthesis || !text) return;
    try {
      window.speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(text);
      u.rate = 1.03;
      const voices = window.speechSynthesis.getVoices();
      const v = voices.find((x) => x.lang.startsWith('en') && /natural|google|samantha|guy|david/i.test(x.name));
      if (v) u.voice = v;
      u.onstart = () => setSpeaking(true);
      u.onend = () => setSpeaking(false);
      u.onerror = () => setSpeaking(false);
      window.speechSynthesis.speak(u);
    } catch { setSpeaking(false); }
  }, []);

  const stopSpeaking = useCallback(() => { window.speechSynthesis?.cancel(); setSpeaking(false); }, []);

  return { supported, listening, speaking, interim, listenOnce, stop, speak, stopSpeaking };
}
