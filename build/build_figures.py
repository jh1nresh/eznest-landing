#!/usr/bin/env python3
"""Assembles single-file Colorfigures pages: core.js (unmodified, MIT) + embed.css + figure script (+ parts.json)."""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..')
core = open(os.path.join(R, 'vendor/colorfigures/core.js'), encoding='utf-8').read()
css = open(os.path.join(R, 'figures/src/embed.css'), encoding='utf-8').read()
embed = open(os.path.join(R, 'figures/src/embed.js'), encoding='utf-8').read()
NOTICE = """<!--
 Built with Colorfigures - https://april-zhu.com/colorfigures
 Copyright (c) 2026 April Zhu (Colorfigures; iso-glow)   Copyright (c) 2026 Tolga Cohce (iso-figure)   MIT License, see vendor/colorfigures/LICENSE
 The engine below is the unmodified core.js; the figure script and styles are EZNest DESIGN drafts (2026-10-27).
-->"""
def build(src, out, extra=None):
    js = open(os.path.join(R, 'figures/src', src), encoding='utf-8').read()
    if extra:
        for k, v in extra.items(): js = js.replace(k, v)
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
    open(os.path.join(R, out), 'w', encoding='utf-8').write(page)
    print('wrote', out, len(page)//1024, 'KB')
parts = open(os.path.join(H, 'parts.json')).read()
build('nesting.js', 'prototype/nesting.html', {'/*PARTS_JSON*/': parts})
if os.path.exists(os.path.join(R, 'figures/src/output.js')):
    build('output.js', 'prototype/output-handoff.html')
