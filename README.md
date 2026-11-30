# CareerPilot

A full-stack job application tracker for organizing a job search in one workspace.

**Status:** MVP implementation; runtime verification pending.

## Features

- Registration and sign-in
- Create, update and delete job applications
- Status counts, offer rate, search, filters and notes
- Kanban board with status controls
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

From frontend, run npm install and npm run build.

GitHub Actions is configured to run backend tests and the frontend production build. Passing results have not yet been verified.

## Next steps

Database migrations, login rate limiting, interview scheduling, frontend tests, deployment with HTTPS and screenshots. This MVP is intended for local development, not production exposure.
