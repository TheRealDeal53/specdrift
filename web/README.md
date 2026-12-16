# SpecDrift web

Next.js (App Router) interface for the SpecDrift job service.

```bash
npm install
npm run dev          # http://localhost:3000, proxies /api to http://localhost:8080
```

Point it at another service with `SPECDRIFT_API=http://host:8080 npm run dev` (for `npm run build`
the variable must be set at build time, since rewrites are compiled in).

| Route | What |
|---|---|
| `/` | projects and recent scans |
| `/projects/new` | pick a PyPI package and two releases, upload or paste docs |
| `/projects/[name]` | run scans, scan history, stored docs, settings |
| `/scans/[id]` | live progress, results with old/new output, fixes to approve, API changes, export |
| `/system` | worker pool, Python interpreters, failed scans with retry |
| `/pypi/[name]` | route handler: release list from PyPI for the version pickers |

Pages are thin server components; the data views are client components polling the REST API
(`src/lib/api.ts` has the typed client).
