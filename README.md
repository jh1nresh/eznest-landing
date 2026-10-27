# EZNest landing preview

**Status: draft. Not approved for release.**

The design package now builds into a working static website. It preserves the
OUTPUT visual style and Colorfigures illustrations, with responsive navigation,
FAQ, privacy information, and an explicitly closed test list. No signup data is
collected. Product naming and release approval remain separate decisions.

## Run locally

Python 3.10+ is the only build requirement; no Node packages or frontend framework
are needed.

```sh
python3 build/build_site.py
python3 -m http.server 4173 --bind 127.0.0.1 --directory dist
```

Open http://127.0.0.1:4173. The root of `dist/` is the website root. Build output is
ignored by Git; do not serve the repository itself as a public website.

## Edit

- `layout/index.html`, `layout/layout.css`, `layout/site.js`: landing and interactions.
- `layout/privacy.html`: preview-specific privacy notice.
- `site.json`: product name substituted into all built HTML, including animations.
- `figures/src/`: animation source and shell styling; build regenerates the tracked
  `prototype/*.html` from these files and the unchanged Colorfigures engine.
- `tokens/` and `prototype/stills/`: self-hosted font, styles, and synthetic images.

The build copies only runtime assets into `dist/`. No tracking, forms, backend,
or third-party resource requests are added. Reduced motion and disabled JavaScript
show still scenes; changing the motion preference unloads running animations.

## Verify

Install Playwright in your preferred Python environment (tested with 1.56.0), then:

```sh
python3 -m pip install playwright==1.56.0
python3 -m playwright install chromium
python3 build/build_site.py
python3 build/test_site.py
```

Alternatively, use an installed Chrome with `python3 build/test_site.py --channel chrome`.
Optional screenshots: `--screenshots /absolute/path/to/evidence`.

The test serves the built output on an ephemeral loopback port and closes its
server/browser afterward. It checks local assets and anchors, five viewport widths,
keyboard navigation, mobile menu, FAQ, privacy, animation controls and interrupted
replay, static fallbacks, live motion preferences, and absence of third-party requests.
Real iOS/Safari and low-end device performance are not covered by this Chromium check.

## Release boundaries

- Private repo. The product name "Ez Nest" and Ez Designs' consent are still undecided.
- No download, free, open-source, auto-update-verified, or macOS-support claims may be made from this package.
- All illustrations use synthetic shapes only ("Illustration with synthetic shapes. Not a measurement."). No customer or private sample data.
- This implementation does not deploy, create a hosting project, or change DNS.
- Test registration is deliberately closed until a destination and collection
  notice are supplied. Do not replace it with a pretend submission success.
- The preview includes `noindex` and `robots.txt`; these are crawler hints, not
  access controls. Keep previews local/private until separately approved.

See `README.design.md` for the original design package notes (a historical handoff,
including now-superseded placeholder and environment details),
`nesting-animation-script.md` for the storyboard, and `NOTICE` for third-party licenses.
