# Healthcare Dashboard

Take-home assignment. Use synthetic patient data only. No real PHI.

## Stack (decided, don't change without asking)

- Frontend: React + TypeScript, Vite
- UI: shadcn/ui on Tailwind CSS
- Routing: `react-router` (v8). Do NOT install or import `react-router-dom`.
- Server state: TanStack Query. Local UI state: useState / useReducer. No Redux. Zustand only if I ask.
- Backend: FastAPI, SQLAlchemy, Alembic migrations, PostgreSQL
- Python tooling: uv
- Lint/format: ESLint (flat config) with typescript-eslint and eslint-plugin-react-hooks; Prettier run separately, not as an ESLint plugin
- Containers: docker-compose with backend, postgres, and frontend services

## Working rules

- Propose a plan before editing files. Wait for my approval on architecture changes.
- Make small, reviewable changes.
- TypeScript strict mode. No `any` without a comment explaining why.
- Validate input on both client and server. Return correct HTTP status codes with clear error bodies.
- Don't add dependencies outside this stack without asking.
- Never commit `.env`. Maintain `.env.example`.
- Never edit a migration that has already been applied.
- Keep seed data out of migrations.
- When I approve a plan that makes a core decision, append an entry to docs/DECISIONS.md with the decision, alternatives, and my stated reason. Use my wording for the reason.
- Don't write README.md files without my approval.
