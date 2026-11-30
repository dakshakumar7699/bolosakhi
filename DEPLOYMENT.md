# Deploying BoloSakhi

Two supported setups. Both keep **demo mode** as the default: no API key is needed to go live.

| Setup | Frontend | Backend | When to use |
|---|---|---|---|
| **A. Split hosting** (recommended for the hackathon) | Vercel (static Vite build) | Render (Docker web service) | Free public URL, HTTPS on both, no server to manage |
| **B. Single host** | nginx container | FastAPI container | Any VM or host with Docker: `docker compose up -d --build` |

---

## A. Render (backend) + Vercel (frontend)

### 1. Backend on Render

The backend **must use Render's Docker runtime**. Tesseract OCR (with the Kannada and Hindi language packs) is an `apt` system package, which Render's native Python runtime can't install. The repository's [`backend/Dockerfile`](backend/Dockerfile) already handles this.

1. Render dashboard → **New → Blueprint** → select the `bolosakhi` GitHub repository. Render reads [`render.yaml`](render.yaml) and creates the `bolosakhi-api` web service (Docker, Singapore region, health check `/api/health`).
2. When prompted for the `sync: false` variables, enter:

   | Variable | Value |
   |---|---|
   | `CORS_ORIGINS` | your Vercel URL, e.g. `https://bolosakhi.vercel.app` (fill it in after step 2 if you don't know it yet) |
   | `CORS_ORIGIN_REGEX` | optional, to allow Vercel preview URLs: `^https://bolosakhi-[a-z0-9-]+\.vercel\.app$` (leave empty otherwise) |
   | `ANTHROPIC_API_KEY` | leave **empty** for demo mode, or paste your key for live AI |

3. Deploy. When it is live, open `https://<your-service>.onrender.com/api/health`. It should return `"status": "ok"` and `"active": "demo"`.

*Manual setup instead of a Blueprint:* New → Web Service → this repo → Runtime **Docker**, Root/Docker context `backend`, Dockerfile path `backend/Dockerfile`, Health check path `/api/health`, then add the environment variables below.

### 2. Frontend on Vercel

1. Vercel → **Add New → Project** → import the `bolosakhi` repository.
2. Set **Root Directory** to `frontend`. Vercel detects Vite, and [`frontend/vercel.json`](frontend/vercel.json) sets the install command (`npm ci`), build command (`npm run build`) and output directory (`dist`), plus security headers and the single-page-app rewrite.
3. Under **Environment Variables** (Production *and* Preview), add:

   | Variable | Value |
   |---|---|
   | `VITE_API_BASE` | your Render URL, e.g. `https://bolosakhi-api.onrender.com` (no trailing slash needed) |

   Vite embeds this into the JavaScript **at build time**, so redeploy after changing it. It is public by design, so never put secrets in `VITE_*` variables.

   **If it's missing, the Vercel build fails on purpose** with "VITE_API_BASE is not set". Without it the site would call `/api` on Vercel itself, get HTML pages back, and be unable to work. Adding the variable *after* a build has no effect until you redeploy.
4. Deploy, then set `CORS_ORIGINS` on Render to the final Vercel URL if you haven't already. Render redeploys automatically.

### 3. Turn on live AI (optional)

On Render, set `AI_PROVIDER=anthropic` and `ANTHROPIC_API_KEY=<your key>` (as a secret), then redeploy. The header badge changes to "Live AI". If the key is missing or wrong, the app keeps running in demo mode and `/api/health` shows the reason.

---

## Environment variables

### Backend (Render, or `.env` for docker compose)

| Variable | Default | Production value | Secret? |
|---|---|---|---|
| `AI_PROVIDER` | `demo` | `demo`, or `anthropic` for live AI | no |
| `ANTHROPIC_API_KEY` | empty | your key (only with `anthropic`) | **yes** |
| `ANTHROPIC_MODEL` | `claude-opus-5-5` | leave as is | no |
| `CORS_ORIGINS` | `*` | your exact frontend URL(s), comma-separated | no |
| `CORS_ORIGIN_REGEX` | empty | optional, for preview URLs | no |
| `MAX_UPLOAD_MB` | `10` | `10` | no |
| `RATE_LIMIT_PER_MINUTE` | `60` | `60` (per client IP, AI endpoints; `0` disables) | no |
| `DATABASE_PATH` | `/app/data/bolosakhi.db` | leave as is (point at the disk mount if you add one) | no |
| `PORT` | `8000` | set automatically by Render, so don't set it yourself | no |

### Frontend (Vercel, build time)

| Variable | Value |
|---|---|
| `VITE_API_BASE` | backend URL for split hosting; leave **unset** for docker compose (same origin through nginx) |

---

## Persistence (SQLite)

Chat history and reminders live in a SQLite file at `DATABASE_PATH`.

- **Render free plan:** the filesystem is **ephemeral**. Data is wiped on every redeploy and restart (including after the service spins down when idle). The app works normally; history and reminders just don't survive. This is fine for a demo.
- **Keeping data:** use a paid Render instance and uncomment the `disk:` block in `render.yaml` (mounted at `/app/data`). A Render service with a disk runs as a single instance and can't use zero-downtime deploys. *Not yet verified:* the container runs as a non-root user (`appuser`), so check that the mounted disk is writable on first deploy (`/api/health` works, and a chat message saves). If it isn't, change the disk ownership in an entrypoint script.
- **docker compose:** data is kept in the `bolosakhi-data` named volume.

The app needs no other storage. Uploaded prescriptions and reports are processed in memory and never saved.

---

## Production behaviour already built in

- **Uploads:** JPG, PNG, WEBP, PDF and TXT only. The file's signature is checked, not just its declared type. Size is capped at `MAX_UPLOAD_MB`: oversized requests are rejected from `Content-Length` before parsing, and the file is read in bounded chunks.
- **Live AI image size:** phone photos above the API's 5 MB image limit are downscaled automatically before they're sent.
- **Rate limiting:** per client IP on `/api/chat`, `/api/prescription/explain`, `/api/report/*`, returning `429` with `Retry-After`. Uvicorn trusts `X-Forwarded-For` from the platform proxy so that each user is counted separately.
- **CORS:** only the listed origins (plus the optional regex), only the methods the app uses, and only the `Content-Type` header. No cookies or credentials are used.
- **Errors:** validation errors return readable `422` messages; AI configuration problems return `503` and upstream AI failures `502`, with no stack traces or keys in responses.
- **Secrets:** read only from environment variables. `.env` is git-ignored; both `.env.example` files contain placeholders only.
- **Headers (Vercel):** `nosniff`, `X-Frame-Options: DENY`, a strict referrer policy, and `Permissions-Policy` that allows the microphone for the app itself only.

## Known limitations

- **Render free plan cold starts:** the service sleeps after about 15 minutes idle, and the first request afterwards can take around a minute while the container starts. Open the site a minute before a demo.
- The rate limiter is in-memory and per process, which is correct for the single-instance setup here. Use a shared store (for example Redis) if you scale to several instances.
- Session IDs are random per browser and there are no user accounts. Anyone with a session ID could read that session's chat, and IDs are unguessable UUIDs. Add authentication before storing real patient data.
- In live AI mode, messages and uploaded documents are sent to Anthropic's API. Add a privacy notice and consent step before real patient use (India's DPDP Act).
