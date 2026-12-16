# Frontend

React 19 + Vite single-page app for Digital Asset Provenance (register, check, evidence page, public verify page, booth screen, the 3D "board").
It talks to the backend over HTTP; the login token is kept in `localStorage` and sent as an `Authorization` header, so the two can live on different domains.

## Run
```bash
npm install
npm run dev        # http://localhost:5173, proxies /api to the backend
npm run build      # production build into dist/
npm run lint       # oxlint
```

## Configuration (build-time, `VITE_*`)
| Variable | Meaning |
|---|---|
| `VITE_API_URL` | Public address of the backend as the browser sees it, no trailing slash. Empty in `npm run dev`. Template: `.env.example` |
| `VITE_ENABLE_MARK=0` | Hides the assistant |
| `VITE_SHOW_SAMPLES=1` | Shows the sample library on the dashboard |

The API address is baked in when the app is built, so change it and rebuild (on Vercel: change the variable and redeploy).

## Deploy
- **Vercel:** Root Directory `frontend`, framework Vite. `vercel.json` sets the build, the single-page-app rewrite (so `/booth`, `/board`, ... load on refresh), asset caching and security headers. See [../docs/DEPLOY_HF.md](../docs/deployment/DEPLOY_HF.md).
- **Docker / nginx:** `Dockerfile` builds the app and serves it with `nginx.conf`; used by the compose stacks in the repository root.

## Layout
`src/pages` screens, `src/components` shared UI (including `DigitalTwin/` and the evidence viewers), `src/api/client.js` the API client,
`src/data` measured results shown in the app, `src/assets` images.
