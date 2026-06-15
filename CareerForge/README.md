# CareerForge AI — Backend

FastAPI backend for **CareerForge AI**, an AI-powered career guidance platform. Connects to PostgreSQL (Supabase) and exposes REST APIs for authentication, career roadmaps, resume analysis, mock tests, job referrals, and notifications.

## Tech Stack

- **Framework:** FastAPI
- **Database:** PostgreSQL via Supabase (SQLAlchemy ORM)
- **Auth:** JWT (python-jose + bcrypt)
- **Validation:** Pydantic v2
- **AI:** OpenAI / Anthropic (configured per feature)
- **Email:** SMTP (aiosmtplib)

## Project Structure

```
CareerForge/
├── app/
│   ├── main.py              # FastAPI app entry point
│   ├── config.py            # Environment settings
│   ├── database.py          # SQLAlchemy engine & session
│   ├── dependencies.py      # JWT auth dependency
│   ├── models/              # SQLAlchemy ORM models
│   ├── schemas/             # Pydantic request/response schemas
│   ├── routers/             # API route handlers
│   ├── services/            # Business logic layer
│   └── utils/               # Security, exceptions, helpers
├── uploads/resumes/         # User resume uploads
├── .env.example
├── requirements.txt
└── README.md
```

## Setup

### 1. Prerequisites

- Python 3.11+
- A Supabase project with PostgreSQL enabled

### 2. Clone & install

```bash
cd CareerForge
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Configure environment

Copy the example env file and fill in your values:

```bash
copy .env.example .env   # Windows
cp .env.example .env     # macOS/Linux
```

| Variable | Description |
|---|---|
| `SECRET_KEY` | Random string for JWT signing (use `openssl rand -hex 32`) |
| `DATABASE_URL` | Supabase Postgres connection string |
| `OPENAI_API_KEY` | OpenAI API key (for AI features) |
| `ANTHROPIC_API_KEY` | Anthropic API key (alternative AI provider) |
| `SMTP_HOST` | Hostname of SMTP server (default: `smtp.gmail.com`) |
| `SMTP_PORT` | Port of SMTP server (default: `587`) |
| `SMTP_USER` | SMTP account username (credentials required to enable notifications) |
| `SMTP_PASSWORD`| SMTP account password (credentials required to enable notifications) |
| `SMTP_FROM` | Sender address header (default: `CareerForge AI <noreply@careerforge.ai>`) |

**Supabase DATABASE_URL format:**

```
postgresql://postgres:[YOUR-PASSWORD]@db.[PROJECT-REF].supabase.co:5432/postgres
```

Find this in Supabase Dashboard → Project Settings → Database → Connection string (URI).

### 4. Run the server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- API docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health check: http://localhost:8000/health

Tables are created automatically on startup via SQLAlchemy (`create_all`).

---

## API Endpoints

Base URL: `http://localhost:8000/api/v1`

### Authentication

All protected routes require the header:

```
Authorization: Bearer <access_token>
```

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/auth/signup` | No | Register with email + password |
| `POST` | `/auth/login` | No | Login and receive JWT token |
| `GET` | `/auth/me` | Yes | Get current user profile |
| `PUT` | `/auth/profile` | Yes | Update profile fields |
| `POST` | `/auth/resume` | Yes | Upload resume (PDF/DOCX) |
| `DELETE` | `/auth/resume` | Yes | Delete uploaded resume |

### Career Roadmaps

All roadmap routes require authentication. Set `AI_PROVIDER` (`openai` or `anthropic`) and the corresponding API key in `.env`.

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/roadmaps/generate` | Yes | Generate AI roadmap for a domain |
| `GET` | `/roadmaps` | Yes | List user's saved roadmaps |
| `GET` | `/roadmaps/{id}` | Yes | Get full roadmap with steps |
| `DELETE` | `/roadmaps/{id}` | Yes | Delete a saved roadmap |

**Supported domains:** `ai_ml`, `web_dev`, `app_dev`, `cloud`, `data_science`, `devops`, `cybersecurity`

**Experience levels:** `beginner`, `intermediate`, `advanced`

### Resume Analyzer (ATS Scoring)

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/resume/analyze` | Yes | Upload resume + optional job description |
| `POST` | `/resume/analyze-saved` | Yes | Analyze profile resume + optional job description |
| `GET` | `/resume/analyses` | Yes | List past analyses |
| `GET` | `/resume/analyses/{id}` | Yes | Get full analysis result |
| `DELETE` | `/resume/analyses/{id}` | Yes | Delete a stored analysis |

### Mock Tests & AI Interview

All mock-test routes require authentication.

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/mock-tests/generate` | Yes | Generate a new AI-based career guidance mock test |
| `POST` | `/mock-tests/{test_id}/submit` | Yes | Submit answers for a generated mock test |
| `GET` | `/mock-tests/history` | Yes | Retrieve user's mock test attempt history |

### Jobs & Internships

All job listing and application routes require authentication.

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/jobs` | Yes | Create a new job/internship listing |
| `GET` | `/jobs` | Yes | List listings with optional filtering (`type`, `mode`, `location`) |
| `GET` | `/jobs/{job_id}` | Yes | Retrieve details of a specific listing |
| `PUT` | `/jobs/{job_id}` | Yes | Update a listing |
| `DELETE` | `/jobs/{job_id}` | Yes | Delete a listing |
| `POST` | `/jobs/{job_id}/apply` | Yes | Apply to a listing |

### Health

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Server health check |

---

## Authentication Examples

### Signup

```bash
curl -X POST http://localhost:8000/api/v1/auth/signup \
  -H "Content-Type: application/json" \
  -d '{
    "email": "student@college.edu",
    "password": "securepass123",
    "full_name": "Jane Doe"
  }'
```

**Response (201):**

```json
{
  "id": 1,
  "email": "student@college.edu",
  "full_name": "Jane Doe",
  "college": null,
  "branch": null,
  "year": null,
  "skills": null,
  "resume_path": null,
  "created_at": "2026-06-15T10:00:00Z",
  "updated_at": "2026-06-15T10:00:00Z"
}
```

### Login

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "student@college.edu",
    "password": "securepass123"
  }'
```

**Response:**

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
```

### Update Profile

```bash
curl -X PUT http://localhost:8000/api/v1/auth/profile \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Jane Doe",
    "college": "MIT",
    "branch": "Computer Science",
    "year": 3,
    "skills": ["Python", "React", "SQL"]
  }'
```

### Upload Resume

```bash
curl -X POST http://localhost:8000/api/v1/auth/resume \
  -H "Authorization: Bearer <token>" \
  -F "file=@resume.pdf"
```

---

## Roadmap Examples

### Generate a Roadmap

```bash
curl -X POST http://localhost:8000/api/v1/roadmaps/generate \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "domain": "ai_ml",
    "experience_level": "beginner",
    "goals": "Land an ML internship within 6 months"
  }'
```

**Response (201):**

```json
{
  "id": 1,
  "user_id": 1,
  "domain": "ai_ml",
  "experience_level": "beginner",
  "title": "AI/ML Learning Roadmap for Beginners",
  "summary": "A structured path from Python basics to building ML projects.",
  "estimated_duration_weeks": 24,
  "steps": [
    {
      "order": 1,
      "title": "Python Fundamentals",
      "description": "Learn core Python syntax, data structures, and OOP.",
      "duration_weeks": 3,
      "skills_gained": ["Python", "Data Structures"],
      "resources": ["Python.org tutorial", "freeCodeCamp Python course"],
      "milestones": ["Complete 10 coding exercises"]
    }
  ],
  "goals": "Land an ML internship within 6 months",
  "created_at": "2026-06-15T10:00:00Z"
}
```

### List Saved Roadmaps

```bash
curl http://localhost:8000/api/v1/roadmaps \
  -H "Authorization: Bearer <token>"
```

---

## Resume Analyzer Examples

### Analyze an Uploaded Resume

```bash
curl -X POST http://localhost:8000/api/v1/resume/analyze \
  -H "Authorization: Bearer <token>" \
  -F "file=@resume.pdf" \
  -F "job_description=We are looking for a Python developer with FastAPI, PostgreSQL, and React experience."
```

**Response (201):**

```json
{
  "id": 1,
  "user_id": 1,
  "filename": "resume.pdf",
  "ats_score": 72,
  "suggestions": [
    "Add a dedicated Skills section with technologies from the job description",
    "Quantify project impact with metrics (e.g. reduced latency by 30%)",
    "Use standard section headings: Experience, Education, Skills"
  ],
  "missing_keywords": ["FastAPI", "PostgreSQL"],
  "matched_keywords": ["Python", "React"],
  "summary": "Solid foundation but missing key ATS keywords for this role.",
  "job_description": "We are looking for a Python developer...",
  "created_at": "2026-06-15T10:00:00Z"
}
```

### Analyze Profile Resume

```bash
curl -X POST http://localhost:8000/api/v1/resume/analyze-saved \
  -H "Authorization: Bearer <token>" \
  -F "job_description=Software Engineer internship at a fintech company"
```

---

## Mock Test Examples

### Generate a Mock Test

```bash
curl -X POST http://localhost:8000/api/v1/mock-tests/generate \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "level": "basic"
  }'
```

**Response (201):**

```json
{
  "id": 1,
  "level": "basic",
  "sections": {
    "aptitude": [
      {
        "id": "apt_1",
        "question_text": "What is the next number in the sequence: 2, 4, 8, 16, ...?",
        "options": ["20", "24", "30", "32"]
      }
    ],
    "reasoning": [
      {
        "id": "reas_1",
        "question_text": "If all cats are animals, and some animals are black, are some cats black?",
        "options": ["Yes, definitely", "No, never", "Possibly, but not logically certain", "None of the above"]
      }
    ],
    "coding": [
      {
        "id": "cod_1",
        "question_text": "Which of the following data structures has first-in-first-out (FIFO) access?",
        "options": ["Stack", "Queue", "Binary Tree", "Hash Table"]
      }
    ],
    "verbal": [
      {
        "id": "verb_1",
        "question_text": "Choose the correct preposition: She is proficient ___ programming.",
        "options": ["at", "in", "with", "for"]
      }
    ]
  },
  "created_at": "2026-06-15T10:00:00Z"
}
```

### Submit Mock Test Answers

```bash
curl -X POST http://localhost:8000/api/v1/mock-tests/1/submit \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "answers": {
      "apt_1": "D",
      "reas_1": "C",
      "cod_1": "B",
      "verb_1": "B"
    }
  }'
```

**Response (200):**

```json
{
  "attempt_id": 1,
  "mock_test_id": 1,
  "level": "basic",
  "section_scores": {
    "aptitude": 100.0,
    "reasoning": 100.0,
    "coding": 100.0,
    "verbal": 0.0
  },
  "overall_score": 75.0,
  "created_at": "2026-06-15T10:05:00Z"
}
```

---

## Job Referral Examples

### Create a Job Listing

```bash
curl -X POST http://localhost:8000/api/v1/jobs \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Backend Engineer",
    "company_name": "Acme Corp",
    "location": "Remote",
    "type": "job",
    "mode": "remote",
    "description": "We are seeking a FastAPI Python developer with SQLAlchemy skills."
  }'
```

**Response (201):**

```json
{
  "id": 1,
  "title": "Backend Engineer",
  "company_name": "Acme Corp",
  "location": "Remote",
  "type": "job",
  "mode": "remote",
  "description": "We are seeking a FastAPI Python developer with SQLAlchemy skills.",
  "application_count": 0,
  "created_at": "2026-06-15T15:20:00Z"
}
```

### Apply to a Listing

```bash
curl -X POST http://localhost:8000/api/v1/jobs/1/apply \
  -H "Authorization: Bearer <token>"
```

**Response (201):**

```json
{
  "id": 1,
  "user_id": 1,
  "job_listing_id": 1,
  "created_at": "2026-06-15T15:25:00Z"
}
```

---

## Feature Status

| Module | Status |
|---|---|
| Authentication & Profile | ✅ Done |
| AI Career Roadmap Generator | ✅ Done |
| Resume Analyzer (ATS Scoring) | ✅ Done |
| Mock Tests / AI Interview | ✅ Done |
| Job/Internship Referrals | ✅ Done |
| Email Notifications | ✅ Done |

---

## Error Responses

All errors follow this format:

```json
{
  "detail": "Human-readable error message"
}
```

| Status | Meaning |
|---|---|
| `400` | Bad request (validation, invalid file) |
| `401` | Invalid or missing JWT token |
| `404` | Resource not found |
| `409` | Conflict (e.g. email already registered) |
| `422` | Request body validation failed |

---

## License

MIT
