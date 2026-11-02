const { readFileSync } = require('node:fs');
const { join } = require('node:path');

// Match each representation by specificity before comparing quality (RFC 9110).
// Quoted parameter values may contain commas or semicolons.
function split(value, delimiter) {
  return value.match(new RegExp(`(?:"(?:[^"\\\\]|\\\\.)*"|[^${delimiter}"])+`, 'g')) || [];
}

function negotiate(accept) {
  if (accept === undefined) return 'text/html';
  const ranges = split(accept, ',').map(value => {
    const [type, ...parameters] = split(value, ';').map(p => p.trim());
    let q = 1;
    let supported = true;
    let charset = false;
    for (const parameter of parameters) {
      const [key, ...rest] = parameter.split('=');
      const value = rest.join('=').trim();
      if (key.toLowerCase() === 'q') {
        q = /^(0(?:\.\d{0,3})?|1(?:\.0{0,3})?)$/.test(value) ? Number(value) : 0;
        break; // Subsequent parameters are accept extensions.
      }
      // Both offered types carry only charset=utf-8.
      if (key.toLowerCase() !== 'charset' || value.replace(/^"|"$/g, '').toLowerCase() !== 'utf-8') supported = false;
      else charset = true;
    }
    return { type: type.toLowerCase(), q, supported, charset };
  });
  const candidates = ['text/html', 'text/markdown'].map(type => {
    let specificity = -1;
    let q = 0;
    for (const range of ranges) {
      const match = range.type === type ? 2 : range.type === 'text/*' ? 1 : range.type === '*/*' ? 0 : -1;
      // A matching media parameter outranks the same range without it, even q=0.
      const score = match < 0 ? -1 : match * 2 + Number(range.charset);
      if (score >= 0 && range.supported && (score > specificity || (score === specificity && range.q > q))) {
        specificity = score;
        q = range.q;
      }
    }
    return { type, q, specificity };
  });
  candidates.sort((a, b) => b.q - a.q || b.specificity - a.specificity);
  return candidates[0].q > 0 ? candidates[0].type : null;
}

function page(name, status) {
  // Names are fixed by entrypoints, never derived from a URL or query string.
  const bodies = Object.fromEntries(['html', 'md'].map(ext => [ext,
    readFileSync(join(__dirname, '..', 'dist', `${name}.${ext}`))]));
  return (req, res) => {
    res.setHeader('Vary', 'Accept');
    // Avoid CDN/browser variant contamination, including caches ignoring Vary.
    res.setHeader('Cache-Control', 'no-store');
    res.setHeader('X-Content-Type-Options', 'nosniff');
    if (!['GET', 'HEAD'].includes(req.method)) {
      res.setHeader('Allow', 'GET, HEAD');
      res.statusCode = 405;
      return res.end();
    }
    const type = negotiate(req.headers.accept);
    res.statusCode = type ? status : 406;
    res.setHeader('Content-Type', `${type || 'text/plain'}; charset=utf-8`);
    if (status === 404) res.setHeader('X-Robots-Tag', 'noindex');
    const body = type ? bodies[type === 'text/html' ? 'html' : 'md']
      : Buffer.from('Available representations: text/html and text/markdown. Retry with an acceptable Accept header.\n');
    res.setHeader('Content-Length', body.length);
    res.end(req.method === 'HEAD' ? undefined : body);
  };
}

module.exports = { negotiate, page };
