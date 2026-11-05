const { test, before, after } = require('node:test');
const assert = require('node:assert/strict');
const { createServer } = require('node:http');
const { readFileSync } = require('node:fs');
const { resolve } = require('node:path');
const { execFile } = require('node:child_process');
const { promisify } = require('node:util');
const { negotiate } = require('../lib/representation');
const { handler } = require('./serve_site.cjs');
let server, base;
before(async () => {
  server = createServer(handler);
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  base = `http://127.0.0.1:${server.address().port}`;
});
after(() => new Promise(resolve => server.close(resolve)));

const vectors = [
  [undefined, 'text/html'], ['', null], ['*/*', 'text/html'], ['text/*', 'text/html'],
  ['text/markdown', 'text/markdown'], ['text/html', 'text/html'],
  ['Text/Markdown;Charset="UTF-8"', 'text/markdown'],
  ['text/html;charset=utf-8;q=0,text/html;q=1', null],
  ['text/markdown;charset=utf-8;q=0,text/markdown;q=1,text/html;q=0.5', 'text/html'],
  ['text/html;charset=utf-8;q=0.3,text/html;q=1,text/markdown;q=0.5', 'text/markdown'],
  ['text/markdown;q=0.3,text/html;q=0.9', 'text/html'],
  ['text/html;q=0.3,text/markdown;q=0.9', 'text/markdown'],
  ['text/markdown;q=0,*/*;q=1', 'text/html'],
  ['text/html;q=0,text/*;q=0.4', 'text/markdown'],
  ['text/*;q=0.4,text/markdown;q=0.2', 'text/html'],
  ['*/*;q=0.5,text/markdown;q=0.5', 'text/markdown'],
  ['text/html,text/markdown', 'text/html'],
  ['text/html;q=0,text/markdown;q=0', null], ['application/json', null],
  ['text/markdown;q=2', null], ['text/markdown;q=-1', null],
  ['text/markdown;q=bad', null], ['text/markdown;q=0.1234', null],
  ['text/markdown;variant=unknown', null], ['text/markdown;charset=latin1', null],
  ['text/markdown;q=0.8;ext="comma,semicolon;ok",text/html;q=0.5', 'text/markdown'],
  ['text/markdown;variant="comma,semicolon;ok",text/html', 'text/html'],
  ['text/markdown;q=0.1,text/markdown;q=0.8,text/html;q=0.5', 'text/markdown'],
  ['text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8', 'text/html'],
];
for (const [accept, expected] of vectors) test(`Accept ${accept}`, () => assert.equal(negotiate(accept), expected));

test('homepage serves different complete representations with cache protection', async () => {
  for (const path of ['/', '/?tracking=1', '/index.html']) {
    for (const [accept, ext] of [['text/markdown', 'md'], ['text/html', 'html']]) {
      const response = await fetch(base + path, { headers: { Accept: accept } });
      assert.equal(response.status, 200);
      assert.equal(response.headers.get('content-type'), accept + '; charset=utf-8');
      assert.equal(response.headers.get('vary'), 'Accept');
      assert.equal(response.headers.get('cache-control'), 'no-store');
      assert.equal(await response.text(), readFileSync(resolve(__dirname, `../dist/index.${ext}`), 'utf8'));
    }
  }
});

test('unknown URLs keep 404 with useful Markdown or HTML, including query attempts', async () => {
  for (const path of ['/__ora-404-probe', '/nested/missing.md', '/missing?path=index&page=home', '/%3Cscript%3E']) {
    for (const type of ['text/markdown', 'text/html']) {
      const response = await fetch(base + path, { headers: { Accept: type } });
      assert.equal(response.status, 404);
      assert.equal(response.headers.get('content-type'), type + '; charset=utf-8');
      assert.equal(response.headers.get('vary'), 'Accept');
      assert.equal(response.headers.get('x-robots-tag'), 'noindex');
      const body = await response.text();
      assert.ok(body.length > 20);
      assert.match(body, /https:\/\/eznest.jeezlabs.io\/llms.txt/);
      assert.ok(!body.includes('<script>'));
      if (type === 'text/markdown') assert.match(body, /^# 404/);
    }
  }
});

test('HEAD, unsupported methods and representations behave explicitly', async () => {
  for (const path of ['/', '/missing']) {
    const get = await fetch(base + path, { headers: { Accept: 'text/markdown' } });
    const head = await fetch(base + path, { method: 'HEAD', headers: { Accept: 'text/markdown' } });
    assert.equal(head.status, get.status);
    assert.equal(head.headers.get('content-length'), get.headers.get('content-length'));
    assert.equal(await head.text(), '');
    assert.equal((await fetch(base + path, { method: 'POST' })).status, 405);
    const response = await fetch(base + path, { headers: { Accept: 'application/pdf' } });
    assert.equal(response.status, 406);
    assert.equal(response.headers.get('cache-control'), 'no-store');
    assert.match(await response.text(), /text\/html and text\/markdown/);
  }
});

test('all trust pages, Markdown documents, machine files and assets are reachable', async () => {
  for (const page of ['about', 'contact', 'privacy']) {
    for (const suffix of ['', '/', '.html', '.md']) {
      const response = await fetch(`${base}/${page}${suffix}`);
      assert.equal(response.status, 200);
      assert.match(response.headers.get('content-type'), suffix === '.md' ? /^text\/markdown/ : /^text\/html/);
      assert.ok((await response.text()).length > 500);
    }
  }
  for (const [path, type] of [['/index.md', 'text/markdown'], ['/llms.txt', 'text/plain'],
    ['/sitemap.xml', 'application/xml'], ['/robots.txt', 'text/plain'],
    ['/social-preview.webp', 'image/webp'], ['/prototype/stills/nesting-1-parts.svg', 'image/svg+xml'], ['/layout.css', 'text/css'], ['/site.js', 'text/javascript']]) {
    const response = await fetch(base + path);
    assert.equal(response.status, 200, path);
    assert.ok(response.headers.get('content-type').startsWith(type), path);
    assert.ok((await response.arrayBuffer()).byteLength > 0);
  }
  for (const path of ['/../README.md', '/%2e%2e/README.md', '/site.json', '/lib/representation.js']) {
    assert.equal((await fetch(base + path)).status, 404, path);
  }
});

test('trailing-slash trust-page aliases redirect before resolving relative links', async () => {
  for (const name of ['about', 'contact', 'privacy']) {
    const response = await fetch(`${base}/${name}/`, { redirect: 'manual' });
    assert.equal(response.status, 308);
    assert.equal(response.headers.get('location'), `/${name}`);
    const page = await fetch(`${base}/${name}/`);
    assert.equal(page.url, `${base}/${name}`);
    const html = await page.text();
    for (const match of html.matchAll(/(?:href|src)="([^"]+)"/g)) {
      const url = new URL(match[1], page.url);
      if (url.origin === base) {
        assert.equal((await fetch(url)).status, 200, url.href);
      }
    }
  }
});

test('post-deployment verifier passes the complete local endpoint matrix', async () => {
  const { stdout } = await promisify(execFile)('python3', [resolve(__dirname, 'verify_public.py'), base]);
  const results = JSON.parse(stdout);
  assert.equal(results.length, 23);
  assert.ok(results.every(result => result.result === 'PASS'));
});
