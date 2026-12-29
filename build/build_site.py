#!/usr/bin/env python3
"""Build the static preview using only Python's standard library.

Only runtime assets enter dist; design notes, screenshots and build tools stay out.
site.json is the product-name setting for all generated HTML, including figures.
"""
import html
import json
from pathlib import Path
import re
import shutil
from xml.etree import ElementTree as ET

from build_figures import build_all as build_figures
from markdown import Markdown

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'dist'
VERSION_RE = re.compile(r'\d+\.\d+\.\d+(?:-(?:rc|beta|alpha)\.\d+)?')
PRODUCT_RE = re.compile(r'[A-Za-z0-9 -]+')
PLACEHOLDER_RE = re.compile(r'\{\{[A-Z0-9_]+\}\}')
FIRST_H1_RE = re.compile(r'(?m)^# ')


def validate_settings(settings):
    if not isinstance(settings, dict):
        raise ValueError('site.json must be a JSON object')
    versions = settings.get('downloads')
    if (not isinstance(versions, dict)
            or set(versions) != {'windows', 'mac'}
            or any(not isinstance(v, str) or not VERSION_RE.fullmatch(v) for v in versions.values())):
        raise ValueError('Pin a valid published version for each platform')
    product = settings.get('productName')
    if not isinstance(product, str) or not product.strip() or product != product.strip():
        raise ValueError('productName must be a non-empty trimmed string')
    # Restrict this build-time label because it is also used inside figure scripts.
    if not PRODUCT_RE.fullmatch(product):
        raise ValueError('productName may contain letters, numbers, spaces and hyphens')
    return product, versions


def build_site(root=ROOT, dest=DEST, settings=None, rebuild_figures=True):
    root = Path(root)
    dest = Path(dest)
    if settings is None:
        settings = json.loads((root / 'site.json').read_text(encoding='utf-8'))
    product, versions = validate_settings(settings)
    if rebuild_figures:
        build_figures(root)
    files = {
        'layout/index.html': 'index.html',
        'layout/eznest-first-nest.pdf': 'eznest-first-nest.pdf',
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
        'prototype/output-network.html': 'prototype/output-network.html',
    }
    files.update({str(p.relative_to(root)): str(p.relative_to(root))
                  for p in sorted((root / 'prototype/stills').iterdir())
                  if p.suffix in ('.webp', '.svg')})
    files.update({str(p.relative_to(root)): str(p.relative_to(root))
                  for p in sorted((root / 'prototype/output-art').rglob('*.png'))})
    written = set()
    for source, target in files.items():
        out = dest / target
        out.parent.mkdir(parents=True, exist_ok=True)
        if source.endswith('.html'):
            text = (root / source).read_text(encoding='utf-8').replace('EZNest', html.escape(product))
            text = text.replace('{{WINDOWS_VERSION}}', versions['windows']).replace('{{MAC_VERSION}}', versions['mac'])
            if source.startswith('layout/'):
                unresolved = PLACEHOLDER_RE.findall(text)
                if unresolved:
                    raise ValueError(f'{source}: unresolved placeholders {unresolved}')
                text = text.replace('../tokens/', 'tokens/').replace('../prototype/', 'prototype/')
            out.write_text(text, encoding='utf-8')
        elif source == 'layout/llms.txt':
            text = (root / source).read_text(encoding='utf-8').replace('EZNest', product)
            out.write_text(text, encoding='utf-8')
        else:
            shutil.copyfile(root / source, out)
        written.add(out.resolve())
    social_preview = dest / 'social-preview.webp'
    shutil.copyfile(root / 'prototype/stills/hero-nest-d.webp', social_preview)
    written.add(social_preview.resolve())
    for name in ('index', 'about', 'contact', 'privacy', '404'):
        parser = Markdown()
        parser.feed((dest / f'{name}.html').read_text(encoding='utf-8'))
        text = parser.render()
        if name == 'index':
            text = f'# {product} — Nesting for print shops\n\n' + FIRST_H1_RE.sub('## ', text, count=1)
        md_out = dest / f'{name}.md'
        md_out.write_text(text, encoding='utf-8')
        written.add(md_out.resolve())
    prompt, = re.findall(r'<pre id="setup-prompt">(.*?)</pre>', (dest / 'index.html').read_text(encoding='utf-8'), re.S)
    setup_out = dest / 'setup.txt'
    setup_out.write_text(html.unescape(prompt).strip() + '\n', encoding='utf-8')
    written.add(setup_out.resolve())
    robots_out = dest / 'robots.txt'
    robots_out.write_text(
        'User-agent: *\nDisallow: /prototype/\n\nSitemap: https://eznest.jeezlabs.io/sitemap.xml\n',
        encoding='utf-8',
    )
    written.add(robots_out.resolve())
    # This date records the content revision, not the date of each build.
    ET.register_namespace('', 'http://www.sitemaps.org/schemas/sitemap/0.9')
    ns = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
    sitemap = ET.Element(ns + 'urlset')
    for path in ('/', '/about', '/contact', '/privacy'):
        entry = ET.SubElement(sitemap, ns + 'url')
        ET.SubElement(entry, ns + 'loc').text = 'https://eznest.jeezlabs.io' + path
        ET.SubElement(entry, ns + 'lastmod').text = '2026-12-29' if path == '/' else '2026-12-10'
    sitemap_out = dest / 'sitemap.xml'
    ET.ElementTree(sitemap).write(sitemap_out, encoding='utf-8', xml_declaration=True)
    written.add(sitemap_out.resolve())
    # Remove any stale files left from previous builds without disrupting live writes.
    for existing in list(dest.rglob('*')):
        if existing.is_file() and existing.resolve() not in written:
            existing.unlink()
    for existing in sorted(dest.rglob('*'), reverse=True):
        if existing.is_dir() and not any(existing.iterdir()):
            existing.rmdir()
    print(f'Built site and agent documents in {dest}')


def main():
    build_site()


if __name__ == '__main__':
    main()

