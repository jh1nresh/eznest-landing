// Local adapter for the configured Vercel routes and the real function handlers.
// Production runs the two api/ entrypoints on Vercel; this is a loopback verifier.
const { createServer } = require('node:http');
const { readFileSync, statSync } = require('node:fs');
const { resolve, extname, sep } = require('node:path');
const config = require('../vercel.json');
const root = resolve(__dirname, '../dist');
const home = require('../api/index');
const missing = require('../api/not-found');
const types = { '.html': 'text/html', '.md': 'text/markdown', '.txt': 'text/plain',
  '.xml': 'application/xml', '.css': 'text/css', '.js': 'text/javascript',
  '.webp': 'image/webp', '.svg': 'image/svg+xml', '.ttf': 'font/ttf' };
const compiledRoutes = config.routes.map(route => ({
  ...route,
  expression: route.src ? new RegExp('^' + route.src + '$') : null,
}));

function staticFile(path, req, res) {
  const file = resolve(root, '.' + path);
  if (!file.startsWith(root + sep)) return false;
  let stat;
  try {
    stat = statSync(file);
    if (!stat.isFile()) return false;
  } catch { return false; }
  if (!res.getHeader('Content-Type')) {
    res.setHeader('Content-Type', types[extname(file)] || 'application/octet-stream');
  }
  res.setHeader('Content-Length', stat.size);
  res.end(req.method === 'HEAD' ? undefined : readFileSync(file));
  return true;
}

function handler(req, res) {
  let path;
  try { path = decodeURIComponent(new URL(req.url, 'http://localhost').pathname); }
  catch { return missing(req, res); }
  for (const route of compiledRoutes) {
    if (route.handle === 'filesystem') {
      if (staticFile(path, req, res)) return;
      continue;
    }
    const expression = route.expression;
    if (!expression.test(path)) continue;
    for (const [key, value] of Object.entries(route.headers || {})) res.setHeader(key, path.replace(expression, value));
    if (route.continue) continue;
    if (route.status) {
      res.statusCode = route.status;
      return res.end();
    }
    const dest = path.replace(expression, route.dest);
    if (dest === '/api/index') return home(req, res);
    if (dest === '/api/not-found') return missing(req, res);
    if (staticFile(dest, req, res)) return;
  }
  missing(req, res);
}

module.exports = { handler };
if (require.main === module) {
  const server = createServer(handler).listen(Number(process.env.PORT || 0), '127.0.0.1', () => {
    console.log(`http://127.0.0.1:${server.address().port}/`);
  });
}
