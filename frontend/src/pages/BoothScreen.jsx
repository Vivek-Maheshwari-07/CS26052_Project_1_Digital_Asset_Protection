import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { apiClient, mediaUrl } from '../api/client';
import { Logo, IconAlert, IconArrowLeft, IconCopy, IconCheck } from '../components/Icons';
import './BoothScreen.css';

/** The laptop's big screen for the demo (projector-friendly): the QR code a phone scans,
    the live scoreboard and the gallery visitors try to copy. */
export default function BoothScreen() {
  const [booth, setBooth] = useState(null);
  const [link, setLink] = useState(null);
  const [score, setScore] = useState(null);
  const [error, setError] = useState(null);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    apiClient('/api/booth').then(setBooth).catch((e) => setError(e.message));
  }, []);

  const enabled = Boolean(booth?.enabled);
  useEffect(() => {
    if (!enabled) return undefined;
    const port = window.location.port || (window.location.protocol === 'https:' ? 443 : 80);
    // Re-read the link now and then: if the laptop changes Wi-Fi, the QR code follows its new address
    // instead of keeping the old one on screen (a phone scanning a stale code can't connect).
    const loadLink = () => apiClient(`/api/booth/link?port=${port}`)
      .then((next) => { setLink((prev) => (prev && prev.url === next.url && prev.reachable === next.reachable ? prev : next)); setError(null); })
      .catch((e) => setError(e.message));
    const load = () => apiClient('/api/booth/score').then(setScore).catch(() => {});
    loadLink();
    load();
    const timer = setInterval(load, 3000);
    const linkTimer = setInterval(loadLink, 10000);
    return () => { clearInterval(timer); clearInterval(linkTimer); };
  }, [enabled]);

  const copy = async () => {
    try { await navigator.clipboard.writeText(link.url); setCopied(true); setTimeout(() => setCopied(false), 1600); } catch { /* clipboard blocked */ }
  };
  const fullscreen = () => {
    if (document.fullscreenElement) document.exitFullscreen?.();
    else document.documentElement.requestFullscreen?.().catch(() => {});
  };

  const rate = score && score.attempts ? Math.round((score.caught / score.attempts) * 100) : null;
  const gallery = booth?.gallery || [];

  return (
    <main className="bsx">
      <div className="bsx-bg" aria-hidden="true"><i className="o1" /><i className="o2" /></div>

      <header className="bsx-top">
        <Link to="/" className="bsx-brand"><Logo size={30} /> <span>Provenance</span></Link>
        {enabled && <span className="bsx-live"><i /> Live booth</span>}
        <span className="bsx-spacer" />
        <button type="button" className="bsx-ghost" onClick={fullscreen}>Full screen</button>
        <Link to="/" className="bsx-ghost"><IconArrowLeft size={15} /> Back to site</Link>
      </header>

      {error && <div className="bsx-alert"><IconAlert /> {error}</div>}

      {booth && !booth.enabled && (
        <section className="bsx-off">
          <h1>Booth mode is off</h1>
          <p>Set <code>BOOTH_MODE=true</code> and <code>BOOTH_GALLERY_USERNAME</code> in <code>backend/.env</code>, then restart the backend.</p>
        </section>
      )}

      {enabled && (
        <div className="bsx-grid">
          <aside className="bsx-scan">
            <div className="bsx-qr">
              {link ? <img src={link.qr} alt={`QR code for ${link.url}`} /> : <span className="spinner" />}
              <span className="vf tl" /><span className="vf tr" /><span className="vf bl" /><span className="vf br" />
              {link && <span className="bsx-qr-beam" aria-hidden="true" />}
            </div>
            <p className="bsx-scan-cap">Point your phone camera here</p>
            {link && (
              <button type="button" className="bsx-url" onClick={copy} title="Copy the link">
                <span>{link.url.replace(/^https?:\/\//, '')}</span>
                {copied ? <IconCheck size={16} /> : <IconCopy size={16} />}
              </button>
            )}
            <ol className="bsx-steps">
              <li><b>1</b><span><strong>Scan</strong> the code. Same Wi-Fi or hotspot as this laptop.</span></li>
              <li><b>2</b><span><strong>Edit</strong> any work from the gallery: crop, filter, screenshot, anything.</span></li>
              <li><b>3</b><span><strong>Upload</strong> your copy. We try to find the original.</span></li>
            </ol>
          </aside>

          <section className="bsx-main">
            {link && !link.reachable && (
              <div className="bsx-alert"><IconAlert /> This laptop has no network address a phone can reach. Connect it to the same Wi-Fi or hotspot as the phone, then reload.</div>
            )}
            {!booth.ready && (
              <div className="bsx-alert"><IconAlert /> The booth gallery isn&rsquo;t set up: the account in BOOTH_GALLERY_USERNAME doesn&rsquo;t exist yet.</div>
            )}
            <p className="bsx-eyebrow">Live challenge</p>
            <h1 className="bsx-title">Can you <em>fool us?</em></h1>
            <p className="bsx-lead">Take any work from the gallery, change it however you like on your own phone, and upload your copy. We find the original and show exactly what changed.</p>

            <dl className="bsx-score" aria-label="Scoreboard" aria-live="polite">
              <div><dt>Copies tried</dt><dd key={`a${score?.attempts}`}>{score ? score.attempts : '–'}</dd></div>
              <div className="ok"><dt>Caught</dt><dd key={`c${score?.caught}`}>{score ? score.caught : '–'}</dd></div>
              <div className="bad"><dt>Fooled us</dt><dd key={`f${score?.fooled}`}>{score ? score.fooled : '–'}</dd></div>
            </dl>
            <div className="bsx-rate">
              <span>Catch rate</span>
              <div className="bsx-rate-track"><i style={{ transform: `scaleX(${rate == null ? 0 : rate / 100})` }} /></div>
              <b>{rate == null ? 'no attempts yet' : `${rate}%`}</b>
            </div>
            {gallery.length > 0 && (
              <section className="bsx-gallery" aria-label={`The gallery, ${gallery.length} works`}>
                <p className="bsx-eyebrow">The gallery · {gallery.length} works to copy</p>
                <div className="bsx-marquee">
                  <div className={`bsx-track ${gallery.length > 5 ? 'is-moving' : ''}`}>
                    {[...gallery, ...(gallery.length > 5 ? gallery : [])].map((w, n) => (
                      <figure key={`${w.id}-${n}`} aria-hidden={n >= gallery.length}>
                        {w.image_url && <img src={mediaUrl(w.image_url)} alt={n < gallery.length ? w.title : ''} />}
                        <figcaption>{w.title}</figcaption>
                      </figure>
                    ))}
                  </div>
                </div>
              </section>
            )}
          </section>
        </div>
      )}

    </main>
  );
}
