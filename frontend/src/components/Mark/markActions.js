/**
 * Mark's actions in the interface. Only these pages exist; anything else is ignored
 * (mirrors ALLOWED_ROUTES in backend/app/api/mark.py).
 */
const ALLOWED_ROUTES = new Set(['/', '/how-it-works', '/check', '/works/new', '/dashboard', '/dashboard?tab=works', '/dashboard?tab=checks']);

export const ACTION_LABELS = {
  NAVIGATE: 'Opened the page',
  OPEN_SIMULATOR: 'Opened the tutorial',
  EXPLODE_PIXELS: 'Opened the tutorial',
  EXPLAIN_TECH: 'Opened the explanation',
  FOCUS_REGISTER: 'Opened registration',
  START_TUTORIAL: 'Started the guided tour',
};

const spotOn = (el, message, setSpotlight, onNext) => {
  const r = el.getBoundingClientRect();
  setSpotlight({ top: r.top + window.scrollY - 8, left: r.left + window.scrollX - 8, width: r.width + 16, height: r.height + 16, message, onNext });
  el.scrollIntoView({ behavior: 'smooth', block: 'center' });
};

const NEEDS_ACCOUNT = { NAVIGATE: (t) => t && t !== '/' && t !== '/how-it-works', FOCUS_REGISTER: () => true, START_TUTORIAL: () => true };
const loggedIn = () => { try { return Boolean(localStorage.getItem('token')); } catch { return false; } };

/** Runs the action; returns a short note when it could not be done as asked (shown under Mark's reply). */
export const executeMarkAction = ({ action, target, tech, navigate, setSpotlight }) => {
  if (!action || action === 'NONE' || typeof navigate !== 'function') return null;
  if (NEEDS_ACCOUNT[action]?.(target) && !loggedIn()) {
    navigate('/login');
    return 'That page needs an account, so I opened the login page. Log in or create an account, then ask me again.';
  }
  switch (action) {
    case 'NAVIGATE':
      if (target && ALLOWED_ROUTES.has(target)) navigate(target);
      break;
    case 'OPEN_SIMULATOR':
      navigate('/how-it-works');
      break;
    case 'EXPLODE_PIXELS':
      navigate('/how-it-works');
      setTimeout(() => window.dispatchEvent(new CustomEvent('mark:explode-pixels')), 350);
      break;
    case 'EXPLAIN_TECH':
      navigate('/how-it-works');
      setTimeout(() => window.dispatchEvent(new CustomEvent('mark:explain-tech', { detail: { tech: tech || 'phash' } })), 350);
      break;
    case 'FOCUS_REGISTER':
      navigate('/works/new');
      setTimeout(() => {
        const el = document.querySelector('.dropzone');
        if (el) spotOn(el, 'Drop your original image here to register it.', setSpotlight);
      }, 450);
      break;
    case 'START_TUTORIAL':
      runGuidedTour({ navigate, setSpotlight });
      break;
    default:
      break;
  }
  return null;
};

/** Three-step guided tour of registration (each step highlights the real control on the page). */
const runGuidedTour = ({ navigate, setSpotlight }) => {
  navigate('/works/new');
  const steps = [
    ['.dropzone', 'Step 1 of 3. Drop the original file here: PNG, JPG or WEBP up to 20 MB.'],
    ['#title', 'Step 2 of 3. Give the work a title. Your name is shown on the certificate.'],
    ['.split-side .btn-primary', 'Step 3 of 3. Register: we fingerprint the file, add it to the tamper-evident registry and timestamp it. You get a certificate.'],
  ];
  let i = 0;
  const show = () => {
    if (i >= steps.length) { setSpotlight(null); return; }
    const [sel, msg] = steps[i];
    const el = document.querySelector(sel);
    if (!el) { i += 1; show(); return; }
    spotOn(el, msg, setSpotlight, i < steps.length - 1 ? () => { i += 1; show(); } : null);
  };
  setTimeout(show, 450);
};
