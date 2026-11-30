# BoloSakhi · ಬೋಲೋಸಖಿ

**Your Voice. Your Language. Better Healthcare.**

BoloSakhi is a multilingual, voice-first AI healthcare companion, built first for **Kannada-speaking patients** (with English and Hindi). It helps people, including elderly users and people new to smartphones, understand health information, prescriptions and lab reports in their own language. It speaks back to them, too.

> Built for the Scaler × Flow Hackathon, Round 2.

---

## Quick start

```bash
git clone <your-repo-url> bolosakhi
cd bolosakhi
docker compose up --build
```

Open **http://localhost:8080**. No API key is needed: without one, the app runs in **offline demo mode** with deterministic, curated answers.

### Enable live AI (optional)

```bash
cp .env.example .env
# edit .env:
#   AI_PROVIDER=anthropic
#   ANTHROPIC_API_KEY=sk-ant-...
docker compose up --build
```

The header badge switches from "Offline demo mode" to "Live AI". If live AI is requested but misconfigured (for example, a missing key), the app **still starts** in demo mode and shows a clear warning banner explaining why.

---

## Features

| Area | What it does |
|---|---|
| **Multilingual chat** | Kannada, English and Hindi; language selector; replies always in the chosen language; chat history stored in SQLite; clear-conversation button |
| **Voice assistant** | Large mic button; speech-to-text (Web Speech API, `kn-IN` / `en-IN` / `hi-IN`); replies spoken aloud with text-to-speech; visible *listening / thinking / speaking* states; stop-speaking button; clear text fallback when the browser or device lacks voice support |
| **Understand my prescription** | Upload a photo (JPG/PNG/WEBP) or PDF, or type the text. Extracts text (Tesseract OCR with Kannada + Hindi packs, or PDF text), recognises medicines, abbreviations (OD, BD, TDS, HS, SOS, AC, PC…) and dose patterns (1-0-1). **Never invents missing instructions**: it flags unreadable lines, unrecognised medicines and medicines with no written timing |
| **Understand my report** | Upload a PDF/text report, paste lines, or enter values manually. Parses value, unit and reference range; flags **LOW/HIGH only against the range printed on the report**; explains common tests (Hb, WBC, platelets, sugar, HbA1c, kidney, liver, lipids, thyroid, vitamins). Education is kept clearly apart from clinical interpretation |
| **Health education** | Fever, diabetes, high BP, dengue, anaemia and emergency warning signs, each covering symptoms, warning signs, prevention and when to seek care. All topics can be read aloud |
| **Healthcare navigation** | Appointment-preparation checklist, questions to ask your doctor (each can be sent to chat with one tap), medication reminders (daily time) and follow-up reminders (date), shown as in-app alerts, spoken alerts and optional browser notifications |

### Safety design

A **deterministic safety layer** runs *before* any AI provider, so it works even offline:

- **Emergency detection** (English, Kannada, Hindi and romanised forms): chest pain, breathing difficulty, stroke signs, seizures, heavy bleeding, poisoning, suicidal thoughts, and more. BoloSakhi replies immediately with *call 112 / 108* and highlights the message in red.
- **Medication-change requests** ("can I stop my tablet?") get a fixed reply: do not stop or change medicines; speak to your doctor or pharmacist.
- **Prescription requests** ("which medicine should I take?") are declined; BoloSakhi never prescribes.
- The live-AI system prompt repeats these rules, adds "never fabricate, state uncertainty", and requires answers in the chosen language in simple words.
- Lab flags come from a parser, not the model, so values are never invented or misread by AI.

---

## Architecture

```
┌──────────────────────────── Browser (mobile-first React app) ────────────────────────────┐
│  Header + language selector │ VoiceAssistant (Web Speech STT/TTS) │ ChatPanel            │
│  Prescription / Report / Education / Visit sheets │ RemindersSection (demo scheduler)     │
└───────────────────────────────────────┬──────────────────────────────────────────────────┘
                                        │  /api/*  (same origin)
                         ┌──────────────▼──────────────┐
                         │  nginx (frontend container) │  serves built SPA, proxies /api
                         └──────────────┬──────────────┘
                                        │
┌───────────────────────────────────────▼───────── FastAPI (backend container) ─────────────┐
│ routes/      chat · languages · documents (prescription, report) · reminders · education  │
│                │                                                                          │
│ services/ai/   safety.py ──► (emergency / med-change / prescribing guard, runs first)      │
│                factory.py ─► AIProvider (base.py)                                         │
│                               ├─ DemoProvider       deterministic, offline, curated        │
│                               └─ AnthropicProvider  Claude via official SDK, env-config    │
│                prompts.py    language-aware system prompts + medical safety rules          │
│ services/      text_extraction (pypdf, Tesseract OCR) · prescription_analyzer ·             │
│                report_parser · knowledge (medicines, abbreviations, lab tests) ·           │
│                education_data (topics, navigation; kn/en/hi)                               │
│ models/        Pydantic request/response schemas with validation                           │
│ database.py    SQLite: chat_messages, reminders  (Docker volume: bolosakhi-data)           │
└──────────────────────────────────────────────────────────────────────────────────────────┘
```

**Request flow (chat):** UI → `POST /api/chat` → Pydantic validation → safety layer (may answer directly) → provider from `factory.get_provider()` → reply stored in SQLite with the user message → JSON back → UI renders it and, when voice was used, speaks it.

**Provider abstraction.** `AIProvider` defines `chat`, `explain_prescription` and `explain_report`. Routes depend only on this interface. To add a provider (for example, a local model), implement the three methods and register it in `factory.py`.

**Live AI details.** `AnthropicProvider` uses the official `anthropic` SDK with model `claude-opus-5-5` (configurable through `ANTHROPIC_MODEL`). Prescription images and PDFs go to Claude directly as image/document blocks, so it can read handwriting that OCR misses, together with the OCR text. Server-side refusal fallback is enabled on supported models. Errors are mapped to clear HTTP responses: `503` for configuration problems (bad key, unknown model) and `502` for upstream failures.

### Project structure

```
.
├── docker-compose.yml          # frontend (nginx, :8080) + backend (FastAPI, :8000 internal)
├── render.yaml                 # Render Blueprint for the backend (Docker runtime)
├── DEPLOYMENT.md               # Render + Vercel deployment guide
├── .env.example                # placeholder configuration (no secrets)
├── backend/
│   ├── Dockerfile              # python:3.12-slim + tesseract (eng, kan, hin)
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py             # app, CORS, validation errors, health endpoint
│   │   ├── config.py           # environment-based settings
│   │   ├── database.py         # SQLite schema + connection helper
│   │   ├── models/schemas.py   # Pydantic models
│   │   ├── routes/             # chat, languages, documents, reminders, education, errors
│   │   └── services/
│   │       ├── ai/             # base, factory, demo_provider, anthropic_provider, prompts, safety
│   │       ├── knowledge.py    # medicines, abbreviations, lab parameters (kn/en/hi)
│   │       ├── education_data.py
│   │       ├── prescription_analyzer.py
│   │       ├── rate_limit.py   # per-IP limit for AI-backed endpoints
│   │       ├── report_parser.py
│   │       └── text_extraction.py
│   └── tests/test_api.py       # pytest suite (demo mode)
└── frontend/
    ├── Dockerfile              # node build → nginx
    ├── nginx.conf              # SPA + /api proxy
    ├── vercel.json             # Vercel build, SPA rewrite, security headers
    ├── public/logo.svg
    └── src/
        ├── App.tsx             # dashboard composition + voice/chat orchestration
        ├── api/                # typed API client + types
        ├── hooks/              # useSpeechRecognition, useSpeechSynthesis, usePersistentState
        ├── i18n/strings.ts     # UI strings in kn / en / hi
        └── components/         # Header, VoiceAssistant, ChatPanel, sheets, reminders, ui
```

---

## API

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | Status and active AI provider (with a warning if live AI is misconfigured) |
| GET | `/api/languages` | Supported languages and speech codes |
| POST | `/api/chat` | `{session_id, message, language}` → reply (with `is_emergency`) |
| GET / DELETE | `/api/chat/history?session_id=` | Read or clear the conversation |
| POST | `/api/prescription/explain` | multipart: `language`, `file?`, `text?` |
| POST | `/api/report/explain` | JSON: `{language, text?, parameters[]}` |
| POST | `/api/report/upload` | multipart: `language`, `file` |
| GET / POST | `/api/reminders` | List or create reminders (`medication` needs a time, `followup` needs a date) |
| PATCH / DELETE | `/api/reminders/{id}?session_id=` | Mark done, or delete |
| GET | `/api/education?language=` · `/api/education/{id}` | Health topics |
| GET | `/api/navigation?language=` | Appointment checklist and doctor questions |

Interactive API docs (Swagger UI) are at **http://localhost:8080/api/docs**.

---

## Local development (without Docker)

```bash
# backend
cd backend
python -m venv .venv && . .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload                  # http://localhost:8000
pytest -q                                      # run tests

# frontend (new terminal)
cd frontend
npm install
npm run dev                                    # http://localhost:5173 (proxies /api → :8000)
```

OCR of photos needs the `tesseract` binary on your PATH locally. The Docker image already includes it. Without it, prescription images fall back gracefully: typed text still works, and live AI reads images directly.

---

## Configuration

| Variable | Default | Description |
|---|---|---|
| `AI_PROVIDER` | `demo` | `demo` (offline) or `anthropic` (live Claude) |
| `ANTHROPIC_API_KEY` | *(empty)* | Required only for `anthropic` |
| `ANTHROPIC_MODEL` | `claude-opus-5-5` | Claude model ID |
| `APP_PORT` | `8080` | Host port for the web app |
| `CORS_ORIGINS` | `*` | Allowed origins for direct API access |
| `CORS_ORIGIN_REGEX` | *(empty)* | Optional regex for extra origins (e.g. Vercel previews) |
| `MAX_UPLOAD_MB` | `10` | Maximum upload size |
| `RATE_LIMIT_PER_MINUTE` | `60` | Per-IP limit on chat / prescription / report endpoints (`0` disables) |
| `DATABASE_PATH` | `/app/data/bolosakhi.db` | SQLite file (kept in a Docker volume) |
| `VITE_API_BASE` | *(empty)* | Frontend build-time API URL, only when the API is on another domain |

## Deployment

To deploy publicly (backend on Render with Docker, frontend on Vercel), see **[DEPLOYMENT.md](DEPLOYMENT.md)**. It covers step-by-step setup, every environment variable, SQLite persistence, and the production protections (upload limits, rate limiting, CORS, security headers).

## Browser notes

- **Voice input** uses the Web Speech API, which works best in Chrome or Edge (Android and desktop). Other browsers show a message and fall back to typing.
- **Spoken replies** need a voice for the language installed on the device. Kannada voices are common on Android but often missing on desktop. When none exists, BoloSakhi says so and shows the text instead.
- Microphone access needs `localhost` or HTTPS.

## Limitations

- Demo mode only answers the curated topics and says so honestly. It does not guess.
- Handwritten prescriptions are usually not readable by OCR. BoloSakhi flags this; live AI does better.
- Reminders are a demonstration. They fire while the page is open, not as background push notifications.

## Disclaimer

BoloSakhi provides general health education only. It is **not** a medical device, does not diagnose or prescribe, and does not replace a doctor. In an emergency in India, call **112** or **108**.
