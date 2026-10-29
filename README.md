# EZNest landing

**Release target: Windows x64 public preview 1.0.0-rc.5.**

The design package now builds into a working static website. It preserves the
OUTPUT visual style and Colorfigures illustrations, with responsive navigation,
FAQ and privacy information. The landing links to the Windows installer on GitHub
and the OUTPUT account → shop → host pairing flow. No signup data is collected
by this static site. Source changes alone do not confirm release or deployment.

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

- Download target: [Windows x64 preview 1.0.0-rc.5](https://github.com/ezdesigns/eznest/releases/download/v1.0.0-rc.5/eznest-setup.exe).
  [Release notes and checksums](https://github.com/ezdesigns/eznest/releases/tag/v1.0.0-rc.5)
  must be publicly accessible before deploying this landing change.
- This installer is unsigned and uses manual upgrades. No signed automatic-update
  or Mac installer availability is claimed.
- [OUTPUT pairing](https://output.jeezlabs.io/outpost/ez-nest) binds the account,
  shop and host. Pair on the shop PC; activity and capacity sharing remain separate
  opt-ins. Account pairing does not imply job handoff or automatic inventory sync.
- All illustrations use synthetic shapes only ("Illustration with synthetic shapes.
  Not a measurement."). No customer or private sample data or measured performance claims.
- Actual RIP, printing and cutting compatibility still needs shop validation.
  OUTPUT's payment pilot uses devnet test tokens, not production printing.
- The build does not deploy, create a hosting project, or change DNS. Verify the
  public download checksum, landing links and production pairing separately;
  local static/browser checks do not prove the installed Windows end-to-end flow.
- The site retains `noindex` and `robots.txt`; these are crawler hints, not access controls.

See `README.design.md` for the original design package notes (a historical handoff,
including now-superseded placeholder and environment details),
`nesting-animation-script.md` for the storyboard, and `NOTICE` for third-party licenses.
