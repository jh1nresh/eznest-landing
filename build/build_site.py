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

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'dist'


def main():
    product = json.loads((ROOT / 'site.json').read_text())['productName']
    if not isinstance(product, str) or not product.strip():
        raise ValueError('productName must be a non-empty string')
    # Restrict this build-time label because it is also used inside figure scripts.
    if any(c not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 -' for c in product):
        raise ValueError('productName may contain letters, numbers, spaces and hyphens')
    subprocess.run([sys.executable, str(ROOT / 'build/build_figures.py')], check=True)
    files = {
        'layout/index.html': 'index.html',
        'layout/privacy.html': 'privacy.html',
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
                  for p in (ROOT / 'prototype/stills').glob('*.webp')})
    for source, target in files.items():
        out = DEST / target
        out.parent.mkdir(parents=True, exist_ok=True)
        if source.endswith('.html'):
            text = (ROOT / source).read_text().replace('EZNest', html.escape(product))
            if source.startswith('layout/'):
                text = text.replace('../tokens/', 'tokens/').replace('../prototype/', 'prototype/')
            out.write_text(text)
        else:
            shutil.copyfile(ROOT / source, out)
    (DEST / 'robots.txt').write_text('User-agent: *\nDisallow: /\n')
    print(f'Built {len(files) + 1} static files in {DEST}')


if __name__ == '__main__':
    main()
