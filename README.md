# Aras Type A walkthrough

A 3D home you can walk through in the browser, with two designs: **Show Unit** and **Walnut Café**.

**Open it here: https://maasdi.github.io/aras/**

A family project, not made by the developer. Sizes are close, not exact.

## What is in here

| Folder               | What it holds                                                           |
| -------------------- | ----------------------------------------------------------------------- |
| `src/`               | The website, written in TypeScript with [three.js](https://threejs.org) |
| `public/assets/`     | The finished 3D models and pictures that the website shows              |
| `model/`             | The Python tool that builds everything in `public/assets/`              |
| `scripts/`           | Small helpers: publish the site, shrink a 3D model, list the files      |
| `tests/`             | `unit/` checks single functions, `e2e/` clicks through the real page    |
| `.github/workflows/` | Checks that GitHub runs on every change                                 |

[docs/architecture.md](docs/architecture.md) explains how the parts work together and where to make
common changes.

## Work on the website

You need [Node.js](https://nodejs.org) 22.18 or newer.

```bash
npm install
npm run dev            # open the site while you edit
npm run check          # types, code style, unit tests and build
npm run test:browser   # opens the site in Chromium and uses it like a visitor
```

The browser tests need Chromium once: `npx playwright install chromium`. They take several minutes
on a computer without a graphics card.

## Work on the 3D home

You need Python 3.13. Blender comes with the install, as a Python package.

```bash
cd model
python3.13 -m venv .venv && source .venv/bin/activate
pip install -e '.[dev]'
pytest                                   # quick checks
python -m aras_model walnut-cafe --draft # rough result in model/build/draft
python -m aras_model walnut-cafe         # final result in public/assets
```

Other parts: `show-unit`, `bathroom`, `textures`, `surroundings`, `loading-plan` and `all`. A final
build works out how light falls on every surface, so it takes much longer than a draft.

## Publish

```bash
npm run deploy
```

This checks and builds the site, then puts it on the `gh-pages` branch, which GitHub Pages shows.
Commit your changes first.
