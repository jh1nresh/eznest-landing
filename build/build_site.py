#!/usr/bin/env python3
"""Build the static preview using only Python's standard library.

Only runtime assets enter dist; design notes, screenshots and build tools stay out.
site.json is the product-name setting for all generated HTML, including figures.
"""
import html
import json
from pathlib import Path
import shutil
import subprocess
import sys
from markdown import Markdown
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'dist'


def main():
    settings = json.loads((ROOT / 'site.json').read_text())
    product = settings['productName']
    versions = settings['downloads']
    import re
    if set(versions) != {'windows', 'mac'} or any(not isinstance(v, str) or not re.fullmatch(r'\d+\.\d+\.\d+(?:-(?:rc|beta|alpha)\.\d+)?', v) for v in versions.values()):
        raise ValueError('Pin a valid published version for each platform')
    if not isinstance(product, str) or not product.strip():
        raise ValueError('productName must be a non-empty string')
    # Restrict this build-time label because it is also used inside figure scripts.
    if any(c not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 -' for c in product):
        raise ValueError('productName may contain letters, numbers, spaces and hyphens')
    subprocess.run([sys.executable, str(ROOT / 'build/build_figures.py')], check=True)
    files = {
        'layout/index.html': 'index.html',
        'layout/privacy.html': 'privacy.html',
        'layout/about.html': 'about.html',
        'layout/contact.html': 'contact.html',
        'layout/404.html': '404.html',
        'layout/llms.txt': 'llms.txt',
        'layout/layout.css': 'layout.css',
        'layout/site.js': 'site.js',
        'layout/LICENSE-colorfigures.txt': 'LICENSE-colorfigures.txt',
        'tokens/tokens.css': 'tokens/tokens.css',
        'tokens/assets/Archivo.ttf': 'tokens/assets/Archivo.ttf',
        'tokens/assets/OFL.txt': 'tokens/assets/OFL.txt',
        'prototype/nesting.html': 'prototype/nesting.html',
        'prototype/output-handoff.html': 'prototype/output-handoff.html',
    }
    files.update({str(p.relative_to(ROOT)): str(p.relative_to(ROOT))
                  for p in (ROOT / 'prototype/stills').iterdir()
                  if p.suffix in ('.webp', '.svg')})
    for source, target in files.items():
        out = DEST / target
        out.parent.mkdir(parents=True, exist_ok=True)
        if source.endswith('.html'):
            text = (ROOT / source).read_text().replace('EZNest', html.escape(product))
            text = text.replace('{{WINDOWS_VERSION}}', versions['windows']).replace('{{MAC_VERSION}}', versions['mac'])
            if source.startswith('layout/'):
                text = text.replace('../tokens/', 'tokens/').replace('../prototype/', 'prototype/')
            out.write_text(text)
        else:
            shutil.copyfile(ROOT / source, out)
    shutil.copyfile(ROOT / 'prototype/stills/hero-nest-d.webp', DEST / 'social-preview.webp')
    for name in ('index', 'about', 'contact', 'privacy', '404'):
        parser = Markdown()
        parser.feed((DEST / f'{name}.html').read_text())
        text = parser.render()
        if name == 'index':
            text = '# EZNest — Nesting for print shops\n\n' + text.replace('# ', '## ', 1)
        (DEST / f'{name}.md').write_text(text)
    (DEST / 'robots.txt').write_text(
        'User-agent: *\nDisallow: /prototype/\n\nSitemap: https://eznest.jeezlabs.io/sitemap.xml\n')
    # This date records the content revision, not the date of each build.
    ET.register_namespace('', 'http://www.sitemaps.org/schemas/sitemap/0.9')
    ns = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
    sitemap = ET.Element(ns + 'urlset')
    for path in ('/', '/about', '/contact', '/privacy'):
        entry = ET.SubElement(sitemap, ns + 'url')
        ET.SubElement(entry, ns + 'loc').text = 'https://eznest.jeezlabs.io' + path
        ET.SubElement(entry, ns + 'lastmod').text = '2026-12-09'
    ET.ElementTree(sitemap).write(DEST / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
    print(f'Built site and agent documents in {DEST}')


if __name__ == '__main__':
    main()
