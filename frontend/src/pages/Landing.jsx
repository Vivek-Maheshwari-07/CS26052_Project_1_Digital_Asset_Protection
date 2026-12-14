import { useContext, useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { AuthContext } from '../AuthContext';
import { Logo, IconArrowRight, IconShield, IconFingerprint, IconScan, IconHash, IconClock, IconQr } from '../components/Icons';
import results from '../data/results.json';
import ForensicScan from '../components/ForensicScan';
import Tour from '../components/Tour';
import FoolLab from '../components/FoolLab';
import HashVsPerceptual from '../components/HashVsPerceptual';
import { CountUp, useReveal } from '../lib/motion.jsx';
import '../features.css';

const int = (x) => Number(x).toLocaleString('en-US');
const pct = (x) => `${Math.round(x)}%`;

const STEPS = [
  ['Register', 'Upload your original. We fingerprint it six independent ways, chain it into a tamper-evident registry and timestamp it through OpenTimestamps (anchored in Bitcoin).'],
  ['Check', 'Found something suspicious? Upload it. We search only your own registered works, so nothing about your portfolio is shared.'],
  ['See the evidence', 'The image is aligned onto your original, compared pixel by pixel, and graded. You get an overlay, a difference heat-map and the changed regions.'],
  ['Verify it', 'Download a certificate with a QR code to a public page anyone can verify, including every fingerprint layer and the registry hash.'],
];

const CLAIMS = [
  ['ev', 'Evidence', 'Pixel evidence of copying', 'After alignment, the unchanged regions match pixel for pixel. This is the only grade we call evidence.'],
  ['ld', 'Lead', 'A related image, review needed', 'The images align but pixels differ: edited, re-rendered, or a second photo of the same scene. Never presented as proof.'],
  ['md', 'Metadata', 'What the file declares', 'Signed C2PA manifests and IPTC tags that declare AI generation are read and checked. Missing metadata is never read as real.'],
];

const TEAM = [
  ['Aayush Malhotra', '24CS051'],
  ['Vivek Maheshwari', '24CS050'],
  ['Manav Lathiya', '24CS048'],
];

export default function Landing() {
  const { status } = useContext(AuthContext);
  const authed = status === 'authed';
  const r = results;
  const cm = r.compare;
  const b = r.blind?.v2_0_0;
  const g = b?.groups;
  const siblings = r.negatives.by_relation?.sibling?.n;
  const rows = [
    ['Altered copies shown with evidence', cm.classic_strict.positives, cm.gate_evidence.positives],
    ['Same-template look-alikes called a copy', cm.classic_strict.siblings, cm.gate_evidence.siblings],
    ['Unrelated images called a copy', cm.classic_strict.unrelated, cm.gate_evidence.unrelated],
  ];
  const cta = authed ? '/dashboard' : '/signup';
  const rootRef = useRef(null);
  useReveal(rootRef);
  // Guided tour: the hero button, or ?tour=1; presenter mode (auto-advancing) with P or ?tour=present.
  const [tour, setTour] = useState(null);
  useEffect(() => {
    const q = new URLSearchParams(window.location.search).get('tour');
    if (q) setTimeout(() => setTour(q === 'present' ? 'present' : 'guide'), 2600);
    const key = (e) => {
      if (e.target.closest?.('input, textarea, select')) return;
      if ((e.key === 'p' || e.key === 'P') && !e.ctrlKey && !e.metaKey) setTour((t) => (t ? t : 'present'));
    };
    window.addEventListener('keydown', key);
    return () => window.removeEventListener('keydown', key);
  }, []);

  // Hero entrance waits for the brand intro to lift, so the two never play over each other.
  const [heroIn, setHeroIn] = useState(false);
  useEffect(() => {
    const go = () => setHeroIn(true);
    if (!document.querySelector('.splash')) { const r = requestAnimationFrame(go); return () => cancelAnimationFrame(r); }
    window.addEventListener('pv:splash-done', go, { once: true });
    const t = setTimeout(go, 4000);
    return () => { window.removeEventListener('pv:splash-done', go); clearTimeout(t); };
  }, []);

  // Pointer parallax: the instrument tilts toward the cursor and a soft light follows it across the grid.
  const heroRef = useRef(null), tiltRef = useRef(null), glowRef = useRef(null);
  useEffect(() => {
    const hero = heroRef.current;
    if (!hero || !window.matchMedia('(pointer: fine)').matches || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return undefined;
    let raf = 0, x = 0, y = 0, nx = 0, ny = 0;
    const paint = () => {
      raf = 0;
      if (tiltRef.current) tiltRef.current.style.transform = `perspective(1400px) rotateY(${nx * 5}deg) rotateX(${ny * -4}deg)`;
      if (glowRef.current) glowRef.current.style.transform = `translate3d(${x}px, ${y}px, 0)`;
    };
    const move = (e) => {
      const r = hero.getBoundingClientRect();
      x = e.clientX - r.left; y = e.clientY - r.top;
      nx = (x / r.width) * 2 - 1; ny = (y / r.height) * 2 - 1;
      hero.classList.add('is-pointing');
      if (!raf) raf = requestAnimationFrame(paint);
    };
    const leave = () => { nx = 0; ny = 0; hero.classList.remove('is-pointing'); if (!raf) raf = requestAnimationFrame(paint); };
    hero.addEventListener('pointermove', move);
    hero.addEventListener('pointerleave', leave);
    return () => { hero.removeEventListener('pointermove', move); hero.removeEventListener('pointerleave', leave); cancelAnimationFrame(raf); };
  }, []);

  return (
    <div className="lp" ref={rootRef}>
      <nav className="lp-nav">
        <div className="lp-nav-inner">
          <Link to="/" className="lp-brand"><Logo size={30} /> Provenance</Link>
          <div className="lp-links">
            <a href="#how" className="hide-sm">How it works</a>
            <a href="#claims" className="hide-sm">Evidence grades</a>
            <a href="#results" className="hide-sm">Results</a>
            <a href="#data" className="hide-sm hide-md">Test data</a>
            <Link to="/how-it-works" className="hide-sm hide-md">Tutorial</Link>
            <Link to="/board" className="hide-sm hide-md">See the board</Link>
            <a href="#about" className="hide-sm hide-md">About</a>
            <button type="button" className="lp-nav-tour hide-sm" onClick={() => setTour('guide')}>Tour</button>
            <Link to="/booth/screen" className="lp-nav-qr" title="Phone demo: scan a QR code"><IconQr size={17} /> <span>Phone demo</span></Link>
            {authed ? <Link to="/dashboard" className="lp-btn primary">Open dashboard</Link>
              : <><Link to="/login">Log in</Link><Link to="/signup" className="lp-btn primary">Get started</Link></>}
          </div>
        </div>
      </nav>

      <header className={`lp-hero ${heroIn ? 'hero-in' : 'hero-wait'}`} ref={heroRef}>
        <div className="lp-hero-glow" ref={glowRef} aria-hidden="true" />
        <div className="lp-hero-copy">
          <span className="lp-eyebrow h-rise" style={{ '--d': '0s' }}><i /> Forensic provenance for digital art and photography</span>
          <h1>
            <span className="hl-line">
              {['Prove', 'it’s', 'yours.'].map((w, n) => <span key={w} className="hl-mask"><span className="hl-word" style={{ '--d': `${0.12 + n * 0.09}s` }}>{w}</span></span>)}
            </span>{' '}
            <em><span className="hl-em">Even after it&rsquo;s edited.</span><span className="hl-beam" aria-hidden="true" /></em>
          </h1>
          <p className="lp-lead h-rise" style={{ '--d': '.95s' }}>
            Register your original work. When a cropped, filtered, recompressed or re-rendered copy turns up, we show how it lines up with yours, with evidence a person can check, not a black-box score.
          </p>
          <div className="lp-cta h-rise" style={{ '--d': '1.08s' }}>
            <Link to={cta} className="lp-btn primary lg lp-shine">Get started <IconArrowRight size={18} /></Link>
            <button type="button" className="lp-btn ghost lg lp-tour-btn" onClick={() => setTour('guide')}><span className="pulse" /> Take the tour</button>
            <Link to="/booth/screen" className="lp-qr-link"><IconQr size={18} /> Try it on your phone</Link>
            <Link to="/board" className="lp-qr-link">See it on a board</Link>
          </div>
          <ul className="lp-trust h-rise" style={{ '--d': '1.22s' }}>
            <li><IconHash size={15} /> Hash-chained registry</li>
            <li><IconClock size={15} /> Bitcoin timestamp</li>
            <li><IconScan size={15} /> Evidence you can inspect</li>
          </ul>
        </div>
        <div className="lp-hero-art">
          <div className="lp-hero-tilt" ref={tiltRef}>
            <ForensicScan />
          </div>
          <span className="hero-chip c1" style={{ '--d': '1.5s' }}><IconShield size={14} /> SHA-256 sealed</span>
          <span className="hero-chip c2" style={{ '--d': '1.7s' }}><IconClock size={14} /> Timestamped</span>
          <span className="hero-chip c3" style={{ '--d': '1.9s' }}><i /> Pixel evidence</span>
        </div>
      </header>

      {g && (
        <>
          <section className="lp-strip" aria-label="Headline numbers from the sealed test">
            <div className="reveal"><strong><CountUp value={g.platform.evidence} /> of {g.platform.n}</strong><span>real Facebook and WhatsApp copies shown as pixel evidence</span></div>
            <div className="reveal"><strong>{b.unrelated_2000.false_claims} of <CountUp value={b.unrelated_2000.n} /></strong><span>unrelated photographs wrongly claimed</span></div>
            <div className="reveal"><strong><CountUp value={g.same_scene.false_evidence} /> of {g.same_scene.n}</strong><span>same-scene photographs wrongly shown as evidence (a stated limit)</span></div>
            <div className="reveal"><strong><CountUp value={b.median_seconds} decimals={1} /> s</strong><span>median check time on a laptop CPU</span></div>
          </section>
          <p className="lp-strip-note">Sealed test: {int(Object.values(g).reduce((a, x) => a + x.n, 0))} checks on photographs never used to build or tune the system, run once.</p>
        </>
      )}

      <HashVsPerceptual />

      <FoolLab />

      <section className="lp-sec" id="how" data-eyebrow="01 · The process">
        <h2 className="reveal">From upload to evidence in four steps</h2>
        <p className="sub reveal">Built for independent illustrators and photographers who want a dated record of their originals and a way to review suspected copies.</p>
        <div className="lp-steps">
          {STEPS.map(([t, d], i) => (
            <div key={t} className="lp-card reveal"><div className="num">{i + 1}</div><h3>{t}</h3><p>{d}</p></div>
          ))}
        </div>
        <div className="lp-tutorial reveal">
          <div>
            <h3>New here? Watch the 90-second tutorial</h3>
            <p>A short film of the pipeline, then a guided tour of registration, a cropped copy, a locally edited copy and the limits, with plain-English notes on each step. The values on its cards are examples.</p>
          </div>
          <Link to="/how-it-works" className="lp-btn ghost">Open the tutorial <IconArrowRight size={16} /></Link>
        </div>
      </section>

      <section className="lp-sec lp-band" id="claims" data-eyebrow="02 · The grades">
        <h2 className="reveal">We call it evidence only when the pixels agree</h2>
        <p className="sub reveal">Every result carries a grade. A dispute should never rest on a guess, so the system separates pixel evidence from what only deserves a look.</p>
        <div className="lp-claims">
          {CLAIMS.map(([cls, tag, t, d]) => (
            <div key={t} className={`lp-card reveal ${cls}`}><span className={`lp-tag ${cls}`}>{tag}</span><h3>{t}</h3><p>{d}</p></div>
          ))}
        </div>
      </section>

      <section className="lp-sec" id="results" data-eyebrow="03 · The results">
        <div className="lp-two">
          <div>
            <h2 className="reveal">More evidence, fewer false alarms</h2>
            <p className="sub reveal">
              Development test set, compared with fingerprint scores alone (perceptual hash + CLIP) on identical images. The classic score at its strict
              threshold calls {pct(cm.classic_strict.siblings)} of the {siblings ?? 20} same-template look-alikes a copy; the gate shows evidence for none of the {r.negatives.n} negatives.
            </p>
            <Link to={cta} className="lp-btn primary">Try it on your own work <IconArrowRight size={16} /></Link>
          </div>
          <div className="lp-bars reveal">
            {rows.map(([label, classic, gate]) => (
              <div key={label}>
                <div className="lp-bar-row"><span>{label}</span><span className="lp-bar-track"><span className="lp-bar-fill dim" style={{ width: `${Math.max(1, classic)}%`, display: 'block' }} /></span><b>{pct(classic)}</b></div>
                <div className="lp-bar-row"><span className="gate-label">… with the gate</span><span className="lp-bar-track"><span className="lp-bar-fill" style={{ width: `${Math.max(1, gate)}%`, display: 'block' }} /></span><b>{pct(gate)}</b></div>
              </div>
            ))}
            <small style={{ color: 'var(--muted)' }}>Grey: classic score at its strict threshold. Blue: evidence-grade claims from the verification gate. Development data; the sealed test above is the unbiased check.</small>
          </div>
        </div>
        {g && (
          <div className="lp-limits reveal">
            <strong>Limits, stated:</strong>
            <ul>
              <li>Pixel agreement cannot tell a copy from a nearly identical frame taken moments apart ({g.same_scene.false_evidence} of {g.same_scene.n} same-scene photographs in the sealed test); the evidence page shows capture times and says so.</li>
              <li>Collages: the original was found in {g.collage.found} of {g.collage.n} checks; some heavy edits come back only as a lead for review, or not at all.</li>
            </ul>
          </div>
        )}
      </section>

      <section className="lp-sec lp-band" id="data" data-eyebrow="04 · The test data">
        <h2 className="reveal">Tested on varied data</h2>
        <p className="sub reveal">Our own dataset of illustrations, flat art, transparent sprites, phone portraits, night shots and documents, plus public phone-photo, print-and-scan and AI-edit sets, with real WhatsApp and Facebook round-trips.</p>
        <div className="lp-data">
          {[[100, 'original works'], [1200, 'scripted edits: crops to 10%, rotations, JPEG q10, blur, screenshots'], [41, 'real WhatsApp round-trips'],
            [75, 'AI edits (light, medium, heavy)'], [70, 'look-alikes and unrelated images that must not be flagged'], [613, 'other distinct works in the registry']].map(([n, l]) => (
            <div key={l} className="lp-card reveal"><strong>{int(n)}</strong><span>{l}</span></div>
          ))}
        </div>
      </section>

      <section className="lp-sec" data-eyebrow="05 · The people">
        <h2 className="reveal">Who it is for</h2>
        <div className="lp-purpose" style={{ marginTop: '1.4rem' }}>
          {[[IconFingerprint, 'Independent creators', 'Register originals, check suspected copies, and keep a certificate that records when you registered.'],
            [IconScan, 'Rights reviewers', 'Open a flagged image and see how closely it matches a registered work, with the evidence laid out.'],
            [IconShield, 'Researchers', 'A measured comparison of classic hashing, embeddings and geometric verification on our own test data.']].map(([Ico, t, d]) => (
            <div key={t} className="lp-card reveal"><Ico size={22} /><h3 style={{ marginTop: '.8rem' }}>{t}</h3><p>{d}</p></div>
          ))}
        </div>
      </section>

      <section className="lp-sec lp-band" id="about" data-eyebrow="06 · The project">
        <h2 className="reveal">About</h2>
        <p className="sub reveal">Provenance is a student project that explores how far a registered original and a pixel-level comparison can go towards evidence of copying, and says plainly where they stop. A certificate proves when a work was registered, not who made it.</p>
        <div className="lp-team">
          {TEAM.map(([n, id]) => <div key={n} className="lp-card reveal"><strong>{n}</strong><span>{id}</span></div>)}
        </div>
        <p className="sub" style={{ marginTop: '1.2rem', marginBottom: 0 }}>Mentor: Prof. Pinal M. Hansora.</p>
      </section>

      <div className="lp-final">
        <div>
          <h2 className="reveal">Register your first work and see how a check works</h2>
          <Link to={cta} className="lp-btn lg">Get started <IconArrowRight size={18} /></Link>
        </div>
      </div>
      <Tour open={!!tour} presenter={tour === 'present'} onClose={() => setTour(null)} />
      <p className="lp-foot">Student project demo. Figures come from our own test data and are listed with their limits above.</p>
    </div>
  );
}
