# CareerPilot

[![CI](https://github.com/TsimpoKon/career-pilot/actions/workflows/ci.yml/badge.svg)](https://github.com/TsimpoKon/career-pilot/actions/workflows/ci.yml)

A full-stack job application tracker for organizing a job search in one workspace.

**Status:** Tested MVP. CI run #40 passed backend, frontend and browser checks. Public deployment pending.

## Application preview

![CareerPilot dashboard](dashboard.png)

Actual dashboard captured during the successful Playwright browser test.

## Features

- Registration and sign-in
- Create, update and delete job applications
- Status counts, offer rate, search, filters and notes
- Kanban board with status controls
- One scheduled interview per application and upcoming interview overview
- Versioned Alembic migrations
- In-process authentication rate limiting
- User-scoped application data
- Responsive interface

## Architecture

React and TypeScript communicate with a FastAPI REST API through a same-origin proxy. SQLAlchemy persists users and applications in PostgreSQL (SQLite is supported for local development). Passwords are salted and hashed using scrypt; JWT bearer tokens expire after one hour and are kept in frontend memory.

## Run locally with Docker

Install Docker Desktop, clone this repository and open its root directory.

```powershell
Copy-Item .env.example .env
```

Edit .env and replace both placeholders with independently generated random secrets. Use an alphanumeric database password and an application secret of at least 32 characters.

```powershell
docker compose up --build
```

Open http://localhost:8080 and create an account.

## Testing

From backend, install requirements and run pytest with DATABASE_URL pointing to a disposable SQLite database and APP_SECRET set to a test-only secret. Tests override the database URL with an isolated temporary SQLite database.

From frontend, run npm install, npm test and npm run build.

For non-Docker backend startup, run alembic upgrade head before uvicorn. For an existing pre-migration database, back it up and verify its schema matches revision 0001 before running alembic stamp 0001 followed by alembic upgrade head. Do not stamp a fresh database.

GitHub Actions is configured to run backend tests and the frontend production build. CI also runs a Playwright browser journey against Docker Compose and uploads test results and a dashboard screenshot. CI run #40 passed the configured pipeline.

## Next steps

Live deployment with HTTPS and verified screenshots. The rate limiter is process-local and sees the immediate client address; production requires proxy-aware, shared rate limiting. This MVP is intended for local development, not production exposure.

## Browser testing

With Docker Compose running at localhost:8080, run npm install, npx playwright install chromium and npm run test:e2e from frontend. Use a disposable database; the browser test creates a demo account and application.

## Deployment checklist

Use a managed PostgreSQL database or persistent volume, independently generated secrets, HTTPS at the reverse proxy, database backups and shared proxy-aware authentication rate limiting. Do not expose the database or backend ports publicly. Run migrations before serving traffic. Review dependency vulnerabilities and CI results before deploying.
