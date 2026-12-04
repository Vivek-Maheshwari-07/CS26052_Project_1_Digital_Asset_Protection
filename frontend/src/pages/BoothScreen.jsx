import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { apiClient, mediaUrl } from '../api/client';
import { Logo, IconAlert } from '../components/Icons';

/** The laptop's big screen for the demo: the QR code a phone scans, the live scoreboard, the gallery to steal from. */
export default function BoothScreen() {
  const [booth, setBooth] = useState(null);
  const [link, setLink] = useState(null);
  const [score, setScore] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    apiClient('/api/booth').then(setBooth).catch((e) => setError(e.message));
  }, []);

  const enabled = Boolean(booth?.enabled);
  useEffect(() => {
    if (!enabled) return undefined;
    const port = window.location.port || (window.location.protocol === 'https:' ? 443 : 80);
    apiClient(`/api/booth/link?port=${port}`).then(setLink).catch((e) => setError(e.message));
    const load = () => apiClient('/api/booth/score').then(setScore).catch(() => {});
    load();
    const timer = setInterval(load, 3000);
    return () => clearInterval(timer);
  }, [enabled]);

  return (
    <main className="app-container booth bs page-enter">
      <Link to="/" className="brand booth-brand"><Logo /> <span>Provenance</span></Link>

      {error && <div className="alert alert-error"><IconAlert /> {error}</div>}
      {booth && !booth.enabled && (
        <div className="panel booth-off">
          <h1 className="page-title">Booth mode is off</h1>
          <p className="muted">Set <code>BOOTH_MODE=true</code> and <code>BOOTH_GALLERY_USERNAME</code> in <code>backend/.env</code>, then restart the backend.</p>
        </div>
      )}

      {booth?.enabled && (
        <div className="bs-grid">
          <aside className="panel bs-qr">
            {link ? (
              <>
                <img src={link.qr} alt={`QR code for ${link.url}`} />
                <span className="bs-url">{link.url}</span>
                <p className="muted small bs-hint">Scan with the phone camera. The phone must be on the same Wi-Fi or hotspot as this laptop.</p>
              </>
            ) : <span className="spinner" />}
          </aside>

          <section>
            {link && !link.reachable && (
              <div className="alert alert-error bs-warn"><IconAlert /> This laptop has no network address a phone can reach. Connect it to the same Wi-Fi or hotspot as the phone, then reload.</div>
            )}
            {!booth.ready && (
              <div className="alert alert-error bs-warn"><IconAlert /> The booth gallery isn't set up: the account in BOOTH_GALLERY_USERNAME doesn't exist yet.</div>
            )}
            <p className="eyebrow">Live challenge</p>
            <h1 className="page-title bs-title">Can you fool us?</h1>
            <p className="bs-lead">
              Scan the code, pick any work below, change it however you like on your own phone, and upload your copy. We find the original and show what changed.
            </p>
            {score && (
              <dl className="booth-score bs-score panel" aria-label="Scoreboard">
                <div><dt>Copies tried</dt><dd>{score.attempts}</dd></div>
                <div className="is-ok"><dt>Caught</dt><dd>{score.caught}</dd></div>
                <div className="is-bad"><dt>Fooled us</dt><dd>{score.fooled}</dd></div>
              </dl>
            )}
            {booth.gallery.length > 0 && (
              <>
                <h3 className="section-title">The gallery ({booth.gallery.length})</h3>
                <div className="booth-gallery bs-gallery">
                  {booth.gallery.map((w) => (
                    <figure key={w.id} className="panel">
                      {w.image_url && <img src={mediaUrl(w.image_url)} alt={w.title} />}
                      <figcaption><strong>{w.title}</strong></figcaption>
                    </figure>
                  ))}
                </div>
              </>
            )}
          </section>
        </div>
      )}
    </main>
  );
}
