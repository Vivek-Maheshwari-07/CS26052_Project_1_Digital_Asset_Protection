import { Link } from 'react-router-dom';
import { Logo, IconShield, IconFingerprint, IconScan, IconArrowLeft, IconCheck } from './Icons';
import catOrig from '../assets/cat-orig.png';
import './AuthLayout.css';

const FEATURES = [
  { icon: IconFingerprint, text: 'Hash-chained registry with a Bitcoin-anchored timestamp' },
  { icon: IconScan, text: 'Copy checks that show their proof: overlay, heat-map, changed regions' },
  { icon: IconShield, text: 'Only your own works are searched; your images stay private' },
];

/* Split auth screen: a deep cobalt showcase with a sample certificate on the left, the form on the right. */
export default function AuthLayout({ children }) {
  return (
    <div className="auth-shell">
      <aside className="auth-showcase">
        <div className="as-grid" aria-hidden="true" />
        <div className="as-orb a" aria-hidden="true" />
        <div className="as-orb b" aria-hidden="true" />
        <div className="showcase-overlay">
          <Link to="/" className="brand as-brand"><Logo /> <span>Provenance</span></Link>

          <div className="showcase-copy">
            <h1>A dated record of your <em>original</em> work.</h1>
            <p>Register once. When an edited copy turns up, check it and get evidence a person can inspect, not a black-box score.</p>
          </div>

          <figure className="as-cert" aria-label="Sample certificate of registration">
            <div className="as-cert-head">
              <Logo size={22} />
              <span>Certificate of registration</span>
              <em>Sample</em>
            </div>
            <div className="as-cert-body">
              <div className="as-cert-img"><img src={catOrig} alt="" /><i className="as-beam" aria-hidden="true" /></div>
              <dl>
                <div><dt>Case</dt><dd className="mono">PRV-51D0-422B</dd></div>
                <div><dt>Registered</dt><dd>4 Dec 2026 · 23:08</dd></div>
                <div><dt>SHA-256</dt><dd className="mono as-hash">b4060bac<span>e19f…</span></dd></div>
                <div><dt>Timestamp</dt><dd>OpenTimestamps · submitted</dd></div>
              </dl>
            </div>
            <div className="as-cert-foot">
              <span className="as-ok"><IconCheck size={13} /> Pixel evidence</span>
              <span>shown only when aligned pixels agree</span>
            </div>
          </figure>

          <ul className="as-features">
            {FEATURES.map(({ icon: Ico, text }, i) => (
              <li key={text} style={{ '--i': i }}><span><Ico size={16} /></span>{text}</li>
            ))}
          </ul>
        </div>
      </aside>

      <main className="auth-main">
        <div className="auth-top">
          <Link to="/" className="brand auth-mobile-brand"><Logo /> <span>Provenance</span></Link>
          <Link to="/" className="auth-back"><IconArrowLeft size={15} /> Back to home</Link>
        </div>
        <div className="auth-panel">{children}</div>
        <p className="auth-footnote">© {new Date().getFullYear()} Provenance · Digital Asset Registry</p>
      </main>
    </div>
  );
}
