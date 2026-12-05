# FRAUD SHIELD AI
**AI-Powered Scam Detection & Real-Time Protection Platform**  
*PromptWars x Quad AI — Bengaluru | Hackathon Edition*  

> **"Spot It. Stop It. Before It Costs Anything."**  
> Tagline: *Your Digital Safety Companion*

Fraud Shield AI helps students, elderly users, first-time smartphone users, and job seekers recognize digital arrest scams, fake police/CBI calls, bank KYC phishing, suspicious URLs, courier scams, and emergency impersonation attempts early — with plain-language explanations and honest, evidence-backed reasoning.

---

## Architecture

1. **Android App (`android/`)** — Kotlin + Jetpack Compose + `CallScreeningService`
   - Real-time incoming call screening via Android's supported `CallScreeningService` & `RoleManager.ROLE_CALL_SCREENING`
   - Local-only contact verification (`READ_CONTACTS` optional), public official helpline matching, and community scam report lookup
   - Share-to-Fraud-Shield (`ACTION_SEND`) from WhatsApp / SMS / messaging apps
   - Offline deterministic fallback + optional FastAPI backend integration
2. **React Web Dashboard (`frontend/`)** — React + Vite + Tailwind CSS v4 + Recharts + Lucide Icons
   - 12+ pages: Landing, Dashboard (real database metrics only), Phone Number Lookup (Caller Information Screen), Scan Message/SMS, Scan URL, Scan Email, Screenshot Analysis, Audio & Voice Check, Hackathon Demo Mode, Scam Reports, Scan History, Safety Education, Settings & Permissions
3. **Python FastAPI Backend (`backend/`)** — FastAPI + Pydantic + SQLite + Google Gemini SDK (`google-genai`)
   - Central structured JSON AI analysis engine
   - Documented deterministic risk scoring (`0–100`)
   - Honest `heuristic_fallback` mode when `GEMINI_API_KEY` is not set (and honest HTTP 503 errors for multimodal-only endpoints)

---

## Project Structure

```text
fraud-shield-ai/
  android/                  # Kotlin + Jetpack Compose + CallScreeningService project
  backend/                  # FastAPI + Pydantic + SQLite + Gemini AI engine
    app/
      models/               # SQLite persistence (scans, scam_reports)
      routes/               # /api/analyze/*, /api/history, /api/reports, /api/demo, /api/health
      schemas/              # Pydantic request/response models
      services/             # Gemini engine, deterministic scoring, static URL & phone analyzers
    tests/                  # Pytest suite (15 automated tests)
  frontend/                 # React + Vite + Tailwind CSS dashboard
    src/
      components/           # ShieldLogo, Layout, AnalysisResultCard
      pages/                # All web dashboard & scanner pages + Demo Mode
      services/             # Backend API client
  docs/                     # Android setup & Scoring/AI ethics documentation
  .env.example
  .gitignore
```

---

## Setup & Running Locally

### Authentication & Email Verification
- Registration, login, logout, profile updates, OTP email verification, and password reset are implemented by the FastAPI backend.
- Set `AUTH_SECRET_KEY` to a strong random value in production.
- Configure Gmail API OAuth (`GMAIL_OAUTH_CLIENT_ID`, `GMAIL_OAUTH_CLIENT_SECRET`, and `GMAIL_OAUTH_REFRESH_TOKEN`) for HTTPS-based delivery; when those are present, Gmail API takes precedence over SMTP.
- Alternatively, set the `SMTP_*` variables to use SMTP. Without a configured sender, the app reports unconfigured email mode and will not claim that an email was delivered.

### 1. Configure Environment Variables
Copy `.env.example` to `.env` inside `fraud-shield-ai/`:
```bash
cp .env.example .env
```
Add your Google Gemini API key if available (`GEMINI_API_KEY=...`). Never commit `.env`.

### 2. Run the FastAPI Backend
```bash
cd fraud-shield-ai/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
API docs available at `http://localhost:8000/docs`.

### 3. Run the React Frontend
```bash
cd fraud-shield-ai/frontend
npm install
npm run dev
```
Open `http://localhost:5173`. Vite proxies `/api/*` requests to `http://127.0.0.1:8000` automatically.

### 4. Run Automated Tests
```bash
cd fraud-shield-ai/backend
.venv/bin/pytest -v
```

### 5. Build & Install the Android App
See [`docs/ANDROID_SETUP.md`](docs/ANDROID_SETUP.md) for opening `fraud-shield-ai/android` in Android Studio, granting `ROLE_CALL_SCREENING`, and physical device requirements.

---

## Hackathon 2-Minute Demo Flow

1. Open **Hackathon Demo Mode** (`/demo` in the web dashboard).
2. Run the 7 clearly labelled simulated scenarios live against the backend:
   - Fake CBI / Digital Arrest Call
   - Bank KYC Scam Message
   - Fake Courier SMS
   - Suspicious Job Offer
   - Fake Investment Promise
   - AI-Cloned Relative Emergency Message (demonstrates content suspicion vs. deepfake uncertainty)
   - Suspicious Website URL (demonstrates HTTPS != safe)
3. Open **Caller & Phone Lookup** (`/phone-lookup`) to demonstrate:
   - Official Helpline (`1930` -> Verified)
   - Unsaved Harmless Number (`+91 91234 56789` -> `LOW` risk, `UNKNOWN` identity, **never** labelled a scam)
   - Unverified Authority Claim (`+91 90000 11111` claiming `CBI` -> `HIGH` risk, `UNVERIFIED` identity)
4. Open **Dashboard** (`/dashboard`) and **Scan History** (`/history`) to show real persisted scans.

---

## Deployment

### Frontend (Vercel)
- Root Directory: `fraud-shield-ai/frontend`
- Build Command: `npm run build`
- Output Directory: `dist`
- Environment Variable: `VITE_API_BASE_URL=https://your-backend-url`
- `frontend/vercel.json` is preconfigured for React Router SPA rewrites.

### Backend (Render / Railway / Fly.io)
- Root Directory: `fraud-shield-ai/backend`
- Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Environment Variables: `GEMINI_API_KEY`, `CORS_ORIGINS=https://your-vercel-app.vercel.app`

---

## What Was Tested vs. What Requires External Credentials / Hardware
- **Verified in this workspace**:
  - Backend pytest suite (`15 passed` in `backend/tests/test_api.py`).
  - Live Uvicorn HTTP smoke test (`/api/health`, `/api/demo/scenarios`, `/api/analyze/message`).
  - React + Vite production bundle build (`npm run build` succeeded).
- **Requires external credentials / hardware**:
  - Live Gemini AI responses & screenshot/raw-audio multimodal analysis require setting `GEMINI_API_KEY` in `.env`.
  - Android APK compilation & live telecom `CallScreeningService` testing require Android SDK/Gradle via Android Studio and a physical Android 10+ phone.
