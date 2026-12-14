import { useState, useRef, useEffect, useCallback } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useVoiceTrigger } from './useVoiceTrigger';
import { executeMarkAction, ACTION_LABELS } from './markActions';
import { API_BASE } from '../../api/client';
import './mark.css';

const SUGGESTIONS = ['How accurate is it?', 'What are the limits?', 'Evidence or lead?', 'Check a copy', 'Open the tutorial'];
const SOURCE_LABEL = { facts: 'From the measured results', model: 'Local model', app: null, fallback: null };
const readPref = (k, d) => { try { const v = localStorage.getItem(k); return v === null ? d : v === '1'; } catch { return d; } };
const writePref = (k, v) => { try { localStorage.setItem(k, v ? '1' : '0'); } catch { /* storage blocked */ } };

const Icon = {
  spark: <path d="M12 3l1.8 4.6L18.5 9l-4.7 1.6L12 15l-1.8-4.4L5.5 9l4.7-1.4z M18 15l.9 2.1L21 18l-2.1.9L18 21l-.9-2.1L15 18l2.1-.9z" />,
  mic: <><path d="M12 3a3 3 0 0 0-3 3v6a3 3 0 0 0 6 0V6a3 3 0 0 0-3-3z" /><path d="M19 11a7 7 0 0 1-14 0M12 18v3" /></>,
  send: <path d="M4 12l16-8-6 16-2-7z" />,
  close: <path d="M6 6l12 12M18 6L6 18" />,
  sound: <><path d="M4 10v4h4l5 4V6L8 10z" /><path d="M16.5 8.5a5 5 0 0 1 0 7" /></>,
  mute: <><path d="M4 10v4h4l5 4V6L8 10z" /><path d="M17 9l4 6M21 9l-4 6" /></>,
};
const Svg = ({ d, size = 18 }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{d}</svg>
);

export default function MarkOrb() {
  const navigate = useNavigate();
  const location = useLocation();
  const [open, setOpen] = useState(false);
  const [thinking, setThinking] = useState(false);
  const [input, setInput] = useState('');
  const [spotlight, setSpotlight] = useState(null);
  const [voiceReplies, setVoiceReplies] = useState(() => readPref('mark.voiceReplies', false));
  const [wakeEnabled, setWakeEnabled] = useState(() => readPref('mark.wake', false));
  const [messages, setMessages] = useState([{
    role: 'assistant',
    content: "Hi, I'm Mark. Ask me how accurate the checks are, what a result means, or tell me where to go. I answer from the project's measured results; open questions go to a small model running on this computer.",
  }]);
  const endRef = useRef(null);
  const inputRef = useRef(null);
  const speakRef = useRef(() => {});

  useEffect(() => { if (open) endRef.current?.scrollIntoView({ block: 'end' }); }, [messages, open, thinking]);
  // Wide screens make room for the open panel (CSS: body.mark-open) instead of letting it cover buttons; the round button
  // shrinks to its icon once the visitor knows what it is (the label returns on hover and focus).
  useEffect(() => {
    document.body.classList.toggle('mark-open', open);
    if (open) writePref('mark.known', true);
    return () => document.body.classList.remove('mark-open');
  }, [open]);
  const known = !open && readPref('mark.known', false); // read on each toggle of `open`, which is what re-renders this
  useEffect(() => {
    const onKey = (e) => { if (e.key === 'Escape') { setOpen(false); setSpotlight(null); } };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, []);

  const send = useCallback(async (text, { voice = false } = {}) => {
    const q = text?.trim();
    if (!q || thinking) return;
    setOpen(true);
    setInput('');
    setMessages((m) => [...m, { role: 'user', content: q }]);
    setThinking(true);
    let reply;
    try {
      const resp = await fetch(`${API_BASE}/api/mark/chat`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: q, current_path: location.pathname }),
      });
      if (!resp.ok) throw new Error(String(resp.status));
      const data = await resp.json();
      const note = executeMarkAction({ action: data.action, target: data.target, tech: data.tech, navigate, setSpotlight });
      reply = note
        ? { role: 'assistant', content: note, source: 'app' }
        : { role: 'assistant', content: data.reply, action: data.action, target: data.target, source: data.source };
    } catch {
      reply = { role: 'assistant', content: "I can't reach the server right now. You can still use the menu: Register, Check a copy, or the Tutorial on the home page.", source: 'fallback' };
    } finally {
      setThinking(false);
    }
    setMessages((m) => [...m, reply]);
    if (voice || voiceReplies) speakRef.current(reply.content);
  }, [thinking, location.pathname, navigate, voiceReplies]);

  const voiceApi = useVoiceTrigger({ onCommand: send, onWake: () => setOpen(true), wakeEnabled });
  const { supported, listening, speaking, interim, listenOnce, speak, stopSpeaking } = voiceApi;
  useEffect(() => { speakRef.current = speak; }, [speak]);

  const toggleVoice = () => { const v = !voiceReplies; setVoiceReplies(v); writePref('mark.voiceReplies', v); if (!v) stopSpeaking(); };
  const toggleWake = () => { const v = !wakeEnabled; setWakeEnabled(v); writePref('mark.wake', v); };
  const state = thinking ? 'thinking' : speaking ? 'speaking' : listening ? 'listening' : '';

  return (
    <>
      {spotlight && (
        <div className="mark-spot" style={{ top: spotlight.top, left: spotlight.left, width: spotlight.width, height: spotlight.height }}>
          <div className="mark-spot-tip" role="dialog" aria-label="Guided tour">
            <p>{spotlight.message}</p>
            <div>
              {spotlight.onNext && <button className="mark-spot-next" onClick={spotlight.onNext}>Next</button>}
              <button onClick={() => setSpotlight(null)}>{spotlight.onNext ? 'Skip' : 'Got it'}</button>
            </div>
          </div>
        </div>
      )}

      <div className="mark-root">
        {open && (
          <section className="mark-panel" aria-label="Mark assistant">
            <header className="mark-head">
              <span className={`mark-avatar ${state}`}><Svg d={Icon.spark} size={16} /></span>
              <div className="mark-title">
                <strong>Mark</strong>
                <small aria-live="polite">{thinking ? 'Thinking…' : listening ? (wakeEnabled ? 'Listening for “Hey Mark”' : 'Listening…') : speaking ? 'Speaking…' : 'Assistant · runs on this computer'}</small>
              </div>
              <button className="mark-icon" onClick={toggleVoice} aria-pressed={voiceReplies} title={voiceReplies ? 'Spoken replies on' : 'Spoken replies off (voice questions are still answered aloud)'}>
                <Svg d={voiceReplies ? Icon.sound : Icon.mute} />
              </button>
              <button className="mark-icon" onClick={() => { setOpen(false); stopSpeaking(); }} aria-label="Close Mark"><Svg d={Icon.close} /></button>
            </header>

            <div className="mark-log" aria-live="polite">
              {messages.map((m, i) => (
                <div key={i} className={`mark-msg ${m.role}`}>
                  <div className="mark-bubble">{m.content}</div>
                  {(SOURCE_LABEL[m.source] || (m.action && m.action !== 'NONE')) && (
                    <div className="mark-meta">
                      {m.action && m.action !== 'NONE' && <span className="mark-done">{ACTION_LABELS[m.action] || 'Done'}</span>}
                      {SOURCE_LABEL[m.source] && <span>{SOURCE_LABEL[m.source]}</span>}
                    </div>
                  )}
                </div>
              ))}
              {thinking && <div className="mark-msg assistant"><div className="mark-bubble mark-typing"><i /><i /><i /></div></div>}
              <div ref={endRef} />
            </div>

            <div className="mark-chips">
              {SUGGESTIONS.map((s) => <button key={s} onClick={() => send(s)} disabled={thinking}>{s}</button>)}
            </div>

            <form className="mark-input" onSubmit={(e) => { e.preventDefault(); send(input); }}>
              <input ref={inputRef} autoFocus value={input} onChange={(e) => setInput(e.target.value)} disabled={thinking}
                placeholder={listening && interim ? `“${interim}”` : 'Ask a question or say where to go'} aria-label="Message Mark" />
              {supported && (
                <button type="button" className={`mark-icon ${listening ? 'on' : ''}`} onClick={listenOnce} aria-pressed={listening}
                  title={listening ? 'Stop listening' : 'Speak one question'}>
                  <Svg d={Icon.mic} />
                </button>
              )}
              <button type="submit" className="mark-send" disabled={!input.trim() || thinking} aria-label="Send"><Svg d={Icon.send} /></button>
            </form>
            {supported && (
              <label className="mark-wake">
                <input type="checkbox" checked={wakeEnabled} onChange={toggleWake} />
                Listen for “Hey Mark” (uses the microphone while on)
              </label>
            )}
          </section>
        )}

        <button className={`mark-fab ${state} ${open ? 'open' : ''} ${known ? 'compact' : ''}`} onClick={() => setOpen((o) => !o)}
          aria-label={open ? 'Close Mark' : 'Ask Mark'} aria-expanded={open}>
          <Svg d={open ? Icon.close : Icon.spark} size={22} />
          {!open && <span className="mark-fab-label">Ask Mark</span>}
        </button>
      </div>
    </>
  );
}
