# Deploying the React frontend (the part Streamlit Cloud cannot run)

Streamlit Cloud only executes `app.py`. The React dashboard in `frontend/` needs
two services of its own:

| Piece | What it is | Where it goes |
| --- | --- | --- |
| `frontend/` | static Vite build (`frontend/dist`) | Vercel (or Netlify) |
| `api.py` + `core.py` + `model/` + `data/` | Flask API over the KNN engine | Render (free tier) |

The frontend talks to the API through one variable, `VITE_API_URL`. Locally it is
empty (Vite proxies `/api` to `127.0.0.1:5000`); in the deployed build it points at
the hosted API.

## 1. API on Render — do this first, it gives you the URL

1. <https://render.com> → **Sign in with GitHub** and authorise the `CareerMatch` repo.
2. **New + → Blueprint** → pick `CareerMatch`. `render.yaml` in the repo pre-fills
   everything (Python, `pip install -r requirements-api.txt`,
   `gunicorn api:app --bind 0.0.0.0:$PORT --timeout 120`, health check `/api/health`).
3. It asks for **`CORS_ORIGINS`** — enter the Vercel URL from step 2, or
   `https://*.vercel.app` while you do not have the final name yet. Several
   origins can be listed separated by commas. `api.py` turns a `*` into the
   regular expression flask-cors expects; an exact URL needs no wildcard.
4. Deploy (~4 min: the repo carries ~48 MB of models and ESCO data). Open
   `https://<your-service>.onrender.com/api/health` — you should see `{"status":"ok"}`.

## 2. Frontend on Vercel

1. <https://vercel.com> → sign in with the same GitHub account → **Add New → Project**
   → import `CareerMatch`.
2. **Framework Preset:** Vite. **Root Directory:** change it to `frontend`
   (otherwise the build looks in the repo root and finds nothing).
   Build command `npm run build`, output directory `dist` — both already correct.
3. **Environment Variables → Add:** `VITE_API_URL` = the Render URL from step 1,
   e.g. `https://drishti-api.onrender.com` (no trailing slash).
4. Deploy. You get `https://<project>.vercel.app`.
5. Go back to Render → **Environment** → set `CORS_ORIGINS` to that exact Vercel URL
   (no wildcard) → **Save and Changes** to restart.

## 3. Check it

Open the Vercel URL in a private window. The three tabs load their option lists
(that means `/api/meta` got through CORS). Run one evaluation end to end. If the
page says *Engine not reachable*, the Render free instance has gone to sleep —
wait ~50 s for the cold start and reload, then check Render's logs.

## Notes

- Free Render instances sleep after ~15 min without traffic, so the **first** click
  after a quiet period takes 30–60 s. `--timeout 120` is set so it does not error out.
- `gunicorn` is Linux-only; locally keep running `python api.py` (it binds
  `127.0.0.1:5000`, and on a platform that sets `PORT` it binds `0.0.0.0:$PORT`).
- The model pickles were saved by an older scikit-learn; the version warnings in the
  Render log are harmless.
- `app.py` (Streamlit) is untouched by all of this and keeps running at
  <https://drishticareer.streamlit.app/>.

## Troubleshooting

- **The page loads but every tab is empty / "Engine not reachable" with a CORS
  error in the browser console** — Render's `CORS_ORIGINS` does not match the
  Vercel origin. Check it in *Environment*, and confirm from the machine:
  `curl -i -H "Origin: https://<your-project>.vercel.app" https://<api>/api/health`
  must return an `Access-Control-Allow-Origin` header for that origin. No such
  header = the value does not match, fix it and restart.
- **`Route / not found` from the API URL** — that is not this service. Render
  appends a suffix to the hostname when the name you asked for is taken
  (this repo's service came out as `drishti-api-19eg.onrender.com`); always use
  the URL shown on the service's own page.
