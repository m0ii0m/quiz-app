# CLAUDE.md

Halloween quiz: Vue 3 front-end (`quiz-ui/`) + Flask API (`quiz-api/`) + SQLite, deployed at https://quiz.moiiom.fr. See `README.md` for features, API routes and environment variables.

## Commands

```sh
docker compose up --build                      # full stack on http://localhost:8080 (needs .env, see README)
ruff check .                                   # Python lint (rules in ruff.toml), from the repo root
cd quiz-api && flask run                       # API alone on :5000 (pip install -r requirements-dev.txt)
cd quiz-ui && npm run dev                      # UI alone on :3000, calls http://localhost:5000/api
cd quiz-ui && npx eslint . && npx prettier --check src/ && npm run build   # UI checks run in CI
```

`npm run lint` and `npm run format` rewrite files (`--fix` / `--write`); CI uses the check-only forms above.

There are no automated tests.

## Architecture

- Traefik routes `/api/*` to `quiz-app-api` (Gunicorn, port 5000) and everything else to `quiz-app-ui` (unprivileged nginx, port 8080). Same domain, so no CORS in production; `CORS_ORIGINS` is for local dev only.
- The UI bundle is built with `VITE_API_URL=/api` (set in `quiz-ui/Dockerfile`).
- The API creates the SQLite database from `quiz-api/db_empty.db.save` at startup if `DB_FILE` is missing. In Docker it lives in the `/app/data` bind mount.
- `seed/seed.py` wipes and refills the questions through the API (standard library only).

## Pitfalls

- The rate limiter (`quiz-api/utils.py`) is in memory and per process: Gunicorn must keep **one worker** (threads are fine).
- `TRUSTED_PROXY_COUNT` must match the number of proxies in front of the API, or rate limits apply to the proxy IP instead of the client.
- Correct answers must never reach players: `/questions?position=N` omits them, scoring happens server-side only.
- `docker-compose.yml` (local) and `docker-compose.prod.yml` (server) are twins: change both together.
- Merging to `main` deploys (CI pushes the images, the server pulls them within 5 minutes).
- Containers run as UID 996:111 (set in compose); on Linux, `chown 996:111 .docker-data/data` before the first local start.

## Conventions

- Everything written in the repo is in English (code comments, docs, commits, PRs). Only user-facing UI text stays in French.
- Conventional Commits for PR titles (squash merge only); see the shared rules in `m0ii0m/.github`.
