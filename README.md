# Outfit Painter — Selfie Social Society

Paint outfits directly on the actual in-game 3D avatar with the real texture
wrapped on it. Part of the Creator Suite (four external editors for expanding
the game).

## Run it
Open `index.html` in a browser — fully self-contained.

## Pipeline
1. Paint the outfit on the 3D avatar
2. Enter a unique outfit ID, display name, base tint and availability. Compare the same avatar in daylight and evening using **Compare lighting**.
3. Download the 2240 × 1120 wraparound PNG and its matching manifest entry.
4. Drop the PNG in the game repo's `assets/outfit-textures/`; append the JSON entry to the existing `manifest.json` outfits array (do not replace it).
5. Push — Vercel auto-deploys

## Rules
- Everyday casuals: monochrome (tint-ready), no `unlock` field (free)
- Seasonal/event outfits: `unlock: {type:"festival", season:...}` in the manifest
- Peg-shaped bodies: paint sleeves/pant legs as texture — never geometry

Game repo: `Kmberry1989/selsocsoc`

## Checks

`node --test tests/manifest.test.cjs` verifies the actual embedded validation and viewer source.

`python tests/outfit-pipeline.py` runs a disposable Chromium browser smoke test (requires Python Playwright with its Chromium installed, and Pillow). It verifies downloads and lighting if graphics are available. No live game data is written.

A draft texture can still be exported offline. Manifest export intentionally waits until the current game registry is loaded so that new IDs cannot silently collide. If WebGL is unavailable, texture/manifest editing continues without the 3D preview.
