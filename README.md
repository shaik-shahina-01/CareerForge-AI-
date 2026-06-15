# CareerForge AI

AI-powered career guidance platform. This repository contains:

- **`CareerForge/`** — FastAPI backend (auth, roadmaps, resume ATS analysis, mock tests, jobs/internships, notifications).
- **`frontend/`** — Static, vanilla-JS frontend (Tailwind via CDN, no build step) wired to the backend REST API.

The frontend talks to the backend at `http://localhost:8000/api/v1` (see `frontend/api.js`), stores the JWT in `localStorage` under `cf_token`, and sends it as `Authorization: Bearer <token>` on every protected request.

---

## 1. Run the backend

Requirements: Python 3.11+ and a PostgreSQL database (e.g. a local Postgres or a Supabase project).

```bash
cd CareerForge
python -m venv venv
source venv/bin/activate      # macOS/Linux
# venv\Scripts\activate       # Windows

pip install -r requirements.txt
```

Create the database (local Postgres example):

```bash
createdb careerforge
```

Configure environment variables:

```bash
cp .env.example .env          # macOS/Linux  (copy .env.example .env on Windows)
```

Fill in at least:

| Variable | Description |
|---|---|
| `SECRET_KEY` | Random string for JWT signing (`openssl rand -hex 32`) |
| `DATABASE_URL` | Postgres connection string, e.g. `postgresql://postgres:postgres@localhost:5432/careerforge` |
| `OPENAI_API_KEY` *or* `ANTHROPIC_API_KEY` | Required for the AI features (roadmaps, resume analysis, mock tests). Set `AI_PROVIDER` to match. |
| `SMTP_*` | Optional — only needed to send confirmation emails. |

Start the server (tables are auto-created on startup):

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- API docs: http://localhost:8000/docs
- Health check: http://localhost:8000/health

---

## 2. Open the frontend

The frontend is static — no build step. With the backend running, open the pages directly in a browser, or serve the `frontend/` folder:

```bash
cd frontend
python -m http.server 5500
```

Then visit:

- Sign up: http://localhost:5500/signup.html
- Log in: http://localhost:5500/login.html

After logging in you are redirected to the dashboard, and the top navigation links connect all feature pages:

| Page | Path |
|---|---|
| Home / Dashboard | `careerforge_ai_home_dashboard_refined/code.html` |
| Resume ATS Analyzer | `careerforge_ai_resume_analyzer_navigation_refined/code.html` |
| Career Roadmap | `careerforge_ai_roadmap_navigation_refined/code.html` |
| Mock Tests | `careerforge_ai_live_test_interface_results/code.html` |
| Jobs & Internships | `careerforge_ai_jobs_opportunities_hub/code.html` |
| Application Tracker | `careerforge_ai_application_tracker_analytics/code.html` |

> Note: opening the HTML files via `file://` also works because the API allows all origins, but serving over `http://` is recommended.

---

## 3. Frontend architecture

- **`frontend/api.js`** is the single source of truth for `BASE_URL` and auth. It exposes helpers used by every page:
  - `apiFetch(path, options)` — JSON fetch with the Bearer header; any `401` clears the token and redirects to login.
  - `apiUpload(path, formData)` — multipart upload for resumes (Content-Type is left unset so the browser adds the boundary).
  - `requireAuth()`, `logout()`, `getToken()/saveToken()/clearToken()`.
  - UX helpers: `showToast` / `toastError` / `toastSuccess`, `setLoading`, `emptyState`, `formatDate`.
- Each page calls `requireAuth()` on load and wires its buttons to the relevant endpoints.
- Applied jobs are tracked client-side in `localStorage["cf_applied_jobs"]`; the Application Tracker reads those IDs and fetches each job for display.
