import { useEffect, useState } from 'react';
import { apiClient, mediaUrl } from '../api/client';
import { IconAlert, IconCheck } from './Icons';

const NOT_A_COPY = 'none';

const RESULT_TEXT = {
  caught: ['Caught.', 'We named the work you copied.'],
  missed: ['You fooled us!', 'We did not recognise your copy. Show the team how you did it.'],
  wrong_work: ['You fooled us!', 'We pointed at a different work. Show the team how you did it.'],
  false_alarm: ['Our mistake.', 'We flagged an image that was not a copy.'],
  clean: ['Correct.', 'It was not a copy, and we did not claim it was.'],
};

/** After a booth visitor's check: they say what the upload really was, which scores the attempt. */
export default function BoothLabel({ checkId }) {
  const [gallery, setGallery] = useState([]);
  const [choice, setChoice] = useState(null);
  const [keep, setKeep] = useState(false);
  const [saving, setSaving] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    apiClient('/api/booth').then((b) => setGallery(b.gallery || [])).catch(() => {});
  }, []);

  const submit = async () => {
    setSaving(true);
    setError(null);
    try {
      setResult(await apiClient('/api/booth/attempts', {
        method: 'POST',
        json: { check_id: checkId, copied_work_id: choice === NOT_A_COPY ? null : choice, keep },
      }));
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  };

  if (result) {
    const [title, text] = RESULT_TEXT[result.outcome] || RESULT_TEXT.clean;
    const { attempts, caught } = result.score;
    return (
      <div className={`panel booth-label booth-label-done ${result.fooled ? 'is-fooled' : ''}`}>
        <strong>{title}</strong>
        <p>{text}</p>
        <p className="muted small">So far we have caught {caught} of {attempts} cop{attempts === 1 ? 'y' : 'ies'} at this booth.</p>
        <button className="link-btn small" onClick={() => setResult(null)}>Change my answer</button>
      </div>
    );
  }

  return (
    <div className="panel booth-label">
      <strong>Be honest: which work did you copy?</strong>
      <p className="muted small">Your answer goes on the scoreboard.</p>
      <div className="booth-label-options">
        {gallery.map((w) => (
          <button key={w.id} type="button" className={`booth-label-option ${choice === w.id ? 'is-on' : ''}`}
            aria-pressed={choice === w.id} onClick={() => setChoice(w.id)}>
            {w.image_url && <img src={mediaUrl(w.image_url)} alt="" loading="lazy" />}
            <span>{w.title}</span>
          </button>
        ))}
        <button type="button" className={`booth-label-option booth-label-none ${choice === NOT_A_COPY ? 'is-on' : ''}`}
          aria-pressed={choice === NOT_A_COPY} onClick={() => setChoice(NOT_A_COPY)}>
          <span>None of them. It isn't a copy.</span>
        </button>
      </div>
      <label className="booth-label-keep">
        <input type="checkbox" checked={keep} onChange={(e) => setKeep(e.target.checked)} />
        <span>Let the team keep this image to improve the system. Otherwise it is deleted tonight.</span>
      </label>
      {error && <div className="alert alert-error"><IconAlert /> {error}</div>}
      <button className="btn btn-primary" onClick={submit} disabled={!choice || saving}>
        {saving ? <span className="spinner" /> : <><IconCheck size={16} /> Score my attempt</>}
      </button>
    </div>
  );
}
