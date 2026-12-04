import { useContext, useEffect, useMemo, useRef, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { AuthContext } from '../AuthContext';
import { apiClient, mediaUrl } from '../api/client';
import { setPendingCheck } from '../lib/handoff';
import { IconArrowRight, IconScan } from './Icons';
import './FoolLab.css';

/* "Try to fool it": pick a registered work, attack it in the browser (crop, rotate, mirror, blur, colour, JPEG),
   then send the result through the real check. Edits happen on a canvas; nothing is uploaded until "Check". */
const BASE = { crop: 0, rotate: 0, mirror: false, blur: 0, bright: 100, sat: 100, hue: 0, quality: 92 };
const PRESETS = [
  ['WhatsApp forward', { ...BASE, crop: 8, quality: 35 }],
  ['Instagram filter', { ...BASE, bright: 112, sat: 150, hue: 12, quality: 75 }],
  ['Thief crop', { ...BASE, crop: 45, mirror: true, quality: 70 }],
  ['Everything', { crop: 30, rotate: 9, mirror: true, blur: 1.5, bright: 120, sat: 60, hue: 25, quality: 25 }],
];
const MAX = 1024;

function describe(e) {
  const out = [];
  if (e.crop) out.push(`cropped ${e.crop}%`);
  if (e.rotate) out.push(`rotated ${e.rotate}°`);
  if (e.mirror) out.push('mirrored');
  if (e.blur) out.push(`blur ${e.blur}px`);
  if (e.bright !== 100) out.push(`brightness ${e.bright}%`);
  if (e.sat !== 100) out.push(`saturation ${e.sat}%`);
  if (e.hue) out.push(`hue +${e.hue}°`);
  if (e.quality < 92) out.push(`JPEG q${e.quality}`);
  return out;
}

export default function FoolLab() {
  const { status, user, login } = useContext(AuthContext);
  const navigate = useNavigate();
  const member = status === 'authed' && !user?.is_guest;
  const [works, setWorks] = useState(null);
  const [boothOn, setBoothOn] = useState(false);
  const [pick, setPick] = useState(0);
  const [e, setE] = useState(BASE);
  const [out, setOut] = useState(null); // { url, blob, kb }
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState(null);
  const imgRef = useRef(null);
  const canvasRef = useRef(null);

  // Sources: a member attacks their own registered works; a visitor attacks the booth gallery.
  useEffect(() => {
    if (status === 'loading') return;
    let alive = true;
    const load = member
      ? apiClient('/api/works').then((ws) => ws.map((w) => ({ id: w.id, title: w.title, url: w.image_url })))
      : apiClient('/api/booth').then((b) => { if (alive) setBoothOn(!!b.enabled); return (b.gallery || []).map((w) => ({ id: w.id, title: w.title, url: w.image_url })); });
    load.then((ws) => alive && setWorks(ws.filter((w) => w.url).slice(0, 6))).catch(() => alive && setWorks([]));
    return () => { alive = false; };
  }, [status, member]);

  const src = works?.[pick] ? mediaUrl(works[pick].url) : null;

  // Load the chosen work.
  const [loaded, setLoaded] = useState(0);
  useEffect(() => {
    if (!src) return undefined;
    const img = new Image();
    if (new URL(src, window.location.href).origin !== window.location.origin) img.crossOrigin = 'anonymous';
    img.onload = () => { imgRef.current = img; setLoaded((n) => n + 1); };
    img.src = src;
    return () => { img.onload = null; };
  }, [src]);

  // Render the attack, then re-encode it as JPEG so compression damage is real and visible.
  useEffect(() => {
    const img = imgRef.current, cv = canvasRef.current;
    if (!img || !cv) return undefined;
    const t = setTimeout(() => {
      const k = 1 - e.crop / 100;
      const sw = img.naturalWidth * k, sh = img.naturalHeight * k;
      const sx = (img.naturalWidth - sw) / 2, sy = (img.naturalHeight - sh) / 2;
      const scale = Math.min(1, MAX / Math.max(sw, sh));
      const w = Math.round(sw * scale), h = Math.round(sh * scale);
      cv.width = w; cv.height = h;
      const ctx = cv.getContext('2d');
      ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, w, h);
      ctx.save();
      ctx.translate(w / 2, h / 2);
      ctx.rotate((e.rotate * Math.PI) / 180);
      if (e.mirror) ctx.scale(-1, 1);
      // Rotation would leave blank corners: zoom in just enough to fill the frame, like a real re-post.
      const a = Math.abs((e.rotate * Math.PI) / 180);
      const fill = e.rotate ? Math.cos(a) + Math.sin(a) * Math.max(w / h, h / w) : 1;
      ctx.scale(fill, fill);
      ctx.filter = `blur(${e.blur}px) brightness(${e.bright}%) saturate(${e.sat}%) hue-rotate(${e.hue}deg)`;
      ctx.drawImage(img, sx, sy, sw, sh, -w / 2, -h / 2, w, h);
      ctx.restore();
      cv.toBlob((blob) => {
        if (!blob) return;
        setOut((prev) => { if (prev) URL.revokeObjectURL(prev.url); return { url: URL.createObjectURL(blob), blob, kb: Math.round(blob.size / 1024) }; });
      }, 'image/jpeg', e.quality / 100);
    }, 120);
    return () => clearTimeout(t);
  }, [e, loaded]);

  const changes = useMemo(() => describe(e), [e]);
  const set = (k) => (ev) => setE((p) => ({ ...p, [k]: ev.target.type === 'checkbox' ? ev.target.checked : Number(ev.target.value) }));

  const check = async () => {
    if (!out) return;
    setErr(null); setBusy(true);
    try {
      const file = new File([out.blob], `attacked-${(works[pick].title || 'work').toLowerCase().replace(/[^a-z0-9]+/g, '-')}.jpg`, { type: 'image/jpeg' });
      setPendingCheck(file, changes.join(', ') || 'unchanged');
      if (status !== 'authed') {
        if (!boothOn) { navigate('/signup'); return; }
        const session = await apiClient('/api/booth/session', { method: 'POST' });
        login(session.access_token, session.user);
      }
      navigate('/check');
    } catch (x) {
      setErr(x.message); setBusy(false);
    }
  };

  if (works && works.length === 0) return null; // nothing registered to attack yet

  return (
    <section className="lp-sec fl" id="fool-lab" data-eyebrow="★ · Try to fool it">
      <div className="fl-intro">
        <h2 className="reveal">Edit a registered work. Then try to get it past us.</h2>
        <p className="sub reveal">Crop it, mirror it, recolour it, crush it with JPEG. Everything happens in your browser, then the real pipeline has to find the original.</p>
      </div>

      <div className="fl-grid">
        <div className="fl-stage">
          <div className="fl-frame">
            {out ? <img src={out.url} alt="Your edited copy" /> : <div className="fl-wait"><span className="spinner" /></div>}
            <span className="fl-badge">Your copy · {out ? `${out.kb} KB JPEG` : '…'}</span>
            <canvas ref={canvasRef} hidden />
          </div>
          <div className="fl-changes" aria-live="polite">
            {changes.length ? changes.map((c) => <span key={c}>{c}</span>) : <em>No edits yet: an untouched copy is the easy case.</em>}
          </div>
        </div>

        <div className="fl-panel">
          <div className="fl-label">1 · Pick a registered work</div>
          <div className="fl-works">
            {(works || [null, null]).map((w, n) => (
              <button key={w?.id || n} type="button" className={n === pick ? 'on' : ''} onClick={() => w && setPick(n)} disabled={!w} title={w?.title}>
                {w ? <img src={mediaUrl(w.url)} alt={w.title} /> : <span className="fl-skel" />}
              </button>
            ))}
          </div>

          <div className="fl-label">2 · Attack it <button type="button" className="fl-reset" onClick={() => setE(BASE)}>Reset</button></div>
          <div className="fl-presets">
            {PRESETS.map(([name, p]) => <button key={name} type="button" onClick={() => setE(p)}>{name}</button>)}
          </div>
          <div className="fl-controls">
            <label><span>Crop <b>{e.crop}%</b></span><input type="range" min="0" max="60" step="1" value={e.crop} onChange={set('crop')} /></label>
            <label><span>Rotate <b>{e.rotate}°</b></span><input type="range" min="-30" max="30" step="1" value={e.rotate} onChange={set('rotate')} /></label>
            <label><span>Blur <b>{e.blur}px</b></span><input type="range" min="0" max="6" step="0.5" value={e.blur} onChange={set('blur')} /></label>
            <label><span>Brightness <b>{e.bright}%</b></span><input type="range" min="50" max="160" step="1" value={e.bright} onChange={set('bright')} /></label>
            <label><span>Saturation <b>{e.sat}%</b></span><input type="range" min="0" max="220" step="1" value={e.sat} onChange={set('sat')} /></label>
            <label><span>Hue shift <b>{e.hue}°</b></span><input type="range" min="0" max="180" step="1" value={e.hue} onChange={set('hue')} /></label>
            <label><span>JPEG quality <b>{e.quality}</b></span><input type="range" min="10" max="92" step="1" value={e.quality} onChange={set('quality')} /></label>
            <label className="fl-toggle"><input type="checkbox" checked={e.mirror} onChange={set('mirror')} /><span>Mirror it</span></label>
          </div>

          <button type="button" className="lp-btn primary lg fl-go" onClick={check} disabled={!out || busy}>
            {busy ? <span className="spinner" /> : <><IconScan size={18} /> Check this copy <IconArrowRight size={18} /></>}
          </button>
          {err && <p className="fl-err">{err}</p>}
          {!member && !boothOn && works && <p className="fl-note">Sign up to run the check on your own works.</p>}
          {boothOn && <p className="fl-note">Want to edit it on your own phone? <Link to="/booth/screen">Open the QR code</Link> and scan it.</p>}
        </div>
      </div>
    </section>
  );
}
