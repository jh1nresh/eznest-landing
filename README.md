# EZNest landing

**Windows and Mac downloads are prepared for the rc.12 testing previews.**
Hold merge and deployment until the official rc.12 Windows and Mac assets are
published and their checksums are verified. Do not point the live site at
unpublished installers.

After each deployment, verify the public installer links and checksums, then
download the sample PDF from the live site. Use a trusted test file on Windows
and synthetic files only on Mac. Check the live OUTPUT waitlist separately.
An HTTP success alone does not verify signup delivery or storage.

Download versions now live in `site.json → downloads`. Change that one setting
for a reviewed published release. The build creates the links, and CI checks
that the HTML and Markdown agree. Pin Mac separately until its own acceptance passes.
The Windows launch adds update notices and manual installer links; it does not
claim unsigned one-click installation or production job routing through OUTPUT.

The design package now builds into a working static website. It preserves the
OUTPUT visual style and Colorfigures illustrations, with responsive navigation,
FAQ and privacy information. The landing links to the Windows and Mac installers on GitHub
and the optional OUTPUT early access waitlist. No signup data is collected
by this static site. Source changes alone do not confirm release or deployment.

The Mac shop client opens its own native desktop window from Applications.
It retains the existing shared background service; quitting the app does not
stop that service. The Windows release includes nest-complete feedback, bottom-left Help and Feedback,
and preservation of irregular source cut paths. It retains automatic startup after
sign-in for new local installs and the installer checks for shop identity, browser
membership, stock and saved uploads. Windows remains an unsigned manual-install testing preview.

Use the same [OUTPUT waitlist](https://output.jeezlabs.io/waitlist?from=eznest-site)
link everywhere. The source label identifies this site only. Never append shop,
installation or visitor IDs. Joining is separate from pairing a host, sharing
inventory, placing an order or starting a print.

## Run locally

Python 3.10+ builds the static content. Node.js 22+ runs the dependency-free HTTP
handlers and local negotiation checks. No npm packages or frontend framework are needed.

```sh
python3 build/build_site.py
PORT=4173 node build/serve_site.cjs
```

Open http://127.0.0.1:4173. The adapter uses the configured Vercel routes and real
function handlers. A plain static server can preview the HTML but cannot verify
content negotiation or the fallback status. Build output is ignored by Git;
do not serve the repository itself as a public website.

## Edit

- `layout/index.html`, `layout/layout.css`, `layout/site.js`: landing and interactions.
- `layout/about.html`, `layout/contact.html`, `layout/privacy.html`: public information pages.
- `layout/llms.txt`: agent guidance in the llms.txt file-list format.
- `api/`, `lib/representation.js`, `vercel.json`: homepage HTML/Markdown negotiation and real 404 fallback.
- `site.json`: product name substituted into all built HTML, including animations.
- `figures/src/`: animation source and shell styling; build regenerates the tracked
  `prototype/*.html` from these files and the unchanged Colorfigures engine.
- `tokens/` and `prototype/stills/`: self-hosted font, styles, and synthetic images.
- `figures/output-source/` and `prototype/output-art/`: OUTPUT's horizontal
  walkthrough source and unchanged original illustrations. The plain-JavaScript
  adaptation cycles through six example jobs. See its README for provenance and
  optional regeneration; the normal build needs no React or npm packages.

The build copies only runtime assets into `dist/`. The HTTP handlers only read
built homepage/error content; they collect no submissions and call no external services.
No tracking, forms or third-party resource requests are added. Reduced motion and disabled JavaScript
show still scenes; changing the motion preference unloads running animations.

## Verify

Install Playwright in your preferred Python environment (tested with 1.56.0), then:

```sh
python3 -m pip install playwright==1.56.0
python3 -m playwright install chromium
python3 build/build_site.py
python3 build/test_agent_content.py
node --test build/test_http.cjs
python3 build/test_site.py
```

Alternatively, use an installed Chrome with `python3 build/test_site.py --channel chrome`.
Optional screenshots: `--screenshots /absolute/path/to/evidence`.

The test serves the built output on an ephemeral loopback port and closes its
server/browser afterward. It checks local assets and anchors, five viewport widths,
keyboard navigation, mobile menu, FAQ, privacy, animation controls and interrupted
replay, static fallbacks, live motion preferences, and absence of third-party requests.
Real iOS/Safari and low-end device performance are not covered by this Chromium check.

The top navigation links to Help, About, and Leave feedback. The hero keeps the
main Download button. The nesting illustration loops while visible; OUTPUT's
walkthrough cycles and offers previous/next examples. Both have keyboard-accessible
pause controls and static fallbacks for reduced motion. Illustrations are examples,
not live shop availability or measured material savings.

## Agent discovery and public verification

The homepage returns HTML by default, or Markdown when preferred by `Accept`.
Both variants use `Vary: Accept` and `Cache-Control: no-store` to prevent mixed
cached representations. Quality values, wildcards, explicit exclusions and
unsupported types (406) are tested. Unknown paths return 404 in HTML or Markdown,
with links to llms.txt and the sitemap; GET and HEAD are supported.

`/index.md`, `/about.md`, `/contact.md` and `/privacy.md` are generated from the
same main-body HTML as the human pages. `/about`, `/contact` and `/privacy` are
canonical aliases; existing `.html` links keep working. `/llms.txt`,
`/sitemap.xml`, `/robots.txt` and `/social-preview.webp` are public static files.
The sitemap lists only the four canonical public information pages. Update its
content revision date in `build/build_site.py` when those pages change; builds
do not substitute today's date. Prototype illustrations stay outside the sitemap.

After a separately authorized deployment, verify the actual hosting routes and
final headers/bodies, including unknown nested paths:

```sh
python3 build/verify_public.py https://eznest.jeezlabs.io
curl -sS -L -i -H 'Accept: text/markdown' https://eznest.jeezlabs.io/
curl -sS -L -i -H 'Accept: text/html' https://eznest.jeezlabs.io/
curl -sS -L -i -H 'Accept: text/markdown' https://eznest.jeezlabs.io/__ora-404-probe
```

Local HTTP tests exercise the real handlers through a routing adapter; they do
not prove Vercel packaging, CDN behavior or deployment. Public verification must
pass after deployment before claiming that the live audit failures are fixed.
The `codex/agent-readiness` branch disables automatic Vercel deployments so its
PR can be reviewed without publishing a preview. Other branches keep their
existing deployment behavior; merge and deployment need separate authorization.

Organization contactPoint/PostalAddress are intentionally absent: no verified
public email, phone or postal address was supplied. Contact uses the existing
public GitHub issue tracker without promising confidential support. Search
ranking and a new Is Agentic score require indexing and an external audit;
metadata cannot guarantee either. No pricing, ratings or production-readiness
claims are invented for structured data.

Format references: [content negotiation](https://acceptmarkdown.com/guides/accept-parsing),
[llms.txt](https://llmstxt.org/), [sitemap XML](https://www.sitemaps.org/protocol.html),
[SoftwareApplication](https://schema.org/SoftwareApplication),
[Vercel routing](https://vercel.com/docs/project-configuration/vercel-json).

## Release boundaries

- Download target: [Windows x64 preview 1.0.0-rc.12](https://github.com/ezdesigns/eznest/releases/download/v1.0.0-rc.12/eznest-setup.exe).
  [Release notes and checksums](https://github.com/ezdesigns/eznest/releases/tag/v1.0.0-rc.12)
  must be publicly accessible before deploying this landing change. Do not invent
  checksums for an unpublished release.
- Windows is unsigned and uses manual upgrades. The Mac package must be Developer ID signed, notarized and accepted at its exact final checksum before publication.
- Mac preview is limited to new Apple Silicon/macOS 26 test installations, loopback access and synthetic files, with updates kept off. Reboot/logout, broader upgrades, rollback, interruption recovery, native updater handoff and normal uninstall remain unverified. The persistent system service is disclosed. The owner approved this reduced preview contract on 2026-10-30; no production-shop readiness is implied.
- Mac asset: `eznest-shop-arm64-1.0.0-rc.12.pkg` in the rc.12 release. Do not deploy a link until that exact reviewed asset is publicly downloadable.
- [Optional OUTPUT pairing](https://output.jeezlabs.io/outpost/ez-nest) binds the account,
  shop and host. Pair on the host computer; activity and capacity sharing remain separate
  opt-ins. Account pairing does not imply job handoff or automatic inventory sync.
- All illustrations use synthetic shapes only ("Illustration with synthetic shapes.
  Not a measurement."). No customer or private sample data or measured performance claims.
- Actual RIP, printing and cutting compatibility still needs shop validation.
  OUTPUT's payment pilot uses devnet test tokens, not production printing.
- The build does not deploy, create a hosting project, or change DNS. Verify the
  public download checksum, landing links and production pairing separately;
  local static/browser checks do not prove the installed end-to-end flow on either platform.
- The four public information pages allow indexing; `robots.txt` excludes only
  `/prototype/`. Crawler hints are not access controls.

See `README.design.md` for the original design package notes (a historical handoff,
including now-superseded placeholder and environment details),
`nesting-animation-script.md` for the storyboard, and `NOTICE` for third-party licenses.

