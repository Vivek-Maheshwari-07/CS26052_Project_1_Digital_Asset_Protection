import { useContext, useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { AuthContext } from '../AuthContext';
import { apiClient, mediaUrl } from '../api/client';
import Dropzone from '../components/Dropzone';
import { IconScan, IconAlert, IconArrowRight, IconShield, IconCheck, IconArrowLeft } from '../components/Icons';
import { verdictMeta, gateMeta, outcomeMeta, claimsOf, claimsByWork, formatDate, relativeTime } from '../lib/format';
import PipelineLive from '../components/PipelineLive';
import Seal from '../components/Seal';
import BoothLabel from '../components/BoothLabel';
import useJob from '../lib/useJob';
import { takePendingCheck } from '../lib/handoff';

function Summary({ check, guest }) {
  const top = check.results[0];
  const meta = outcomeMeta(check);
  // The strongest claim whose work is in this result. A collage can hold several works, so do not look at one claim only.
  const claims = claimsOf(check);
  const claim = claims.find((c) => check.results.some((r) => r.work_id === c.candidate_work_id));
  const gm = claim && gateMeta(claim.classification);
  const claimed = gm && check.results.find((r) => r.work_id === claim.candidate_work_id);
  if (!claimed && claims.length) {
    // Saved before the result carried claimed works: the gate found something, but this record cannot name it.
    return (
      <div className="verdict-banner tone-warn">
        <span className="vb-icon"><IconAlert size={22} /></span>
        <div>
          <strong>The check found {claims.length === 1 ? 'a work' : `${claims.length} works`} that need a look</strong>
          <p>This result was saved before it could list them. Run the check again to see which works and the evidence.</p>
        </div>
      </div>
    );
  }
  if (gm && claimed) {
    return (
      <div className={`verdict-banner tone-${gm.tone}`}>
        <span className="vb-icon">{gm.grade === 'evidence' ? <Seal size={22} /> : <IconAlert size={22} />}</span>
        <div>
          <strong>{gm.label}: “{claimed.title}”{claimed.is_own ? ' (your work)' : ` by ${claimed.owner_name}`}</strong>
          <p>{claim.statement} Registered {formatDate(claimed.registered_at)}.</p>
        </div>
        <Link className="btn btn-primary" to={`/evidence/${check.id}/${claimed.work_id}`}>
          View evidence <IconArrowRight size={16} />
        </Link>
      </div>
    );
  }
  if (!top || check.top_verdict === 'no_match') {
    return (
      <div className="verdict-banner tone-ok">
        <span className="vb-icon"><IconCheck size={22} /></span>
        <div>
          <strong>{guest ? 'No gallery work matches this image. Did you fool us? Tell us below.'
            : check.results.length === 0 ? 'No registered work to compare against' : 'No registered work matches this image'}</strong>
          <p>
            {top ? (guest ? 'Nothing in the booth gallery is close enough to this image to report.' : 'None of your registered works is close enough to this image to report.')
              : (guest ? 'Nothing in the booth gallery is close to this image.' : 'Only your own registered works are searched. Register a work first to be able to check copies of it.')}
            {check.gate?.error && ' Geometric verification was unavailable for this check, so only a similarity search was used.'}
          </p>
        </div>
      </div>
    );
  }
  return (
    <div className={`verdict-banner tone-${meta.tone}`}>
      <span className="vb-icon"><IconAlert size={22} /></span>
      <div>
        <strong>Similar to “{top.title}”{top.is_own ? ' (your work)' : ` by ${top.owner_name}`}, but no pixel evidence</strong>
        <p>A similarity search found this image close to a registered work, registered {formatDate(top.registered_at)}. The alignment test did not show that the pixels derive from it, so this is a search signal only. Compare the images yourself before acting on it.{check.gate?.error && ' Geometric verification was unavailable for this check.'}</p>
      </div>
      <Link className="btn btn-primary" to={`/evidence/${check.id}/${top.work_id}`}>
        Compare images <IconArrowRight size={16} />
      </Link>
    </div>
  );
}

function MatchCard({ match, checkId, rank, claim }) {
  const meta = (claim && gateMeta(claim.classification)) || verdictMeta(match.verdict);
  return (
    <Link to={`/evidence/${checkId}/${match.work_id}`} className="match-row" style={{ animationDelay: `${rank * 50}ms` }}>
      <span className="match-rank">{rank + 1}</span>
      <div className="match-thumb">{match.image_url && <img src={mediaUrl(match.image_url)} alt="" loading="lazy" />}</div>
      <div className="match-info">
        <strong>{match.title}</strong>
        <span className="muted small">
          {match.is_own ? <span className="chip chip-brand">Your work</span> : `by ${match.owner_name}`}
          {' · '}registered {relativeTime(match.registered_at)}
        </span>
      </div>
      <span className={`chip tone-chip tone-${meta.tone}`}>{meta.label}</span>
      <IconArrowRight size={18} className="match-go" />
    </Link>
  );
}

export default function Check() {
  const { checkId } = useParams();
  const guest = Boolean(useContext(AuthContext).user?.is_guest);
  const navigate = useNavigate();
  const [imageFile, setImageFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [check, setCheck] = useState(null);
  const [error, setError] = useState(null);
  const [running, setRunning] = useState(false);
  const job = useJob();
  // A copy edited in the landing page's Fool-It lab arrives here and is checked straight away.
  const [autoRun, setAutoRun] = useState(false);
  const [attackNote, setAttackNote] = useState(null);
  useEffect(() => {
    if (checkId) return;
    const p = takePendingCheck();
    if (p) { setImageFile(p.file); setAttackNote(p.note); setAutoRun(true); }
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  // Load a past check from history
  useEffect(() => {
    if (!checkId) { setCheck(null); return; }
    if (check?.id === checkId) return;
    setLoading(true);
    apiClient(`/api/checks/${checkId}`)
      .then(setCheck)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, [checkId]); // eslint-disable-line react-hooks/exhaustive-deps

  const scan = async () => {
    if (!imageFile) return;
    setError(null);
    setRunning(true);
    try {
      const formData = new FormData();
      formData.append('image', imageFile);
      // The check runs as a server job; the live view shows each pipeline stage working on the photo.
      const r = await job.start('/api/works/check/start', formData);
      if (!r || r.status === 'error') {
        setRunning(false);
        const d = r?.error?.detail;
        setError(typeof d === 'string' ? d : d?.message || 'The check failed. Please try again.');
      }
    } catch (err) {
      setRunning(false);
      setError(err.message);
    }
  };

  useEffect(() => {
    if (autoRun && imageFile) { setAutoRun(false); scan(); }
  }, [autoRun, imageFile]); // eslint-disable-line react-hooks/exhaustive-deps

  const finishScan = () => {
    const data = job.result;
    setRunning(false);
    if (!data) return;
    setCheck(data);
    navigate(`/check/${data.id}`, { replace: true });
  };

  const startOver = () => {
    setCheck(null);
    setImageFile(null);
    navigate('/check');
  };

  if (check) {
    const claimByWork = claimsByWork(check);
    const relevant = check.results.filter((r) => r.verdict !== 'no_match' || claimByWork.has(r.work_id));
    const shown = relevant.length ? relevant : check.results.slice(0, 3);
    return (
      <div className="page-enter">
        <button className="back-link link-btn" onClick={startOver}><IconArrowLeft size={15} /> New check</button>
        <h1 className="sr-only">Check result</h1>
        <div className="check-result">
          <aside className="suspect panel">
            <p className="eyebrow">Suspected copy</p>
            <img src={mediaUrl(check.query_image_url)} alt="Checked image" />
            <p className="muted small">{check.filename || 'Uploaded image'} · checked {relativeTime(check.created_at)}</p>
          </aside>
          <section>
            <Summary check={check} guest={guest} />
            {guest && <BoothLabel key={check.id} checkId={check.id} />}
            <h3 className="section-title">
              {relevant.length ? `${relevant.length} related work${relevant.length > 1 ? 's' : ''} in ${guest ? 'the gallery' : 'your registry'}` : `Closest entries in ${guest ? 'the gallery' : 'your registry'}`}
            </h3>
            <div className="match-list">
              {shown.map((m, i) => (
                <MatchCard key={m.work_id} match={m} checkId={check.id} rank={i}
                  claim={claimByWork.get(m.work_id) || null} />
              ))}
              {shown.length === 0 && <p className="muted">The registry is empty.</p>}
            </div>
          </section>
        </div>
      </div>
    );
  }

  return (
    <div className="page-enter">
      <header className="page-head">
        <p className="eyebrow">{guest ? 'Live challenge' : 'Check a copy'}</p>
        <h1 className="page-title">{guest ? 'Upload your copy' : 'Check a suspected copy'}</h1>
        <p className="page-subtitle">
          {guest
            ? 'Photographed, cropped, filtered, screenshotted or re-posted: upload your copy of a gallery work and we will find the original and show exactly what you changed.'
            : 'Found your work somewhere else? Upload the image you found. We compare it only against your own registered works, even if it was cropped, filtered or recompressed, and show the evidence if the pixels agree.'}
        </p>
      </header>

      {attackNote && running && <div className="attack-note"><IconShield size={16} /> Testing your edited copy: <b>{attackNote}</b></div>}
      {running && imageFile && (
        <PipelineLive kind="check" file={imageFile} events={job.events} status={job.status} elapsed={job.elapsed} onComplete={finishScan} />
      )}

      <div className="split" style={running ? { display: 'none' } : undefined}>
        <div className="split-main">
          <Dropzone file={imageFile} onFile={setImageFile} disabled={loading}>
            {loading && <div className="scan-overlay"><span className="scan-line" /><span className="scan-label">Checking…</span></div>}
          </Dropzone>
        </div>
        <div className="split-side panel">
          {error && <div className="alert alert-error"><IconAlert /> {error}</div>}
          <button className="btn btn-primary btn-block" onClick={scan} disabled={!imageFile || loading}>
            {loading ? <span className="spinner" /> : <><IconScan size={17} /> Check this image</>}
          </button>
          <ul className="explainer">
            <li><IconScan size={16} /> <span><strong>Find</strong> your works that look like this image, even after crops, flips or colour changes.</span></li>
            <li><IconShield size={16} /> <span><strong>Align and compare</strong> the pixels. Evidence is shown only when aligned pixels agree; otherwise it is a lead for you to review.</span></li>
            {guest
              ? <li><IconCheck size={16} /> <span>Booth uploads are deleted at the end of each day.</span></li>
              : <li><IconCheck size={16} /> <span>Every check is saved to <Link to="/dashboard?tab=checks">your check history</Link>.</span></li>}
          </ul>
        </div>
      </div>
    </div>
  );
}
