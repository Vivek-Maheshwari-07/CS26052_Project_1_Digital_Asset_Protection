import { useState, useEffect, useContext, useRef } from 'react';
import { Link } from 'react-router-dom';
import { AuthContext } from '../AuthContext';
import { TECH_SPECS } from '../data/digitalTwinData';
import TechModal from '../components/DigitalTwin/TechModal';
import CinematicFilm from '../components/DigitalTwin/CinematicFilm';
import { Logo, IconArrowRight } from '../components/Icons';
import '../components/DigitalTwin/tutorial.css';

// Mark's technology names -> keys of TECH_SPECS
const TECH_ALIAS = { openclip: 'clip', anchor: 'opentimestamps' };

const FLOWS = [
  {
    id: 'register', kicker: 'Flow 1', title: 'Register an original',
    stages: [
      ['Safe ingestion', 'Decode, rotate, strip transparency, size guard', ['pil']],
      ['Fingerprints', 'Six layers: file hash, pHash, two embeddings, SIFT, registry hash', ['phash', 'clip', 'dinov2', 'sift']],
      ['Hash chain', 'Each record is hashed together with the one before it', ['hash_chain']],
      ['Timestamp', 'The record hash is anchored in Bitcoin', ['opentimestamps']],
      ['Certificate', 'Two-page PDF with a QR code to the public record', []],
    ],
  },
  {
    id: 'check', kicker: 'Flow 2', title: 'Check a suspected copy',
    stages: [
      ['Normalise', 'Rotation, borders, transparency, size', ['pil']],
      ['Find', 'Your works that look like it, including inside collages', ['clip', 'dinov2']],
      ['Align', 'Is it a cropped, rotated or mirrored version?', ['sift', 'magsac']],
      ['Compare', 'Warp, correct tone, measure residual and leftover shift', ['dense_flow']],
      ['Grade and prove', 'Evidence only when aligned pixels agree; images for every claim', ['evidence', 'c2pa']],
    ],
  },
];

const STACK = [
  { group: 'Seeing and matching', note: 'Find the candidate original, then prove the derivation geometrically and pixel by pixel.',
    items: ['phash', 'clip', 'dinov2', 'sift', 'magsac', 'dense_flow'] },
  { group: 'Trust and provenance', note: 'Make every record tamper-evident, timestamped, and explainable to a third party.',
    items: ['hash_chain', 'opentimestamps', 'c2pa', 'evidence', 'pil'] },
  { group: 'Platform', note: 'What runs the app.',
    plain: [
      ['FastAPI on Python 3.13', 'The API, background jobs with live progress, signed expiring image links.'],
      ['MongoDB', 'Users, works, checks and jobs; the registry chain is stored as linked records.'],
      ['PyTorch (CPU) and OpenCV', 'Model inference and geometry on an ordinary laptop CPU, no GPU needed.'],
      ['React 19 and Vite', 'This interface, including the live pipeline view and the printable evidence report.'],
      ['Docker Compose and GitHub Actions', 'One-command start-up; tests and lint on every push.'],
    ] },
  { group: 'The assistant', note: 'Mark answers from the measured results; the model is optional.',
    plain: [
      ['Qwen 2.5 (1.5B) through Ollama', 'A small language model running on the same machine, only for open questions.'],
      ['Web Speech API', "The browser's own speech recognition and voice, used only when you ask."],
    ] },
];

export default function DigitalTwin() {
  const { status } = useContext(AuthContext);
  const [tech, setTech] = useState(null);
  const filmRef = useRef(null);
  const cta = status === 'authed' ? '/dashboard' : '/signup';

  // Mark can open an explanation ("explain SIFT") or point at the film ("show me the pixels")
  useEffect(() => {
    const onExplain = (e) => { const k = TECH_ALIAS[e.detail?.tech] || e.detail?.tech; if (TECH_SPECS[k]) setTech(k); };
    const onFilm = () => filmRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    window.addEventListener('mark:explain-tech', onExplain);
    window.addEventListener('mark:explode-pixels', onFilm);
    return () => { window.removeEventListener('mark:explain-tech', onExplain); window.removeEventListener('mark:explode-pixels', onFilm); };
  }, []);

  const Chip = ({ k }) => TECH_SPECS[k] ? (
    <button type="button" className="tu-chip" onClick={() => setTech(k)}>{TECH_SPECS[k].name.split(' (')[0]}</button>
  ) : null;

  return (
    <div className="tu-page">
      <header className="tu-nav">
        <Link to="/" className="tu-brand"><Logo size={26} /> <span>Provenance</span></Link>
        <span className="tu-crumb">Tutorial</span>
        <nav>
          <Link to="/" className="tu-link">Back to home</Link>
          <Link to={cta} className="lp-btn primary">Get started <IconArrowRight size={14} /></Link>
        </nav>
      </header>

      <main className="tu-main">
        <section className="tu-hero">
          <p className="tu-kicker">Tutorial</p>
          <h1>How a photo becomes evidence</h1>
          <p className="tu-lead">A 90-second film made from real pixels, real keypoints and real hashes from this project. Then the two flows, and the technology behind every step.</p>
        </section>

        <section className="tu-film" ref={filmRef} aria-label="Tutorial film">
          <CinematicFilm />
          <p className="tu-film-note">Click the picture or press space to pause. Chapters below the player jump to each step.</p>
        </section>

        <section className="tu-sec">
          <h2>The two flows</h2>
          <p className="tu-sub">Click any technology for the formula, how we use it, and the alternatives we tried.</p>
          {FLOWS.map((f) => (
            <div key={f.id} className="tu-flow">
              <div className="tu-flow-head"><span className="tu-tag">{f.kicker}</span><h3>{f.title}</h3></div>
              <ol className="tu-stages">
                {f.stages.map(([t, d, ks], i) => (
                  <li key={t} className="tu-stage">
                    <span className="tu-num">{i + 1}</span>
                    <strong>{t}</strong>
                    <span className="tu-desc">{d}</span>
                    {ks.length > 0 && <span className="tu-chips">{ks.map((k) => <Chip key={k} k={k} />)}</span>}
                  </li>
                ))}
              </ol>
            </div>
          ))}
        </section>

        <section className="tu-sec">
          <h2>The stack</h2>
          <p className="tu-sub">Every choice was measured against an alternative; the deep dives say which ones and how.</p>
          {STACK.map((g) => (
            <div key={g.group} className="tu-group">
              <div className="tu-group-head"><h3>{g.group}</h3><p>{g.note}</p></div>
              <div className="tu-grid">
                {(g.items || []).map((k) => {
                  const s = TECH_SPECS[k];
                  return (
                    <button key={k} type="button" className="tu-card" onClick={() => setTech(k)}>
                      <span className="tu-card-cat">{s.category}</span>
                      <strong>{s.name}</strong>
                      <span className="tu-card-role">{s.role}</span>
                      <span className="tu-card-why">{s.whyWeChoseIt?.[0]}</span>
                      <span className="tu-card-more">Deep dive <IconArrowRight size={13} /></span>
                    </button>
                  );
                })}
                {(g.plain || []).map(([n, d]) => (
                  <div key={n} className="tu-card plain"><strong>{n}</strong><span className="tu-card-role">{d}</span></div>
                ))}
              </div>
            </div>
          ))}
        </section>

        <section className="tu-sec tu-limits">
          <h2>Where it stops</h2>
          <ul>
            <li>Pixel agreement cannot tell a copy from a nearly identical frame taken moments apart; the evidence page shows capture times and says so.</li>
            <li>Heavy blur, print-and-scan, tiny crops and large AI edits come back as a lead for review, or not at all.</li>
            <li>A certificate proves when a file was registered, not who created it.</li>
          </ul>
          <Link to="/#results" className="tu-link strong">See the measured results <IconArrowRight size={14} /></Link>
        </section>

        <section className="tu-cta">
          <h2>Try it on your own work</h2>
          <Link to={cta} className="lp-btn lg">Get started <IconArrowRight size={18} /></Link>
        </section>
      </main>

      {tech && <TechModal techKey={tech} onClose={() => setTech(null)} />}
    </div>
  );
}
