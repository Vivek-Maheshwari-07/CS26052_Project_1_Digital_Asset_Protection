import { useState, useEffect, useMemo, useCallback, useContext } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { apiClient, mediaUrl, certificateUrl } from '../api/client';
import { AuthContext } from '../AuthContext';
import Masonry from '../components/Masonry';
import WorkModal from '../components/WorkModal';
import {
  IconSearch, IconPlus, IconDownload, IconImage, IconShield, IconClock, IconGrid, IconAlert, IconClose,
  IconScan, IconArrowRight,
} from '../components/Icons';
import { relativeTime, outcomeMeta, gateMeta } from '../lib/format';
import '../features.css';

// The sample library of placeholder works is a demo aid, not part of the delivered product (build with VITE_SHOW_SAMPLES=1).
const SHOW_SAMPLES = import.meta.env.VITE_SHOW_SAMPLES === '1';

const greeting = () => {
  const h = new Date().getHours();
  return h < 12 ? 'Good morning' : h < 18 ? 'Good afternoon' : 'Good evening';
};

const SORTS = {
  newest: (a, b) => new Date(b.created_at) - new Date(a.created_at),
  oldest: (a, b) => new Date(a.created_at) - new Date(b.created_at),
  title: (a, b) => a.title.localeCompare(b.title),
};

function PinCard({ work, ratio, onOpen, onMeasured, index }) {
  const [loaded, setLoaded] = useState(false);
  const [failed, setFailed] = useState(false);

  return (
    <article className="pin" style={{ animationDelay: `${Math.min(index, 12) * 45}ms` }}>
      <button className="pin-media" onClick={() => onOpen(work.id)} aria-label={`Open ${work.title}`}
        style={{ aspectRatio: `1 / ${ratio}` }}>
        {!loaded && !failed && <span className="pin-shimmer" />}
        {failed ? (
          <span className="pin-fallback"><IconImage size={28} /> Image unavailable</span>
        ) : (
          <img
            src={mediaUrl(work.image_url)}
            alt={work.title}
            loading="lazy"
            className={loaded ? 'loaded' : ''}
            onLoad={(e) => {
              setLoaded(true);
              if (!work.width) onMeasured(work.id, e.target.naturalHeight / e.target.naturalWidth);
            }}
            onError={() => setFailed(true)}
          />
        )}
        <span className="pin-overlay">
          <span className="chip chip-glass"><IconShield size={12} /> Registered</span>
        </span>
      </button>
      <a className="pin-action" href={certificateUrl(work.id)} target="_blank" rel="noreferrer"
        title="Download certificate" aria-label={`Download certificate for ${work.title}`}>
        <IconDownload size={16} />
      </a>
      <div className="pin-caption">
        <h3 title={work.title}>{work.title}</h3>
        <p>{relativeTime(work.created_at)}</p>
      </div>
    </article>
  );
}

function SamplePin({ item, index }) {
  const [loaded, setLoaded] = useState(false);
  return (
    <article className="pin" style={{ animationDelay: `${Math.min(index, 12) * 45}ms` }}>
      <a className="pin-media" href={mediaUrl(item.image_url)} target="_blank" rel="noreferrer"
        style={{ aspectRatio: `1 / ${Math.min(1.5, Math.max(0.62, item.height / item.width))}` }} aria-label={`Open ${item.title}`}>
        {!loaded && <span className="pin-shimmer" />}
        <img src={mediaUrl(item.image_url)} alt={item.title} loading="lazy" className={loaded ? 'loaded' : ''} onLoad={() => setLoaded(true)} />
      </a>
      <div className="pin-caption">
        <h3 title={item.title}>{item.title}</h3>
        <p className="pin-creator"><span className="dot-av" />{item.creator}</p>
      </div>
    </article>
  );
}

function Discover() {
  const [feed, setFeed] = useState({ items: [], next: 0, total: 0 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const more = useCallback(async (offset) => {
    setLoading(true);
    try {
      const r = await apiClient(`/api/discover?offset=${offset}&limit=40`);
      setFeed((f) => ({ items: offset === 0 ? r.items : [...f.items, ...r.items], next: r.next_offset, total: r.total }));
      setError(null);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }, []);
  useEffect(() => { more(0); }, [more]);

  if (error && feed.items.length === 0) {
    return <div className="empty-state"><span className="empty-icon error"><IconAlert size={28} /></span><h3>Couldn't load the sample library</h3><p>{error}</p><button className="btn btn-ghost" onClick={() => more(0)}>Try again</button></div>;
  }
  if (loading && feed.items.length === 0) return <SkeletonGrid />;
  return (
    <>
      <div className="sample-banner"><IconImage size={16} /> Sample library: {feed.total} placeholder works we use to test the registry at scale. Titles and creators are generated labels.</div>
      <Masonry items={feed.items} getRatio={(w) => Math.min(1.5, Math.max(0.62, w.height / w.width))}
        renderItem={(w, i) => <SamplePin key={w.id} item={w} index={i} />} />
      {feed.next !== null && (
        <div className="load-more">
          <button className="btn btn-ghost btn-lg" onClick={() => more(feed.next)} disabled={loading}>{loading ? 'Loading…' : 'Show more works'}</button>
        </div>
      )}
    </>
  );
}

function SkeletonGrid() {
  const heights = [1.3, 0.9, 1.5, 1.1, 0.8, 1.25, 1.4, 1, 0.75, 1.2];
  return (
    <Masonry
      items={heights.map((r, i) => ({ id: i, r }))}
      getRatio={(x) => x.r}
      renderItem={(x) => (
        <div key={x.id} className="pin pin-skeleton">
          <div className="pin-media" style={{ aspectRatio: `1 / ${x.r}` }}><span className="pin-shimmer" /></div>
          <div className="sk-line" /><div className="sk-line short" />
        </div>
      )}
    />
  );
}

/** Integrity of the shared, tamper-evident registry, phrased for this account only: the chain is verified as a whole, but only
 *  the user's own number of works is shown (the total across all accounts is not this user's business). Hidden until they register. */
function RegistryBadge({ ownCount }) {
  const [status, setStatus] = useState(null);
  useEffect(() => { if (ownCount > 0) apiClient('/api/registry/status').then(setStatus).catch(() => {}); }, [ownCount]);
  if (!status || ownCount === 0) return null;
  return (
    <span className={`registry-badge ${status.valid ? 'ok' : 'bad'}`}
      title="Every registration is hash-chained to the one before it; the whole chain was re-verified just now.">
      <span className="dot" />
      {status.valid
        ? `Registry verified · your ${ownCount} work${ownCount === 1 ? ' is' : 's are'} on record`
        : 'Registry integrity check failed: contact the administrator'}
    </span>
  );
}

function History({ checks }) {
  if (checks.length === 0) {
    return (
      <div className="empty-state">
        <span className="empty-icon brand"><IconScan size={26} /></span>
        <h3>No checks yet</h3>
        <p>When you find a suspicious image online, check it against your registered works. Results are saved here.</p>
        <Link to="/check" className="btn btn-primary"><IconScan size={16} /> Check an image</Link>
      </div>
    );
  }
  return (
    <div className="history-list">
      {checks.map((c, i) => {
        const meta = outcomeMeta(c);
        return (
          <Link key={c.id} to={`/check/${c.id}`} className="history-row" style={{ animationDelay: `${Math.min(i, 10) * 40}ms` }}>
            <div className="match-thumb"><img src={mediaUrl(c.query_image_url)} alt="" loading="lazy" /></div>
            <div className="match-info">
              <strong>{meta.label}</strong>
              <span className="muted small">{c.filename || 'Uploaded image'} · {relativeTime(c.created_at)}</span>
            </div>
            <span className={`chip tone-chip tone-${meta.tone}`}>{meta.short}</span>
            <IconArrowRight size={18} className="match-go" />
          </Link>
        );
      })}
    </div>
  );
}

const REVIEW_STATUS = { pending: 'Waiting for the owner', approved: 'Approved and registered', rejected: 'Rejected by the owner' };

/** Uploads held because they line up with someone else's work. Owners decide; uploaders only see the status. */
function Reviews({ onDecided }) {
  const [incoming, setIncoming] = useState([]);
  const [outgoing, setOutgoing] = useState([]);
  const [notices, setNotices] = useState([]);
  const [busy, setBusy] = useState(null);
  const [error, setError] = useState(null);
  const load = useCallback(async () => {
    try {
      const [i, o, n] = await Promise.all([apiClient('/api/reviews/incoming'), apiClient('/api/reviews/outgoing'), apiClient('/api/reviews/notices')]);
      setIncoming(i); setOutgoing(o); setNotices(n);
    } catch { /* the panel stays hidden if reviews cannot be loaded */ }
  }, []);
  useEffect(() => { load(); }, [load]);
  const decide = async (id, action) => {
    setBusy(id + action); setError(null);
    try {
      await apiClient(`/api/reviews/${id}/${action}`, { method: 'POST' });
      await load(); onDecided?.();
    } catch (e) { setError({ id, message: e.message || 'That did not work. Please try again.' }); }
    setBusy(null);
  };
  const pending = incoming.filter((r) => r.status === 'pending');
  const mine = outgoing.slice(0, 5);
  const recent = notices.slice(0, 3);
  if (!pending.length && !mine.length && !recent.length) return null;
  return (
    <section className="reviews panel" aria-label="Registrations held for review">
      {pending.length > 0 && (
        <>
          <h3 className="panel-title"><IconAlert size={17} /> {pending.length} upload{pending.length === 1 ? '' : 's'} need{pending.length === 1 ? 's' : ''} your decision</h3>
          <p className="muted small">Someone tried to register an image that lines up with one of your works. Compare them: approve if it is genuinely theirs (for example their own photo of the same place), reject if it is an edited copy of yours. Nothing is registered unless you approve.</p>
          {pending.map((r) => (
            <article key={r.id} className="review-item">
              <div className="review-pair">
                <figure><div className="review-frame">{r.upload_url && <img src={mediaUrl(r.upload_url)} alt="Held upload" />}</div><figcaption>Their upload: “{r.requested_title}” by {r.requested_owner_name}</figcaption></figure>
                <figure><div className="review-frame">{r.your_work?.image_url && <img src={mediaUrl(r.your_work.image_url)} alt="Your registered work" />}</div><figcaption>Your work: “{r.your_work?.title}”</figcaption></figure>
              </div>
              <p className="small">{r.statement}</p>
              {error?.id === r.id && <div className="alert alert-error"><IconAlert /> {error.message}</div>}
              <div className="review-actions">
                <button className="btn btn-ghost" disabled={!!busy} onClick={() => decide(r.id, 'reject')}>{busy === r.id + 'reject' ? 'Rejecting…' : 'Reject: it copies my work'}</button>
                <button className="btn btn-primary" disabled={!!busy} onClick={() => decide(r.id, 'approve')}>{busy === r.id + 'approve' ? 'Registering…' : 'Approve: it is theirs'}</button>
              </div>
            </article>
          ))}
        </>
      )}
      {recent.length > 0 && (
        <>
          <h3 className="panel-title" style={{ marginTop: pending.length ? '1.2rem' : 0 }}><IconShield size={17} /> Edited versions registered with credit</h3>
          <ul className="review-mine">
            {recent.map((n, k) => (
              <li key={k}><span>“{n.new_title}” credits your “{n.work_title}”</span><small className="muted">{relativeTime(n.created_at)}</small></li>
            ))}
          </ul>
        </>
      )}
      {mine.length > 0 && (
        <>
          <h3 className="panel-title" style={{ marginTop: pending.length ? '1.2rem' : 0 }}><IconClock size={17} /> Your uploads held for review</h3>
          <ul className="review-mine">
            {mine.map((r) => (
              <li key={r.id}><span>“{r.title}”</span><span className={`chip review-${r.status}`}>{REVIEW_STATUS[r.status] || r.status}</span><small className="muted">{relativeTime(r.decided_at || r.created_at)}</small></li>
            ))}
          </ul>
        </>
      )}
    </section>
  );
}

export default function Dashboard() {
  const { user } = useContext(AuthContext);
  const [params, setParams] = useSearchParams();
  const tab = ['works', 'checks', ...(SHOW_SAMPLES ? ['discover'] : [])].includes(params.get('tab')) ? params.get('tab') : (SHOW_SAMPLES ? 'discover' : 'works');
  const [works, setWorks] = useState([]);
  const [checks, setChecks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [query, setQuery] = useState('');
  const [sort, setSort] = useState('newest');
  const [openId, setOpenId] = useState(null);
  const [measured, setMeasured] = useState({});

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [w, c] = await Promise.all([apiClient('/api/works'), apiClient('/api/checks')]);
      setWorks(w);
      setChecks(c);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { load(); }, [load]);

  const visible = useMemo(() => {
    const q = query.trim().toLowerCase();
    return works
      .filter((w) => !q || w.title.toLowerCase().includes(q) || w.owner_name.toLowerCase().includes(q))
      .sort(SORTS[sort]);
  }, [works, query, sort]);

  const getRatio = useCallback(
    // Grid tiles keep a calm 0.62-1.5 shape; a 6:1 panorama or a 1:5 banner is cropped in its tile and shown whole when opened.
    (w) => Math.min(1.5, Math.max(0.62, w.width && w.height ? w.height / w.width : measured[w.id] || 1.25)),
    [measured],
  );
  const onMeasured = useCallback((id, r) => setMeasured((m) => (m[id] ? m : { ...m, [id]: r })), []);

  const stats = useMemo(() => {
    const latest = works.reduce((a, w) => (!a || new Date(w.created_at) > new Date(a) ? w.created_at : a), null);
    const flagged = checks.filter((c) => c.gate_claim && gateMeta(c.gate_claim.classification)?.grade === 'evidence').length;
    return { total: works.length, flagged, latest };
  }, [works, checks]);

  const openIndex = visible.findIndex((w) => w.id === openId);
  const openWork = openIndex >= 0 ? visible[openIndex] : null;
  const firstName = (user?.full_name || user?.username || '').split(' ')[0];
  const setTab = (t) => setParams(t === (SHOW_SAMPLES ? 'discover' : 'works') ? {} : { tab: t }, { replace: true });

  return (
    <div className="dashboard page-enter">
      <header className="dash-hero">
        <div>
          <p className="eyebrow">{greeting()}{firstName ? `, ${firstName}` : ''}</p>
          <h1 className="dash-title">Your dashboard</h1>
          <p className="dash-sub">Register your originals and check suspected copies against them.</p>
          <RegistryBadge ownCount={loading ? 0 : works.length} />
        </div>
      </header>

      <section className="action-cards" aria-label="Main actions">
        <Link to="/works/new" className="action-card">
          <span className="ac-icon"><IconPlus size={26} /></span>
          <div><h3>Register your work</h3><p>Upload an original, watch it fingerprinted six ways, and get a certificate of registration.</p></div>
          <IconArrowRight size={20} className="ac-go" />
        </Link>
        <Link to="/check" className="action-card">
          <span className="ac-icon"><IconScan size={26} /></span>
          <div><h3>Check a suspected copy</h3><p>Compare an image against your own registered works and see the evidence, or why there is none.</p></div>
          <IconArrowRight size={20} className="ac-go" />
        </Link>
      </section>

      <Reviews onDecided={() => window.location.reload()} />

      <section className="stats">
        <div className="stat">
          <span className="stat-icon violet"><IconGrid /></span>
          <div><strong>{loading ? '–' : stats.total}</strong><span>Registered works</span></div>
        </div>
        <button className="stat stat-link" onClick={() => setTab('checks')}>
          <span className="stat-icon pink"><IconScan /></span>
          <div><strong>{loading ? '–' : stats.flagged}</strong><span>Evidence found in {checks.length} check{checks.length === 1 ? '' : 's'}</span></div>
        </button>
        <div className="stat">
          <span className="stat-icon amber"><IconClock /></span>
          <div><strong>{loading || !stats.latest ? '–' : relativeTime(stats.latest)}</strong><span>Last registration</span></div>
        </div>
      </section>

      <div className="toolbar">
        <div className="tabs" role="tablist">
          {SHOW_SAMPLES && (
            <button role="tab" aria-selected={tab === 'discover'} className={tab === 'discover' ? 'active' : ''} onClick={() => setTab('discover')}>
              <IconSearch size={16} /> Sample library
            </button>
          )}
          <button role="tab" aria-selected={tab === 'works'} className={tab === 'works' ? 'active' : ''} onClick={() => setTab('works')}>
            <IconGrid size={16} /> My works <span className="count">{works.length}</span>
          </button>
          <button role="tab" aria-selected={tab === 'checks'} className={tab === 'checks' ? 'active' : ''} onClick={() => setTab('checks')}>
            <IconScan size={16} /> Check history <span className="count">{checks.length}</span>
          </button>
        </div>
        {tab === 'works' && !loading && !error && works.length > 0 && (
          <div className="toolbar-right">
            <div className="search">
              <IconSearch />
              <input placeholder="Search your works" value={query} onChange={(e) => setQuery(e.target.value)} aria-label="Search works" />
              {query && <button className="icon-btn" onClick={() => setQuery('')} aria-label="Clear search"><IconClose size={15} /></button>}
            </div>
            <div className="segmented" role="tablist" aria-label="Sort works">
              {[['newest', 'Newest'], ['oldest', 'Oldest'], ['title', 'A–Z']].map(([k, label]) => (
                <button key={k} role="tab" aria-selected={sort === k} className={sort === k ? 'active' : ''} onClick={() => setSort(k)}>
                  {label}
                </button>
              ))}
            </div>
          </div>
        )}
      </div>

      {tab === 'discover' && SHOW_SAMPLES ? (
        <Discover />
      ) : loading ? (
        <SkeletonGrid />
      ) : error ? (
        <div className="empty-state">
          <span className="empty-icon error"><IconAlert size={28} /></span>
          <h3>We couldn't load your portfolio</h3>
          <p>{error}</p>
          <button className="btn btn-ghost" onClick={load}>Try again</button>
        </div>
      ) : tab === 'checks' ? (
        <History checks={checks} />
      ) : works.length === 0 ? (
        <div className="empty-state">
          <div className="empty-art">
            <span style={{ height: 70 }} /><span style={{ height: 100 }} /><span style={{ height: 56 }} />
          </div>
          <h3>Your portfolio is empty</h3>
          <p>Register your first original piece to fingerprint it and get a timestamped certificate.</p>
          <Link to="/works/new" className="btn btn-primary"><IconPlus size={16} /> Register your first work</Link>
        </div>
      ) : visible.length === 0 ? (
        <div className="empty-state compact">
          <h3>No works match “{query}”</h3>
          <button className="btn btn-ghost" onClick={() => setQuery('')}>Clear search</button>
        </div>
      ) : (
        <Masonry
          items={visible}
          getRatio={getRatio}
          renderItem={(w, i) => (
            <PinCard key={w.id} work={w} index={i} ratio={getRatio(w)} onOpen={setOpenId} onMeasured={onMeasured} />
          )}
        />
      )}

      {openWork && (
        <WorkModal
          work={openWork}
          position={`${openIndex + 1} of ${visible.length}`}
          onClose={() => setOpenId(null)}
          onPrev={openIndex > 0 ? () => setOpenId(visible[openIndex - 1].id) : null}
          onNext={openIndex < visible.length - 1 ? () => setOpenId(visible[openIndex + 1].id) : null}
        />
      )}
    </div>
  );
}

