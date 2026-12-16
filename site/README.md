# SpecDrift public site

Live at <https://specdrift-nine.vercel.app>. A static Next.js export: every page and the scan data are served from Vercel's CDN, and nothing a visitor pastes leaves their browser.

- `/check`: static upgrade check of pasted code against the API changes measured between releases (`lib/check.ts`)
- `/explore`: every scanned documentation example with both releases' output, its verdict and verified repairs
- `/run`: how to run the full engine locally

## Develop

```bash
npm install
npm run dev        # http://127.0.0.1:3210
```

## Refresh the data

`public/data/<library>.json` is built from the engine's scan reports in `eval/<library>/report.json`:

```bash
npm run data       # needs engine/.venv
```

## Deploy

Every push to `main` that touches `site/` or `vercel.json` deploys to production (see `vercel.json` at the repository root).
