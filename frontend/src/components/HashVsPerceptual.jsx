import { useEffect, useRef, useState } from 'react';
import catOrig from '../assets/cat-orig.png';
import catWhatsapp from '../assets/cat-whatsapp.jpg';
import { sha256Hex, bitsDiffering } from '../lib/sha256';
import { perceptualHash } from '../lib/phash';
import { IconShield } from './Icons';

/* Two scenarios, both run through the real check pipeline once (see the note under the cards):
   a WhatsApp-style copy (shrunk to 80 %, JPEG quality 62) and the original with one red value changed by 1. */
const SCENARIOS = {
  whatsapp: { label: 'A WhatsApp-style copy', short: 'shrunk to 80 % and recompressed as a JPEG' },
  pixel: { label: 'One pixel changed', short: 'one pixel\'s red value changed by 1, invisible to the eye' },
};

async function fetchBlob(url) { return (await fetch(url)).blob(); }

/** The original, re-saved as PNG by the browser, with (optionally) one pixel's red value changed by 1. */
async function resaved(url, changePixel) {
  const bitmap = await createImageBitmap(await fetchBlob(url));
  const c = document.createElement('canvas');
  c.width = bitmap.width; c.height = bitmap.height;
  const ctx = c.getContext('2d', { willReadFrequently: true });
  ctx.drawImage(bitmap, 0, 0);
  if (changePixel) {
    const x = Math.floor(c.width / 2), y = Math.floor(c.height / 2);
    const px = ctx.getImageData(x, y, 1, 1);
    px.data[0] = px.data[0] < 255 ? px.data[0] + 1 : px.data[0] - 1;
    ctx.putImageData(px, x, y);
  }
  return new Promise((res) => c.toBlob(res, 'image/png'));
}

async function describe(blob) {
  const [sha, ph] = await Promise.all([blob.arrayBuffer().then(sha256Hex), perceptualHash(blob)]);
  return { sha, bits: ph.bits, size: blob.size, url: URL.createObjectURL(blob) };
}

const bytes = (n) => `${(n / 1024).toFixed(1)} KB`;

function Hex({ a, b, tag }) {
  return (
    <code className="hv-hex" key={tag}>
      {a.split('').map((ch, i) => (
        <span key={i} className={ch === b[i] ? '' : 'diff'} style={{ animationDelay: `${Math.min(i * 6, 380)}ms` }}>{ch}</span>
      ))}
    </code>
  );
}

function Bits({ bits, other }) {
  return (
    <span className="hv-bits" aria-hidden="true">
      {bits.map((v, i) => <i key={i} className={`${v ? 'on' : ''} ${v !== other[i] ? 'diff' : ''}`} />)}
    </span>
  );
}

export default function HashVsPerceptual() {
  const [scenario, setScenario] = useState('whatsapp');
  const [orig, setOrig] = useState(null);
  const [copy, setCopy] = useState(null);
  const [error, setError] = useState(false);
  const made = useRef([]);

  useEffect(() => {
    let cancelled = false;
    setCopy(null);
    (async () => {
      try {
        const [o, c] = scenario === 'whatsapp'
          ? [await fetchBlob(catOrig), await fetchBlob(catWhatsapp)]
          : [await resaved(catOrig, false), await resaved(catOrig, true)];
        const [od, cd] = await Promise.all([describe(o), describe(c)]);
        if (cancelled) return;
        made.current.push(od.url, cd.url);
        setOrig(od); setCopy(cd);
      } catch { if (!cancelled) setError(true); }
    })();
    return () => { cancelled = true; };
  }, [scenario]);
  useEffect(() => () => made.current.forEach(URL.revokeObjectURL), []);

  const shaChars = orig && copy ? orig.sha.split('').filter((ch, i) => ch !== copy.sha[i]).length : 0;
  const shaBits = orig && copy ? bitsDiffering(orig.sha, copy.sha) : 0;
  const phBits = orig && copy ? orig.bits.filter((v, i) => v !== copy.bits[i]).length : 0;

  return (
    <section className="lp-sec hv" id="why-not-a-hash" data-eyebrow="00 · Why not just a hash" aria-labelledby="hv-title">
      <h2 id="hv-title">An exact hash can’t tell a copy from a stranger</h2>
      <p className="sub">
        A file’s SHA-256 hash is the right tool for proving a file is untouched. Change anything, even one pixel, and it turns into a completely different string.
        That is why a copy that was shared, shrunk or recompressed can’t be found with it. Everything below is computed live in your browser.
      </p>

      <div className="hv-tabs" role="tablist" aria-label="Choose how the copy differs">
        {Object.entries(SCENARIOS).map(([k, s]) => (
          <button key={k} role="tab" aria-selected={scenario === k} className={scenario === k ? 'on' : ''} onClick={() => setScenario(k)}>{s.label}</button>
        ))}
      </div>

      {error && <p className="muted">This demo needs a browser with canvas support.</p>}
      {!error && (!orig || !copy) && <div className="hv-loading"><span className="spinner" /></div>}

      {orig && copy && !error && (
        <div className="hv-grid">
          <div className="hv-imgs">
            <figure><img src={orig.url} alt="The original image" /><figcaption><strong>Original</strong><span>{bytes(orig.size)}</span></figcaption></figure>
            <figure><img src={copy.url} alt={`The copy: ${SCENARIOS[scenario].short}`} /><figcaption><strong>The copy</strong><span>{SCENARIOS[scenario].short}, {bytes(copy.size)}</span></figcaption></figure>
          </div>

          <div className="hv-rows" key={scenario}>
            <div className="hv-row">
              <div className="hv-head"><span className="hv-name">Exact file hash · SHA-256</span><span className="hv-verdict bad">Says: a different file</span></div>
              <Hex a={orig.sha} b={copy.sha} tag="o" />
              <Hex a={copy.sha} b={orig.sha} tag="c" />
              <p className="hv-stat"><strong>{shaChars} of 64</strong> characters differ ({shaBits} of 256 bits, about half, whatever the change).</p>
            </div>

            <div className="hv-row">
              <div className="hv-head"><span className="hv-name">Perceptual hash · what the picture looks like</span><span className={`hv-verdict ${phBits <= 12 ? 'ok' : 'bad'}`}>{phBits <= 12 ? 'Says: the same picture' : 'Says: a different picture'}</span></div>
              <div className="hv-bitpair"><Bits bits={orig.bits} other={copy.bits} /><Bits bits={copy.bits} other={orig.bits} /></div>
              <p className="hv-stat"><strong>{phBits} of 64</strong> bits differ (shown ringed). Close enough to search with, but too coarse to call anything a copy on its own.</p>
            </div>

            <div className="hv-row hv-gate">
              <div className="hv-head"><span className="hv-name">Our check · alignment and pixel comparison</span><span className="hv-verdict ok"><IconShield size={14} /> Evidence</span></div>
              <p className="hv-stat">The copy is aligned onto the original and the unchanged pixels are compared. Result for this pair: <strong>Evidence</strong>, the aligned images match pixel for pixel where nothing was changed.</p>
            </div>
          </div>
        </div>
      )}
      <p className="hv-note">
        The two hashes are computed here, in your browser (the perceptual hash can differ by a bit or two from the server’s). The “Evidence” grade is not simulated:
        we ran both pairs through the real check once (gate v2.0.0, one registered original, one check each) and both came back as Evidence.
      </p>
    </section>
  );
}
