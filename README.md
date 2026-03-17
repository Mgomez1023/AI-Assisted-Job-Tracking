# Job Application Assistant (MVP)

AI-assisted job application tracker with a spreadsheet-like dashboard and an assistant workspace.

## Stack

- Frontend: React + Vite + TypeScript
- Backend: FastAPI + SQLAlchemy + SQLite
- AI: OpenAI-compatible Chat Completions via provider-agnostic wrapper
- Fallback mode: if `AI_API_KEY` is missing, AI runs in mock mode

## Repo Structure

- `backend/` FastAPI API, SQLite models, AI service wrapper
- `frontend/` React app with Dashboard + Assistant pages

## Backend Setup

1. `cd backend`
2. `python3 -m venv .venv`
3. `source .venv/bin/activate`
4. `pip install -r requirements.txt`
5. `cp .env.example .env`
6. Edit `.env` as needed
7. `uvicorn app.main:app --reload --port 8000`

## Frontend Setup

1. Open a second terminal
2. `cd frontend`
3. `cp .env.example .env`
4. `npm install`
5. `npm run dev`

Frontend default URL: `http://localhost:5173`
Backend default URL: `http://localhost:8000`

## Env Vars

Backend (`backend/.env`):

- `DATABASE_URL` (default: `sqlite:///./job_assistant.db`)
- `AI_API_KEY` (optional; if empty => mock mode)
- `AI_BASE_URL` (optional, default OpenAI-compatible base)
- `AI_MODEL` (e.g., `gpt-4o-mini`)
- `DEMO_SEED` (`true` or `false`)
- `CORS_ORIGINS` (comma-separated)

Frontend (`frontend/.env`):

- `VITE_API_BASE_URL` (default: `http://localhost:8000`)

## Scripts

Frontend (`frontend/package.json`):

- `npm run dev`
- `npm run build`
- `npm run preview`

Root helper commands (`Makefile`):

- `make backend-dev`
- `make frontend-dev`

## MVP Features

### Dashboard (`/`)

- Spreadsheet-like applications table
- Columns: Company, Job Title, Date Applied, Status, Link, Notes, Last Updated
- CRUD: create/edit/delete
- Status filter chips
- Sort controls
- Quick add row
- SQLite persistence

### Assistant (`/assistant`)

- Resume Review tab
  - Paste resume text or upload PDF
  - Save as current resume
  - AI review: feedback, ATS issues, rewrites, ideal job types
  - PDF upload auto-runs review and stores insights as matching memory
- Job Intake tab
  - Paste job description (+ optional URL)
  - AI extraction: company, title, skills, seniority, location/remote, match score
  - Add to tracker as Applied or Maybe Apply
- Chat tab
  - AI returns normal text or a proposed tracker action
  - Proposed action always requires explicit confirmation before write

## API Endpoints

- `GET /applications`
- `POST /applications`
- `PUT /applications/{id}`
- `DELETE /applications/{id}`
- `GET /resume`
- `POST /resume`
- `POST /resume/upload-pdf`
- `GET /resume/insights`
- `POST /ai/resume-review`
- `POST /ai/job-intake`
- `POST /ai/chat`
- `POST /ai/apply-action` (confirmation execution endpoint)
- `GET /ai/status`

## Notes

- AI tool action format in chat:

```json
{ "action": "add_application" | "update_application" | "list_applications" | "append_notes", "payload": { } }
```

- Backend validates payload before any tool action execution.
- Tracker is never auto-modified from AI chat output.
