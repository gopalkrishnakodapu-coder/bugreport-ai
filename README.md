# 🐞 AI Bug Report Generator

An AI-powered bug tracking system that turns a raw bug submission into a professional,
structured report — automatically inferring **root cause, suggested fix, severity,
priority, confidence score, test cases, and regression risk** using Google Gemini
(or OpenAI). Screenshots are analyzed with vision AI for UI defects; log files are
summarized for exceptions, stack traces, and warnings.

Built as a full-stack, portfolio-ready project: **React + TypeScript + Tailwind**
frontend, **FastAPI + PostgreSQL** backend, JWT auth, and a clean, documented REST API.

---

## ✅ What's implemented (fully functional, real code — no placeholders)

- JWT authentication: register, login, refresh, forgot/reset password, protected routes
- Bug submission with screenshot + log file upload
- **AI analysis pipeline**: root cause, fix, dev action, severity/priority prediction,
  confidence score, test cases, regression risk
- **Vision analysis**: detects UI issues, missing elements, layout problems, visible errors in screenshots
- **Log analysis**: extracts exceptions, stack traces, errors, warnings and summarizes them
- Dashboard with live stats (severity breakdown, recent reports) + charts
- Search & filter (title, severity, status, module)
- CRUD + archive/restore/duplicate on reports
- Comments (with reply/thread support)
- Export to PDF, Markdown, JSON
- Analytics endpoints (severity distribution, monthly trends, open vs closed, developer performance)
- Admin endpoints (manage users, manage reports, assign bugs)
- Dark/light mode, responsive dashboard UI, toast notifications, loading skeletons

## 🚧 Not included in this pass (see "Future Improvements")

Real-time WebSocket notifications, @mention parsing, OCR, embeddings-based duplicate
detection, voice input, GitHub/Jira integration, and a full admin analytics UI are
**scaffolded conceptually** (endpoints/comments show where they hook in) but not built —
these are genuinely large sub-projects each. Ask me to build any specific one next and
I'll implement it for real, the same way as everything above.

---

## 🏗️ Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18, TypeScript, Tailwind CSS, React Router, Axios, Recharts |
| Backend | FastAPI, SQLAlchemy 2.0, Pydantic v2, JWT (python-jose), Passlib (bcrypt) |
| Database | PostgreSQL |
| AI | Google Gemini (`gemini-1.5-flash`) or OpenAI (`gpt-4o-mini`), switchable via env var |
| Storage | Local disk by default, Cloudinary optional |
| Deployment | Vercel (frontend), Render (backend + Postgres) |

---

## 📁 Project Structure

```
bugreport-ai/
├── backend/
│   ├── app/
│   │   ├── api/routes/       # auth, reports, ai, comments, analytics, admin
│   │   ├── core/             # config, security (JWT, hashing)
│   │   ├── db/                # SQLAlchemy engine/session/base
│   │   ├── models/            # User, BugReport, Comment
│   │   ├── schemas/           # Pydantic request/response models
│   │   └── services/          # ai_service.py, file_service.py
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    ├── src/
    │   ├── api/client.ts       # typed axios client
    │   ├── context/AuthContext.tsx
    │   ├── components/         # Layout, ProtectedRoute, SeverityBadge
    │   └── pages/               # Login, Register, Dashboard, SubmitBug, ReportsList, ReportDetail
    ├── package.json
    └── .env.example
```

---

## ⚙️ Environment Variables

**Backend (`backend/.env`)** — copy from `.env.example`:

```
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/bugreport_ai
SECRET_KEY=<generate with: openssl rand -hex 32>
AI_PROVIDER=gemini
GEMINI_API_KEY=<your key from https://aistudio.google.com/apikey>
OPENAI_API_KEY=<optional, if AI_PROVIDER=openai>
FRONTEND_ORIGIN=http://localhost:5173
```

**Frontend (`frontend/.env`)**:

```
VITE_API_BASE_URL=http://localhost:8000
```

---

## 🚀 Running Locally

### 1. Database
```bash
# Using Docker (easiest):
docker run --name bugreport-pg -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=bugreport_ai -p 5432:5432 -d postgres:16
```

### 2. Backend
```bash
cd backend
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env   # then fill in GEMINI_API_KEY, SECRET_KEY
uvicorn app.main:app --reload --port 8000
```
Tables are auto-created on startup via `Base.metadata.create_all`. Visit
`http://localhost:8000/docs` for interactive Swagger API docs.

### 3. Frontend
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```
Visit `http://localhost:5173`.

---

## 📡 API Overview

All endpoints (except `/api/auth/register` and `/api/auth/login`) require
`Authorization: Bearer <access_token>`.

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register` | Create account, returns tokens |
| POST | `/api/auth/login` | Login, returns tokens |
| POST | `/api/auth/refresh` | Get new access token |
| POST | `/api/auth/forgot-password` | Request password reset token |
| POST | `/api/auth/reset-password` | Reset password with token |
| GET | `/api/auth/me` | Current user profile |
| POST | `/api/reports` | Create bug report (multipart: `payload`, `screenshot`, `log_file`) |
| GET | `/api/reports` | List reports (search, severity, status_filter, module params) |
| GET | `/api/reports/dashboard` | Dashboard stats |
| GET | `/api/reports/{id}` | Get one report |
| PATCH | `/api/reports/{id}` | Update report |
| DELETE | `/api/reports/{id}` | Delete report |
| POST | `/api/reports/{id}/archive` \| `/restore` \| `/duplicate` | Bug management actions |
| GET | `/api/reports/{id}/export/{pdf\|markdown\|json}` | Export report |
| POST | `/api/ai/analyze/{id}` | Run full AI pipeline (text + vision + logs) |
| GET/POST | `/api/reports/{id}/comments` | List/add comments |
| GET | `/api/analytics/*` | Severity distribution, monthly trends, open vs closed, dev performance |
| GET/PATCH/DELETE | `/api/admin/*` | Admin-only user & report management |

Full interactive docs: `/docs` (Swagger) and `/redoc`.

---

## ☁️ Deployment

**Backend → Render**
1. New Web Service → connect repo → root dir `backend`
2. Build command: `pip install -r requirements.txt`
3. Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Add a Render PostgreSQL instance, set `DATABASE_URL` to its connection string
5. Set `GEMINI_API_KEY`, `SECRET_KEY`, `FRONTEND_ORIGIN` (your Vercel URL) as env vars

**Frontend → Vercel**
1. Import repo → root dir `frontend`
2. Framework preset: Vite
3. Env var: `VITE_API_BASE_URL=https://<your-render-service>.onrender.com`

---

## 🔭 Future Improvements

- Real-time notifications via WebSockets/SSE for new bugs, status changes, comments, assignments
- `@mention` parsing in comments with user notification
- OCR pass on screenshots (Tesseract) to complement vision-model text extraction
- Duplicate bug detection using text embeddings + vector similarity (pgvector)
- Semantic search over past reports
- Email notifications (SendGrid/SES) instead of dev-mode reset tokens
- GitHub Issues / Jira two-way sync
- AI Chat Assistant grounded in the report/comment history
- Voice-to-text bug submission
- Full admin analytics dashboard UI (charts already have working API endpoints)

---

## 📸 Screenshots

_Add screenshots of your running Dashboard, Submit Bug form, and Report Detail page here before publishing to GitHub/resume._
