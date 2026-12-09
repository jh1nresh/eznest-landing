"""Validate published content formats and consistency, without external calls."""
from datetime import date
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import unittest
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

DIST = Path(__file__).resolve().parents[1] / 'dist'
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
    def test_release_links_match_the_pinned_platforms(self):
        versions = json.loads((DIST.parent / 'site.json').read_text())['downloads']
        page = (DIST / 'index.html').read_text()
        for platform, asset in [('windows', 'eznest-setup.exe'), ('mac', f"eznest-shop-arm64-{versions['mac']}.pkg")]:
            self.assertIn(f"https://github.com/ezdesigns/eznest/releases/download/v{versions[platform]}/{asset}", page)
        self.assertNotIn('{{WINDOWS_VERSION}}', page)
        self.assertNotIn('{{MAC_VERSION}}', page)
        self.assertIn('https://output.jeezlabs.io/waitlist', page)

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
        self.assertEqual(schema['name'], 'EZNest')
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
        self.assertTrue(text.startswith('# EZNest\n\n> '))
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


if __name__ == '__main__':
    unittest.main()
