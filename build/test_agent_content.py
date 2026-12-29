"""Validate published content formats and consistency, without external calls."""
from datetime import date
import gzip
import hashlib
import html
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

BUILD_DIR = Path(__file__).resolve().parent
if str(BUILD_DIR) not in sys.path:
    sys.path.insert(0, str(BUILD_DIR))

from build_site import build_site, validate_settings
from markdown import Markdown

ROOT = BUILD_DIR.parent
DIST = ROOT / 'dist'
ORIGIN = 'https://eznest.jeezlabs.io'


class Content(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.tags, self.text = [], []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def handle_data(self, data):
        self.text.append(data)


class AgentContent(unittest.TestCase):
    def test_output_uses_unchanged_local_originals(self):
        assets = json.loads((ROOT / 'figures/output-source/assets.json').read_text())
        self.assertEqual(len(assets), 11)
        for asset in assets:
            data = (DIST / 'prototype/output-art' / asset['path']).read_bytes()
            self.assertEqual(len(data), asset['bytes'])
            self.assertEqual(hashlib.sha256(data).hexdigest(), asset['sha256'])

    def test_agent_guide_matches_the_copyable_prompt(self):
        page = (DIST / 'index.html').read_text(encoding='utf-8')
        prompt, = re.findall(r'<pre id="setup-prompt">(.*?)</pre>', page, re.S)
        self.assertEqual((DIST / 'setup.txt').read_text(encoding='utf-8').strip(), html.unescape(prompt).strip())
        self.assertIn('Preserve existing shop data', prompt)

    def test_first_nest_and_support(self):
        sample = (DIST / 'eznest-first-nest.pdf').read_bytes()
        self.assertTrue(sample.startswith(b'%PDF-'))
        for name in (b'CutContour_Kiss-cut', b'CutContour_Thru-cut'):
            self.assertIn(name, sample)
        page = (DIST / 'index.html').read_text(encoding='utf-8')
        self.assertIn('href="eznest-first-nest.pdf" download', page)
        self.assertIn('Code signing policy', page)
        contact = (DIST / 'contact.html').read_text(encoding='utf-8')
        self.assertIn('GitHub sign-in required', contact)
        feedback = contact.split('<h2>Send feedback.</h2>', 1)[1].split('</section>', 1)[0]
        self.assertIn('/issues/new/choose', feedback)
        self.assertNotIn('eznest-first-nest.pdf', feedback)
        versions = json.loads((ROOT / 'site.json').read_text(encoding='utf-8'))['downloads']
        for platform, label in [('windows', 'Windows'), ('mac', 'Mac')]:
            self.assertIn(f"<h2>{label} <span>v{versions[platform]} ·", page)
        self.assertNotIn('support inbox is being set up', contact)

    def test_visitor_can_download_without_joining_the_network(self):
        page = (DIST / 'index.html').read_text(encoding='utf-8')
        hero = page.split('class="hero-note"', 1)[1].split('</p>', 1)[0]
        self.assertIn('href="https://github.com/ezdesigns/eznest">open source</a>', hero)
        self.assertIn('No account needed', hero)
        invite = page.split('class="output-cta"', 1)[1].split('</div>', 1)[0]
        self.assertIn('Join the early access waitlist', invite)
        self.assertIn('>I’m in ', invite)
        self.assertIn('No account needed', invite)
        self.assertNotIn('/outpost/', invite)
        self.assertIn('inventory', invite)

    def test_waitlist_links_use_one_shared_site_label(self):
        target = 'https://output.jeezlabs.io/waitlist?from=eznest-site'
        for name in ('index.html', 'index.md', 'about.html', 'about.md', 'llms.txt'):
            text = (DIST / name).read_text(encoding='utf-8')
            links = re.findall(r'https://output\.jeezlabs\.io/waitlist[^"\s)<]*', text)
            self.assertTrue(links, name)
            self.assertEqual(set(links), {target}, name)
        self.assertIn('from=eznest-site', (DIST / 'privacy.html').read_text(encoding='utf-8'))

    def test_release_links_match_the_pinned_platforms(self):
        versions = json.loads((DIST.parent / 'site.json').read_text())['downloads']
        page = (DIST / 'index.html').read_text()
        for platform, asset in [('windows', 'eznest-setup.exe'), ('mac', f"eznest-shop-arm64-{versions['mac']}.pkg")]:
            self.assertIn(f"https://github.com/ezdesigns/eznest/releases/download/v{versions[platform]}/{asset}", page)
        self.assertNotIn('{{WINDOWS_VERSION}}', page)
        self.assertNotIn('{{MAC_VERSION}}', page)
        self.assertIn('https://output.jeezlabs.io/waitlist?from=eznest-site', page)

    def test_home_metadata_and_schema(self):
        text = (DIST / 'index.html').read_text()
        content = Content(text)
        self.assertIn(('html', {'lang': 'en'}), content.tags)
        self.assertIn(('link', {'rel': 'canonical', 'href': ORIGIN + '/'}), content.tags)
        meta = {a.get('property', a.get('name')): a.get('content') for tag, a in content.tags if tag == 'meta'}
        self.assertEqual(meta['og:type'], 'website')
        image = urlsplit(meta['og:image'])
        self.assertEqual(image.netloc, 'eznest.jeezlabs.io')
        self.assertTrue((DIST / image.path.lstrip('/')).is_file())
        schema, = re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, re.S)
        schema = json.loads(schema)
        self.assertEqual(schema['@context'], 'https://schema.org')
        self.assertEqual(schema['@type'], 'SoftwareApplication')
        self.assertEqual(schema['name'], json.loads((ROOT / 'site.json').read_text())['productName'])
        self.assertEqual(schema['url'], ORIGIN + '/')
        self.assertTrue(schema['description'])
        for keyword in schema['keywords']:
            self.assertIn(keyword, meta['keywords'])
            self.assertIn(keyword.lower(), ' '.join(content.text).lower())
        self.assertNotIn('noindex', text)
        # No invented pricing, rating, organization, email or address to pass an audit.
        for key in ('offers', 'aggregateRating', 'publisher', 'address', 'contactPoint'):
            self.assertNotIn(key, schema)

    def test_trust_pages_and_markdown_parity(self):
        for name in ('index', 'about', 'contact', 'privacy', '404'):
            html = (DIST / f'{name}.html').read_text()
            markdown = (DIST / f'{name}.md').read_text()
            self.assertRegex(markdown, r'(?m)^# ')
            self.assertNotRegex(markdown, r'<(?:script|style|iframe|html)')
            # Every main-body link, including current download versions, survives conversion.
            main = html.split('<main', 1)[1].split('</main>', 1)[0]
            for href in re.findall(r'href="(https://[^"]+)"', main):
                self.assertIn(href, markdown)
            if name in ('about', 'contact', 'privacy'):
                self.assertGreater(len(' '.join(Content(main).text)), 500)
                self.assertIn(f'href="{ORIGIN}/{name}"', html)
                self.assertNotIn('noindex', html)
        self.assertIn('github.com/ezdesigns/eznest/issues', (DIST / 'contact.md').read_text())
        markdown = (DIST / 'index.md').read_text()
        for setting in ('Hot folder: The folder your RIP watches',
                        'Material width: The width of your roll',
                        'Minimum gap: Space between pieces, including their existing bleed',
                        'Cut line colour: Name used for the cut path',
                        'Units: Millimetres or inches'):
            self.assertIn('- ' + setting + '\n', markdown)

    def test_llms_format_and_local_targets(self):
        text = (DIST / 'llms.txt').read_text()
        self.assertTrue(text.startswith('# ' + json.loads((ROOT / 'site.json').read_text())['productName'] + '\n\n> '))
        self.assertEqual(len(re.findall(r'^# ', text, re.M)), 1)
        sections = re.split(r'^## ', text, flags=re.M)
        self.assertIn('When to use this\n', text)
        for section in sections[1:]:
            lines = [line for line in section.splitlines()[1:] if line.strip()]
            self.assertTrue(lines)
            for line in lines:
                self.assertRegex(line, r'^- \[[^\]]+\]\(https://[^)]+\): .+')
        for url in re.findall(r'\]\((https://[^)]+)\)', text):
            parsed = urlsplit(url)
            if parsed.netloc == 'eznest.jeezlabs.io':
                self.assertTrue((DIST / parsed.path.lstrip('/')).is_file(), url)
        self.assertIn('not a hosted nesting API or MCP endpoint', text)

    def test_sitemap_and_robots(self):
        path = DIST / 'sitemap.xml'
        self.assertLess(path.stat().st_size, 50 * 1024 * 1024)
        tree = ET.parse(path)
        ns = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
        self.assertEqual(tree.getroot().tag, ns + 'urlset')
        expected = [ORIGIN + p for p in ('/', '/about', '/contact', '/privacy')]
        entries = tree.getroot().findall(ns + 'url')
        self.assertEqual([e.findtext(ns + 'loc') for e in entries], expected)
        for entry in entries:
            self.assertLessEqual(date.fromisoformat(entry.findtext(ns + 'lastmod')), date.today())
        robots = (DIST / 'robots.txt').read_text()
        self.assertNotRegex(robots, r'Disallow: /\s*$')
        self.assertIn('Sitemap: ' + ORIGIN + '/sitemap.xml', robots)

    def test_claim_hygiene_and_unresolved_placeholders(self):
        placeholder_re = re.compile(r'\{\{[A-Z0-9_]+\}\}')
        for path in list(DIST.glob('*.html')) + list(DIST.glob('*.md')):
            self.assertIsNone(placeholder_re.search(path.read_text(encoding='utf-8')), path.name)
        pct_re = re.compile(r'\b\d+(?:\.\d+)?\s*%')
        finance_re = re.compile(r'(?:\b(?:escrow|usdc|solana|devnet)\b|\+\$)', re.I)
        for path in list(DIST.glob('*.md')) + [DIST / 'llms.txt']:
            text = path.read_text(encoding='utf-8')
            self.assertIsNone(pct_re.search(text), f'unmeasured percentage in {path.name}')
            self.assertIsNone(finance_re.search(text), f'financial/crypto term in {path.name}')
        # The explanation lives on About rather than underneath the landing animation.
        for name in ('about.md',):
            text = (DIST / name).read_text(encoding='utf-8').lower()
            self.assertIn('synthetic', text, name)
            self.assertRegex(text, r'not (?:a measurement|measured)', name)
        for name in ('index.md', 'llms.txt'):
            text = (DIST / name).read_text(encoding='utf-8').lower()
            self.assertIn('apple silicon', text, name)
            self.assertIn('macos 26', text, name)
            self.assertRegex(text, r'update(?:s| checks)? off', name)
            self.assertIn('synthetic', text, name)
        about_text = (DIST / 'about.md').read_text(encoding='utf-8').lower()
        self.assertIn('background service', about_text)
        self.assertRegex(about_text, r'update(?:s| checks)? off')

    def test_license_and_attribution_integrity(self):
        self.assertEqual(
            (DIST / 'LICENSE-colorfigures.txt').read_bytes(),
            (ROOT / 'vendor/colorfigures/LICENSE').read_bytes(),
        )
        self.assertEqual(
            (DIST / 'tokens/assets/OFL.txt').read_bytes(),
            (ROOT / 'tokens/assets/OFL.txt').read_bytes(),
        )
        core_js = (ROOT / 'vendor/colorfigures/core.js').read_text(encoding='utf-8')
        for rel in ('index.html', 'prototype/nesting.html', 'prototype/output-handoff.html'):
            text = (DIST / rel).read_text(encoding='utf-8')
            for marker in ('april-zhu.com/colorfigures', 'MIT', 'April Zhu', 'Tolga Cohce'):
                self.assertIn(marker, text, f'{rel} missing {marker}')
        for rel in ('prototype/nesting.html', 'prototype/output-handoff.html'):
            self.assertIn(core_js, (DIST / rel).read_text(encoding='utf-8'), rel)

    def test_figure_budgets_and_dist_runtime_allowlist(self):
        for rel in ('prototype/nesting.html', 'prototype/output-handoff.html'):
            raw = (DIST / rel).read_bytes()
            self.assertLessEqual(len(raw), 80 * 1024, f'{rel} raw size {len(raw)}')
            gz = gzip.compress(raw)
            self.assertLessEqual(len(gz), 30 * 1024, f'{rel} gzip size {len(gz)}')
            external = [
                u for u in re.findall(r'(?:src|href)="(https?://[^"]+)"', raw.decode('utf-8'))
                if u != 'https://april-zhu.com/colorfigures'
            ]
            self.assertEqual(external, [], f'{rel} external asset links: {external}')
        allowed_roots = {
            '404.html', '404.md', 'LICENSE-colorfigures.txt',
            'about.html', 'about.md', 'contact.html', 'contact.md',
            'index.html', 'index.md', 'layout.css', 'llms.txt',
            'privacy.html', 'privacy.md', 'robots.txt', 'site.js',
            'sitemap.xml', 'social-preview.webp', 'setup.txt', 'eznest-first-nest.pdf',
            'tokens/tokens.css', 'tokens/assets/Archivo.ttf', 'tokens/assets/OFL.txt',
            'prototype/nesting.html', 'prototype/output-handoff.html', 'prototype/output-network.html',
        }
        actual = {p.relative_to(DIST).as_posix() for p in DIST.rglob('*') if p.is_file()}
        unexpected = {
            p for p in actual
            if p not in allowed_roots
            and not (p.startswith('prototype/stills/') and Path(p).suffix in ('.webp', '.svg'))
            and not (p.startswith('prototype/output-art/') and Path(p).suffix == '.png')
        }
        self.assertEqual(unexpected, set(), f'unexpected files in dist/: {sorted(unexpected)}')

    def test_release_version_parity_across_all_outputs(self):
        versions = json.loads((ROOT / 'site.json').read_text(encoding='utf-8'))['downloads']
        allowed_versions = set(versions.values())
        release_re = re.compile(r'https://github\.com/ezdesigns/eznest/releases/(?:download|tag)/v([^/"\s)]+)')
        for path in list(DIST.glob('*.html')) + list(DIST.glob('*.md')):
            for ver in release_re.findall(path.read_text(encoding='utf-8')):
                self.assertIn(ver, allowed_versions, f'stale release version v{ver} in {path.name}')
        index_md = (DIST / 'index.md').read_text(encoding='utf-8')
        self.assertIn(f"https://github.com/ezdesigns/eznest/releases/download/v{versions['windows']}/eznest-setup.exe", index_md)
        self.assertIn(f"https://github.com/ezdesigns/eznest/releases/download/v{versions['mac']}/eznest-shop-arm64-{versions['mac']}.pkg", index_md)
        self.assertIn(f"https://github.com/ezdesigns/eznest/releases/tag/v{versions['windows']}", index_md)

    def test_markdown_converter_invariants_and_boundary_cases(self):
        # No generated Markdown page should have link-punctuation spacing glitches or double spaces.
        for path in DIST.glob('*.md'):
            text = path.read_text(encoding='utf-8')
            self.assertNotRegex(text, r'\]\([^)]+\) [.,;:]', path.name)
            self.assertNotRegex(text, r'\]\([^)]+\)  +', path.name)
        cases = [
            ('<main><p>See <a href="about.html">about</a>.</p></main>',
             'See [about](https://eznest.jeezlabs.io/about.html).\n'),
            ('<main><p><a href="a.html">One</a> and <a href="b.html">two</a>, done.</p></main>',
             '[One](https://eznest.jeezlabs.io/a.html) and [two](https://eznest.jeezlabs.io/b.html), done.\n'),
            ('<main><p><span>Hello</span> <span>world</span></p></main>',
             'Hello world\n'),
            ('<main><a id="anchor">Plain anchor</a></main>',
             'Plain anchor\n'),
            ('<main><h1>Top</h1><h4>Sub</h4><script>alert(1)</script><style>.x{}</style><noscript>nojs</noscript><svg><text>svg</text></svg><p>Body</p></main>',
             '# Top\n\n#### Sub\n\nBody\n'),
            ('<html><body><p>Outside main</p></body></html>', ''),
        ]
        for snippet, expected in cases:
            with self.subTest(snippet=snippet):
                parser = Markdown()
                parser.feed(snippet)
                self.assertEqual(parser.render(), expected)

    def test_build_validation_and_product_name_parity(self):
        valid = {'productName': 'Acme Nest-2', 'downloads': {'windows': '1.2.3', 'mac': '1.2.3-beta.4'}}
        self.assertEqual(validate_settings(valid), ('Acme Nest-2', valid['downloads']))
        invalid_cases = [
            None, [], 'bad',
            {'productName': 'EZNest', 'downloads': ['windows', 'mac']},
            {'productName': 'EZNest', 'downloads': {'windows': '1.0.0'}},
            {'productName': 'EZNest', 'downloads': {'windows': '1.0.0', 'mac': '1.0.0', 'linux': '1.0.0'}},
            {'productName': 'EZNest', 'downloads': {'windows': 'v1.0.0', 'mac': '1.0.0'}},
            {'productName': 'EZNest', 'downloads': {'windows': '1.0.0-dev.1', 'mac': '1.0.0'}},
            {'productName': '', 'downloads': {'windows': '1.0.0', 'mac': '1.0.0'}},
            {'productName': '  EZNest', 'downloads': {'windows': '1.0.0', 'mac': '1.0.0'}},
            {'productName': 'EZ<Nest>', 'downloads': {'windows': '1.0.0', 'mac': '1.0.0'}},
        ]
        for bad in invalid_cases:
            with self.subTest(settings=bad):
                with self.assertRaises(ValueError):
                    validate_settings(bad)

        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / 'dist'
            stale = dest / 'stale-leftover.json'
            stale.parent.mkdir(parents=True)
            stale.write_text('{"stale": true}', encoding='utf-8')
            build_site(
                root=ROOT,
                dest=dest,
                settings={'productName': 'ShopNest', 'downloads': {'windows': '2.0.0-rc.1', 'mac': '2.0.0-rc.2'}},
                rebuild_figures=False,
            )
            self.assertFalse(stale.exists(), 'stale file should be pruned from dist/')
            self.assertTrue((dest / 'index.md').read_text(encoding='utf-8').startswith('# ShopNest — Nesting for print shops\n'))
            self.assertTrue((dest / 'llms.txt').read_text(encoding='utf-8').startswith('# ShopNest\n\n> '))
            self.assertIn('v2.0.0-rc.1/eznest-setup.exe', (dest / 'index.html').read_text(encoding='utf-8'))
            self.assertIn('v2.0.0-rc.2/eznest-shop-arm64-2.0.0-rc.2.pkg', (dest / 'index.html').read_text(encoding='utf-8'))

            # Unresolved placeholder in layout HTML fails fast at build time.
            bad_root = Path(tmp) / 'bad_root'
            bad_root.mkdir()
            for d in ('tokens', 'prototype'):
                shutil.copytree(ROOT / d, bad_root / d)
            (bad_root / 'layout').mkdir()
            for item in (ROOT / 'layout').iterdir():
                if item.is_file():
                    (bad_root / 'layout' / item.name).write_bytes(item.read_bytes())
            bad_index = bad_root / 'layout/index.html'
            bad_index.write_text(bad_index.read_text(encoding='utf-8') + '{{UNRESOLVED_TOKEN}}', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'UNRESOLVED_TOKEN'):
                build_site(
                    root=bad_root,
                    dest=Path(tmp) / 'bad_dist',
                    settings={'productName': 'EZNest', 'downloads': {'windows': '1.0.0', 'mac': '1.0.0'}},
                    rebuild_figures=False,
                )


if __name__ == '__main__':
    unittest.main()

