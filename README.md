# Agrivision — Gemini-Powered Smart Farming & Soil Intelligence

Agrivision is a full-stack **Django REST + HTML/CSS/Bootstrap/JavaScript/Vite** web application for soil screening, soil data management, crop suitability analysis, crop care planning, weather-aware irrigation guidance, and on-demand **Google Gemini AI** explanations.

It includes account creation, email verification, password & Email OTP login, forgot-password OTP reset, a user-specific dashboard with visual pH/moisture gauges, **Soil Data Management** with timestamped update history, **6 rule-based + on-demand Gemini AI crop recommendations**, **Open-Meteo current weather + 7-day forecast** (no weather API key required), a **Support Center** with reply threads, and a custom-themed **Django Admin** panel.

**Scope & AI behavior:** Gemini AI is **manual/on-demand only** (never triggered automatically on page load, saving API tokens) and caches AI crop recommendations for 30 minutes per soil record. Basic rule-based crop scores, weather forecasts, and soil screening continue to work even if Gemini is unavailable. Soil sample photos are stored on the server/admin for record keeping; Gemini does not diagnose plant diseases from images.

---

## Requirements for a Windows PC

- Python **3.12+** installed with `py` launcher and `pip` (Python 3.12.7 is used in production on Render).
- Node.js **22+** and `npm` (for local Vite dev server).
- Internet access for initial dependency installation, live Gemini calls, Neon PostgreSQL (if configured), Brevo emails, and Open-Meteo weather requests.
- A Google Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey) (`GEMINI_API_KEY`). Gemini usage is subject to provider quotas and terms.

---

## Quick Local Setup (Windows)

1. Extract or clone the repository and open PowerShell **inside the `Agrivision` root directory** (same folder as this `README.md`).
2. Run the setup script:
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\SETUP_WINDOWS.ps1
   ```
   This creates the Python virtual environment, installs Python and Node dependencies, initializes the database, and creates `backend/.env` if missing (it **does not overwrite** an existing `.env`).
3. Review **`backend/.env`**:
   - Set `GEMINI_API_KEY` to your Google AI Studio key and `GEMINI_MODEL=gemini-3.5-flash-lite`.
   - For local offline SQLite (`db.sqlite3`), leave `DATABASE_URL` commented out; to use Neon PostgreSQL locally, keep `DATABASE_URL` set.
   - **Never share or commit `.env`** (`.gitignore` excludes it automatically).
4. Start both servers using `START_AGRIVISION.bat`, then open:
   - **Frontend**: `http://localhost:5173`
   - **Django Admin**: `http://127.0.0.1:8000/admin/` (after creating a superuser with `python manage.py createsuperuser`)
5. Register from the frontend. Without `BREVO_API_KEY`, email verification links and OTP codes **print in the Django terminal in `DEBUG=True` mode only**. Copy the full verification link from the terminal into your browser to activate your account, then sign in.
6. Explore the workspace:
   - **Soil Analysis**: Enter soil pH, moisture, N/P/K, soil type, location, and an optional soil image (or use the 1-click sample presets). Submit to view visual pH/moisture gauges and click **✦ Explain Soil with Gemini AI**.
   - **Soil Data**: View all uploaded soil records with upload and last-updated timestamps, search/filter by soil type or location, update any measurement, delete records, and inspect the field-by-field **Update History** modal.
   - **Crop Recommendation & Crop Care**: Review rule-based crop matches, click **✦ Generate AI Picks** to generate Gemini-tailored crops and care plans on demand, switch between saved soil records, and copy AI advice in one click.
   - **Weather & Irrigation**: Auto-loads your latest soil location (or use quick city chips) to view current conditions, a 7-day forecast, irrigation notes, and optional **✦ Generate Gemini Irrigation Advice**.

**For manual local start:**
- Terminal 1: `cd backend` then `.\.venv\Scripts\python.exe manage.py runserver`
- Terminal 2: `cd frontend-html` then `npm run dev`

**Run backend checks & tests:**
```powershell
cd backend
.\.venv\Scripts\python.exe manage.py test soil crops
.\.venv\Scripts\python.exe manage.py check
```

---

## Deploying to Render (Single Web Service)

This project is pre-configured for **Render** (`render.yaml` + `build.sh` + `whitenoise` + `gunicorn`), serving both the Django REST API (`/api/`, `/admin/`) and the frontend (`frontend-html/` at `/`) from a single service on Render's Free plan.

1. Push the repository to GitHub.
2. In [Render Dashboard](https://dashboard.render.com/), click **New + → Blueprint** and connect your repository (or create a Python **Web Service** manually with build command `./build.sh` and start command `gunicorn --chdir backend config.wsgi:application --bind 0.0.0.0:$PORT`).
3. Keep your existing **Environment Variables** configured in Render:
   - `DEBUG` = `False`
   - `SECRET_KEY` = *(unique production secret)*
   - `PYTHON_VERSION` = `3.12.7`
   - `FRONTEND_URL` = `https://<your-service>.onrender.com`
   - `GEMINI_API_KEY` = *(your Google AI Studio key)*
   - `GEMINI_MODEL` = `gemini-3.5-flash-lite`
   - `DATABASE_URL` = *(your Neon PostgreSQL connection string)*
   - `BREVO_API_KEY` = *(your Brevo API key for verification & OTP emails)*

---

## API Endpoints (JWT Bearer Token Required Unless Noted)

| Method | Path | Purpose |
| --- | --- | --- |
| `POST` | `/api/accounts/register/` | Register a new user and send email verification link (public) |
| `POST` | `/api/accounts/verify-email/` | Verify email token and activate account (public) |
| `POST` | `/api/accounts/login/` | Sign in with username/email and password (public) |
| `POST` | `/api/accounts/request-otp/` / `verify-otp/` | Passwordless Email OTP login (public) |
| `POST` | `/api/accounts/forgot-password/...` | Password reset via Email OTP (public) |
| `POST` | `/api/accounts/token/refresh/` | Renew JWT access token |
| `GET` / `POST` | `/api/soil/` | List or create the signed-in user's soil analyses with preliminary screening & history |
| `GET` / `PATCH` / `DELETE` | `/api/soil/<id>/` | Retrieve, update (records field-level `SoilAnalysisHistory`), or delete a soil record |
| `GET` | `/api/crops/recommendations/?soil_id=1&crop=Rice` | Rule-based or cached AI crop scores & care plan; pass `&use_ai=1` (or `&refresh=1`) to generate via Gemini |
| `POST` | `/api/crops/gemini-advice/` | On-demand Gemini text advice for `topic`: `soil`, `crops`, `care`, or `weather` |
| `GET` | `/api/crops/weather/?city=Howrah` | Current weather, 7-day forecast, and irrigation note via Open-Meteo (10-minute cache, no key required) |
| `GET` / `POST` | `/api/support/` & `/api/support/<id>/reply/` | List, create, and reply to user support tickets |

A sample Gemini advice request body is `{ "topic": "care", "soil_id": 1, "crop": "Rice" }`. All Gemini and Open-Meteo requests are executed server-side by Django; API keys are never exposed to the browser.

---

## Security & Limitations

- **Ownership & Privacy**: Soil analyses, update history, and support tickets are strictly scoped to the authenticated owner. Users cannot access or run Gemini analysis on another user's records.
- **Educational Use Only**: Soil screening, crop scores, weather-based notes, and Gemini AI guidance are for educational and demonstration purposes—do not use them as a substitute for certified lab testing, pesticide/fertilizer dosage prescriptions, or disease diagnosis.
- **Database & Local vs. Production**: Local development defaults to SQLite when `DATABASE_URL` is unset. Production uses Neon PostgreSQL via `DATABASE_URL`.
- **Ephemeral Media on Render Free Plan**: Database records persist in Neon PostgreSQL across deploys, but locally uploaded `soil_image` files stored on Render's ephemeral disk reset on server restarts/redeploys unless paired with external cloud storage.
- **Email Console Mode**: Local terminal email output only runs when `DEBUG=True` and `BREVO_API_KEY` is unset. Always use `DEBUG=False` and a valid `BREVO_API_KEY` in production.
