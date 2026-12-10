#!/usr/bin/env python3
"""Assembles single-file Colorfigures pages: core.js (unmodified, MIT) + embed.css + figure script (+ parts.json)."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
NOTICE = """<!--
 Built with Colorfigures - https://april-zhu.com/colorfigures
 Copyright (c) 2026 April Zhu (Colorfigures; iso-glow)   Copyright (c) 2026 Tolga Cohce (iso-figure)   MIT License, see vendor/colorfigures/LICENSE
 The engine below is the unmodified core.js; the figure script and styles are EZNest DESIGN drafts (2026-10-27).
-->"""


def build_all(root=ROOT):
    root = Path(root)
    core = (root / 'vendor/colorfigures/core.js').read_text(encoding='utf-8')
    css = (root / 'figures/src/embed.css').read_text(encoding='utf-8')
    embed = (root / 'figures/src/embed.js').read_text(encoding='utf-8')
    parts = (root / 'build/parts.json').read_text(encoding='utf-8')

    def assemble(src, out, extra=None):
        js = (root / 'figures/src' / src).read_text(encoding='utf-8')
        if extra:
            for k, v in extra.items():
                js = js.replace(k, v)
        page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>EZNest figure</title>
{NOTICE}
<style>{css}</style></head>
<body>
<noscript><p style="font:15px Arial;padding:16px">This animation needs JavaScript. A still of each step is shown on the page around it.</p></noscript>
<script>
{core}
</script>
<script>
{js}
{embed}
</script>
</body></html>
"""
        (root / out).write_text(page, encoding='utf-8')
        print('wrote', out, len(page) // 1024, 'KB')

    assemble('nesting.js', 'prototype/nesting.html', {'/*PARTS_JSON*/': parts})
    if (root / 'figures/src/output.js').exists():
        assemble('output.js', 'prototype/output-handoff.html')


if __name__ == '__main__':
    build_all()
