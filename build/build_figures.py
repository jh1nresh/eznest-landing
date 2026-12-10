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

    # OUTPUT's real horizontal walkthrough, without a React runtime.
    network = (root / 'figures/src/output-network.html').read_text(encoding='utf-8')
    css = (root / 'figures/output-source/landing.module.css').read_text(encoding='utf-8')
    css = '\n'.join(line for line in css.splitlines() if ':global' not in line and '@font-face' not in line)
    css += (root / 'figures/output-source/machine-illustration.module.css').read_text(encoding='utf-8')
    css += '''
html,body{margin:0;background:transparent}.surface{min-height:0;--output-green:#28704b;--output-green-wash:#eaf4ec}
.demo{padding:12px 6px 0}.scene{min-width:0}.storyControls{margin-top:20px;width:284px;max-width:100%}.currentExample{min-width:0;flex:1}
[data-running=false] *{animation-play-state:paused!important}
@media(max-width:799px){.contextBubble{visibility:visible;opacity:1}.fleetStage{gap:0}.transfer{margin:0;height:16px}.outputArt{min-height:100px;padding:0}.outputArt>img{width:100px;height:100px}.fleet{min-height:135px}.storyBrief{margin-bottom:16px}}
'''
    for marker, value in {
        '/*NETWORK_CSS*/': css,
        '/*NETWORK_DATA*/': (root / 'figures/src/output-network-data.js').read_text(encoding='utf-8'),
        '/*NETWORK_JS*/': (root / 'figures/src/output-network.js').read_text(encoding='utf-8'),
        '/*EMBED_JS*/': embed,
    }.items():
        network = network.replace(marker, value)
    (root / 'prototype/output-network.html').write_text(network, encoding='utf-8')


if __name__ == '__main__':
    build_all()

