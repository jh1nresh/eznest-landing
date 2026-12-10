const { readFileSync } = require('node:fs');
const { join } = require('node:path');

const Q_RE = /^(?:0(?:\.\d{0,3})?|1(?:\.0{0,3})?)$/;
const UNACCEPTABLE_BODY = Buffer.from(
  'Available representations: text/html and text/markdown. Retry with an acceptable Accept header.\n'
);

// Split on a single-character delimiter outside quoted strings (RFC 9110).
// Unclosed quotes stay intact so delimiters inside them never leak into new tokens.
function splitQuoted(value, delimiter) {
  const parts = [];
  let start = 0;
  let inQuote = false;
  for (let i = 0; i < value.length; i++) {
    const ch = value[i];
    if (inQuote) {
      if (ch === '\\') i++;
      else if (ch === '"') inQuote = false;
    } else if (ch === '"') {
      inQuote = true;
    } else if (ch === delimiter) {
      parts.push(value.slice(start, i));
      start = i + 1;
    }
  }
  parts.push(value.slice(start));
  return parts;
}

function unquote(value) {
  if (value.length >= 2 && value[0] === '"' && value[value.length - 1] === '"') {
    return value.slice(1, -1).replace(/\\(.)/g, '$1');
  }
  return value;
}

// Match each representation by specificity before comparing quality (RFC 9110).
function negotiate(accept) {
  if (accept === undefined) return 'text/html';
  if (Array.isArray(accept)) accept = accept.join(', ');
  if (typeof accept !== 'string') return null;

  let htmlSpec = -1;
  let htmlQ = 0;
  let mdSpec = -1;
  let mdQ = 0;

  for (const rawRange of splitQuoted(accept, ',')) {
    const parts = splitQuoted(rawRange, ';');
    const type = parts[0].trim().toLowerCase();
    if (!type) continue;

    let htmlMatch = -1;
    let mdMatch = -1;
    if (type === 'text/html') htmlMatch = 2;
    else if (type === 'text/markdown') mdMatch = 2;
    else if (type === 'text/*') { htmlMatch = 1; mdMatch = 1; }
    else if (type === '*/*') { htmlMatch = 0; mdMatch = 0; }
    else continue;

    let q = 1;
    let supported = true;
    let charset = false;
    for (let i = 1; i < parts.length; i++) {
      const parameter = parts[i].trim();
      if (!parameter) continue;
      const eq = parameter.indexOf('=');
      if (eq < 0) { supported = false; break; }
      const key = parameter.slice(0, eq).trim().toLowerCase();
      const val = parameter.slice(eq + 1).trim();
      if (key === 'q') {
        if (Q_RE.test(val)) q = Number(val);
        else supported = false;
        break; // Subsequent parameters are accept extensions.
      }
      // Both offered types carry only charset=utf-8.
      if (key !== 'charset' || unquote(val).toLowerCase() !== 'utf-8') {
        supported = false;
        break;
      }
      charset = true;
    }
    if (!supported) continue;

    // A matching media parameter outranks the same range without it, even q=0.
    const paramBonus = charset ? 1 : 0;
    if (htmlMatch >= 0) {
      const score = htmlMatch * 2 + paramBonus;
      if (score > htmlSpec || (score === htmlSpec && q > htmlQ)) {
        htmlSpec = score;
        htmlQ = q;
      }
    }
    if (mdMatch >= 0) {
      const score = mdMatch * 2 + paramBonus;
      if (score > mdSpec || (score === mdSpec && q > mdQ)) {
        mdSpec = score;
        mdQ = q;
      }
    }
  }

  if (htmlQ <= 0 && mdQ <= 0) return null;
  if (mdQ > htmlQ || (mdQ === htmlQ && mdSpec > htmlSpec)) return 'text/markdown';
  return 'text/html';
}

function page(name, status) {
  // Names are fixed by entrypoints, never derived from a URL or query string.
  const bodies = {
    html: readFileSync(join(__dirname, '..', 'dist', `${name}.html`)),
    md: readFileSync(join(__dirname, '..', 'dist', `${name}.md`)),
  };
  return (req, res) => {
    res.setHeader('Vary', 'Accept');
    // Avoid CDN/browser variant contamination, including caches ignoring Vary.
    res.setHeader('Cache-Control', 'no-store');
    res.setHeader('X-Content-Type-Options', 'nosniff');
    if (status === 404) res.setHeader('X-Robots-Tag', 'noindex');
    if (req.method !== 'GET' && req.method !== 'HEAD') {
      res.setHeader('Allow', 'GET, HEAD');
      res.statusCode = 405;
      return res.end();
    }
    const type = negotiate(req.headers ? req.headers.accept : undefined);
    res.statusCode = type ? status : 406;
    res.setHeader('Content-Type', `${type || 'text/plain'}; charset=utf-8`);
    const body = type ? bodies[type === 'text/html' ? 'html' : 'md'] : UNACCEPTABLE_BODY;
    res.setHeader('Content-Length', body.length);
    res.end(req.method === 'HEAD' ? undefined : body);
  };
}

module.exports = { negotiate, page };
