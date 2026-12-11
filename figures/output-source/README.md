# OUTPUT walkthrough

Adapted from `ezdesigns/output`, `apps/web/app/experience/` on 2026-12-10:
`network-landing.tsx`, `landing-demo.ts`, `landing.module.css`,
`machine-illustration.tsx`, and `machine-illustration.module.css`.
The product owner requested reuse of these OUTPUT visuals on the Ez Nest site.

The eleven PNGs in `prototype/output-art/` are unchanged originals from OUTPUT's
public website. `assets.json` records their exact URLs, sizes, and SHA-256 hashes.
They are served by this website; visitors make no requests to OUTPUT for assets.

`figures/src/output-network.js` adapts the horizontal scene and six example jobs
to plain JavaScript. The full-width desktop layout stacks on mobile. It cycles
while visible, suspends offscreen/in hidden tabs, and respects reduced motion.
Previous/next controls allow manual exploration. Keyboard users can pause motion.
These are illustrated scenarios, not live job availability or production routing.

`output-network-data.js` is a static rendering of the original machine SVGs plus
story data. No React ships to visitors. To regenerate after changing the source:
set `OUTPUT_NODE_MODULES` and `NODE_PATH` to a development checkout's node_modules
containing React, ReactDOM, and esbuild; then run `node figures/output-source/export.cjs`.
The normal Python build consumes the checked-in static data and needs no npm install.
Do not commit `compiled.cjs` (temporary development output).
