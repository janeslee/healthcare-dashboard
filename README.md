# Healthcare Dashboard

A patient management dashboard: React + TypeScript frontend, FastAPI backend, PostgreSQL database. All patient data is synthetic.

**Time spent:** 3 hours

## Status

| Part                  | Status                                                                                                                                                 |
| --------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 1. Project foundation | Done. Frontend tooling is set up. The backend has `/health`, a `patients` schema with Alembic migrations, and 18 synthetic patients seeded on startup. |
| 2. Core dashboard     | **Backend done:** patient CRUD endpoints with pagination, validation and tests. **Frontend not started:** layout, patient list, routes.                |
| 3. Patient notes      | Not started                                                                                                                                            |
| 4. Patient form       | Not started                                                                                                                                            |
| 5. Containerization   | Done. There's a Dockerfile for each service, plus `docker-compose.yml` and `.env.example`.                                                             |

**Stretch goals done:**

- Alembic migrations.
- Hot reloading in Docker for the frontend and backend.
- Unit tests for the API endpoints.

## Quick start

Requires Docker. No configuration needed.

```bash
docker compose up --build
```

| Service              | URL                        |
| -------------------- | -------------------------- |
| Frontend             | http://localhost:5173      |
| API                  | http://localhost:8000      |
| Interactive API docs | http://localhost:8000/docs |

On startup the backend applies migrations, then seeds the database if it's empty.

**Troubleshooting:** if startup fails with "port is already allocated", another process is using port 5432, 8000 or 5173. That's often a locally installed Postgres. Stop it and run the command again.

## Development

- **Hot reload:** `compose.override.yml` is merged automatically. It mounts the source and reloads on save. To run the images as built, without dev settings, use `docker compose -f docker-compose.yml up --build`.
- **After changing dependencies:** run `docker compose up --build -V`. The `-V` flag refreshes the frontend's `node_modules`.
- **Configuration:** the database uses local development defaults (`postgres`/`postgres`). To override them, copy `.env.example` to `.env`. If you do, also copy `backend/.env.example` to `backend/.env` with the same values, for running the backend or tests outside Docker.

### Without Docker (optional)

Requires Postgres, [uv](https://docs.astral.sh/uv/) and Node 22.

1. Create the database: `createdb healthcare`.
2. Copy `backend/.env.example` to `backend/.env` and set `DATABASE_URL` to your Postgres user and password.
3. Start the backend:

   ```bash
   cd backend
   uv run alembic upgrade head
   uv run python -m scripts.seed
   uv run uvicorn app.main:app --reload
   ```

4. Start the frontend:

   ```bash
   cd frontend
   npm install
   npm run dev
   ```

## Running checks

**Backend** (requires [uv](https://docs.astral.sh/uv/) and Postgres from compose):

```bash
docker compose up -d postgres
cd backend
uv run pytest
uv run ruff check . && uv run ruff format --check .
```

The tests use a separate `healthcare_test` database. It's created and migrated automatically, and each test is rolled back afterwards.

**Frontend** (Node 22; `nvm use` reads `.nvmrc`):

```bash
cd frontend
npm install
npm run lint && npm run typecheck && npm run build
```

## API

| Endpoint                            | Success                               | Errors   |
| ----------------------------------- | ------------------------------------- | -------- |
| `GET /health`                       | `200 {"status": "ok"}`                |          |
| `GET /patients?page=1&page_size=20` | `200 {items, total, page, page_size}` | 422      |
| `GET /patients/{id}`                | 200                                   | 404, 422 |
| `POST /patients`                    | 201                                   | 422      |
| `PUT /patients/{id}`                | 200                                   | 404, 422 |
| `DELETE /patients/{id}`             | 204 (soft delete)                     | 404      |

**Patient fields:**

- `name`: 1–255 characters, trimmed.
- `sex`: `male`, `female`, `other` or `unknown`, the FHIR administrative gender values.
- `date_of_birth`: between 1900-01-01 and today.
- `age`: computed from `date_of_birth`, not stored.

Unknown fields are rejected.

## Tech stack and why

| Area           | Choice                            | Why                                                                                                                                                                                              |
| -------------- | --------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Build tool     | Vite                              | React's recommended starting point now that Create React App is deprecated. Fast dev server, large community, well documented.                                                                   |
| UI             | shadcn/ui on Tailwind CSS         | Components are copied into the repo, so we own and can change them. They're built on accessible primitives. Tailwind is widely adopted and well documented.                                      |
| Server state   | TanStack Query                    | The standard for fetching and caching server data in React, with built-in retries and pagination support. Local UI state uses `useState`/`useReducer`, with no global store until one is needed. |
| Routing        | React Router (`react-router` v8)  | The most widely used React router, mature and well documented.                                                                                                                                   |
| API            | FastAPI                           | Request validation through Pydantic and automatic OpenAPI docs. Widely adopted with strong documentation.                                                                                        |
| Database layer | SQLAlchemy 2 + Alembic, psycopg 3 | The most established Python ORM and its migration tool, with typed models. psycopg 3 is the actively maintained Postgres driver.                                                                 |
| Database       | PostgreSQL 17                     | Stable, widely used, and supports native enums.                                                                                                                                                  |
| Python tooling | uv                                | Fast dependency installs, a lockfile, and it manages the Python version.                                                                                                                         |
| Quality        | ESLint + Prettier, ruff, pytest   | The standard tools in each ecosystem. TypeScript is in strict mode.                                                                                                                              |

## Key decisions

- **Age is computed, not stored.** A stored age goes stale.
- **`sex` uses the FHIR value set**, stored as a native Postgres enum.
- **Patients are soft-deleted.** Deleting sets `deleted_at` and keeps the row. All queries go through a repository layer that excludes deleted rows.
- **Offset pagination.** Simple, and it fits a numbered pager. At large scale it slows down because the database still scans skipped rows, and keyset or cursor pagination is the next step.
- **Dev-only Docker settings live in `compose.override.yml`.** The base compose file stays close to how the app would run outside development.

## Project structure

```
backend/
  app/
    api/routes/     HTTP routes (thin)
    core/           settings
    db/             engine, session, declarative base
    models/         SQLAlchemy models
    repositories/   database queries
    schemas/        Pydantic request/response models
  migrations/       Alembic
  scripts/          startup script, seed data
  tests/
frontend/           Vite + React app (scaffold)
```

## Not implemented / next steps

- **Part 2 frontend:**
  - Layout (header, sidebar, main area).
  - `PatientList` with search, sorting and pagination.
  - Routes for `/`, `/patients`, `/patients/:id` and a 404 page.
- **Search and sort parameters on `GET /patients`.** The count must share the list's filters.
- **More seed data.** There are 18 patients, and Part 2 asks for 100+.
- **Part 3:** notes endpoints, the summary endpoint and their UI.
- **Part 4:** patient form with client and server-side validation.
- **For production:**
  - A production frontend image. The frontend container currently runs the Vite dev server.
  - Authentication.
  - A retention and purge policy for soft-deleted patients.
