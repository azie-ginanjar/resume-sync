# CV Tailor — AI-Powered ATS Resume Generator

A SaaS platform that uses a multi-agent AI pipeline to tailor CVs and generate ATS-optimized cover letters and resumes from a single Job Description.

## Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | React 18 + Vite + TypeScript |
| **Backend** | Python 3.12 + FastAPI |
| **AI Agents** | CrewAI + Google Gemini |
| **Task Queue** | Redis (RQ/Celery) |
| **PDF Engine** | WeasyPrint + Jinja2 |
| **Deployment** | Docker + Docker Compose |

## Project Structure

```
/
  /frontend         # React/Vite SPA
  /backend
    /src
      /api          # FastAPI routes & static file mounting
      /core         # Config, DI providers, security
      /domain       # Pydantic models & interfaces
      /services     # CrewAI agents, PDF generation
      /repositories # Redis data access layer
    /tests
  /documentation    # PRD, TRD, User Stories, UI Guidelines
  Dockerfile        # Multi-stage build (Node → Python)
  docker-compose.yml
```

## Getting Started

### Prerequisites
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running.
- A Google AI API Key (for the Gemini LLM).

### 1. Configure Environment
```bash
cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY
```

### 2. Run with Docker Compose
```bash
docker compose up --build
```

The application will be available at **http://localhost:8000**.

> **Note:** In `DEVELOP_MODE=True` (default), the app uses `gemini-2.0-flash` — the free-tier model — to avoid API costs during development.

### Local Development (Frontend Hot-Reload)

Run the backend and Redis via Docker:
```bash
docker compose up redis app
```

In a separate terminal, start the Vite dev server (proxies `/api` to FastAPI):
```bash
cd frontend
npm install
npm run dev
# → http://localhost:3000
```

## Documentation

All project documentation is in the [`/documentation`](./documentation) directory:
- [PRD](./documentation/automated_cv_tailor_prd.md) — Product Requirements
- [TRD](./documentation/automated_cv_tailor_trd.md) — Technical Requirements
- [User Stories & Tests](./documentation/automated_cv_tailor_user_stories_tests.md)
- [UI/UX Guidelines](./documentation/ui_ux_guidelines.md)
- [Task Breakdown](./documentation/task_breakdown.md)
