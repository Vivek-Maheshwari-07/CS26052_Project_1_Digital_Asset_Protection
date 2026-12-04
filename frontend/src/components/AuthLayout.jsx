import { Logo, IconShield, IconFingerprint, IconScan } from './Icons';

const FEATURES = [
  { icon: IconFingerprint, text: 'A dated record: hash-chained registry, Bitcoin-anchored timestamp' },
  { icon: IconScan, text: 'Copy checks that show their proof: overlay, heat-map, changed regions' },
  { icon: IconShield, text: 'Only your own works are searched; your images stay private' },
];

export default function AuthLayout({ children }) {
  return (
    <div className="auth-shell">
      <aside className="auth-showcase" aria-hidden="true">
        <div className="showcase-overlay">
          <div className="brand"><Logo /> <span>Provenance</span></div>
          <div className="showcase-copy">
            <h1>A dated record of your <em>original</em> work.</h1>
            <p>Register your work, keep a timestamped certificate, and check suspected copies against it. Every result comes with evidence you can inspect.</p>
            <ul>
              {FEATURES.map(({ icon: Ico, text }) => (
                <li key={text}><span><Ico size={16} /></span>{text}</li>
              ))}
            </ul>
          </div>
          <p className="showcase-note"><strong>What a result means.</strong> Evidence is shown only when aligned pixels agree. Everything else is a lead for a person to review.</p>
        </div>
      </aside>

      <main className="auth-main">
        <div className="brand auth-mobile-brand"><Logo /> <span>Provenance</span></div>
        <div className="auth-panel">{children}</div>
        <p className="auth-footnote">© {new Date().getFullYear()} Provenance · Digital Asset Registry</p>
      </main>
    </div>
  );
}
