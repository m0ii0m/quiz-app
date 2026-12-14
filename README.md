# 🎃 Spooky Quiz

Halloween-themed quiz web app, built as a school project.

Players answer a series of multiple-choice questions and their score shows up on a leaderboard. A password-protected admin area lets you create, edit, reorder and delete questions.

**Live:** https://quiz.moiiom.fr

## Features

**Players**
- Pick a nickname, then go through the questions (2 to 4 possible answers, optional image)
- Score computed by the server at the end of the quiz
- Leaderboard of every player; a nickname keeps its best score

**Admin** (`/admin`)
- Password login (JWT valid for 1 h)
- List, view, create, edit and delete questions
- Position management: inserting or moving a question shifts the others automatically
- Image upload (stored as base64)

## Tech stack

| Part | Technologies |
|---|---|
| Front-end | Vue 3, Vue Router, Vite, Bootstrap, Axios |
| Back-end | Python 3.13, Flask, PyJWT, Gunicorn |
| Database | SQLite |
| Deployment | Docker, Docker Compose, Traefik, nginx, GitHub Actions, Docker Hub |

## Architecture

```
Browser
    │
    ▼
Traefik ──── /api/* ────► quiz-app-api  (Flask + Gunicorn, port 5000) ──► SQLite (bind mount)
    │
    └─────── the rest ──► quiz-app-ui   (unprivileged nginx, static Vue files, port 8080)
```

The UI and the API are served on the **same domain**. Traefik sends `/api/*` requests to the API and everything else to nginx, so no CORS setup is needed in production.

## Repository layout

```
quiz-app/
├── quiz-api/                 # Flask API
│   ├── app.py                # Routes
│   ├── models.py             # Question, Answers, Participation (+ validation)
│   ├── db_utils.py           # SQLite queries
│   ├── jwt_utils.py          # Token creation / checking
│   ├── utils.py              # Auth and rate limiter
│   ├── db_empty.db.save      # Empty database used as a template
│   ├── db_model.png          # Database schema
│   ├── requirements.txt      # Runtime dependencies
│   └── requirements-dev.txt  # + dev tools (ruff…)
├── quiz-ui/                  # Vue 3 front-end
│   └── src/
│       ├── views/            # Player and admin pages
│       ├── components/       # Question display, leaderboard…
│       └── services/         # API calls, local storage
├── seed/                     # Script that fills the quiz
│   ├── questions.json
│   ├── images/
│   └── seed.py
├── docker-compose.yml        # Local environment
├── docker-compose.prod.yml   # Production server
├── ruff.toml                 # Python lint rules
└── .github/                  # CI workflow and Dependabot
```

## Running the project

### With Docker (recommended)

Requirements: Docker and Docker Compose.

```sh
cp .env.example .env          # then pick a PASSWORD and a JWT_SECRET
mkdir -p .docker-data/data
sudo chown 996:111 .docker-data/data   # the API runs as this user, not as root
docker compose up --build
```

The app is available at http://localhost:8080 and the API at http://localhost:8080/api.
The SQLite database is created on first start in `.docker-data/data/quiz.db`.

### Without Docker (development)

**API** (Python 3.13):

```sh
cd quiz-api
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env-dev .env              # then fill in PASSWORD and JWT_SECRET
flask run                     # http://localhost:5000/api
```

**UI** (Node 20.19+ or 22.12+):

```sh
cd quiz-ui
npm install
npm run dev                   # http://localhost:3000
```

In development, the UI calls `http://localhost:5000/api` (see `quiz-ui/.env.development`). The API allows this origin through `CORS_ORIGINS`.

### Checks

The same checks run in CI on every pull request:

```sh
ruff check .                                   # Python lint, from the repository root
cd quiz-ui && npx eslint . && npx prettier --check src/ && npm run build
```

### Filling the quiz

`seed/seed.py` **deletes every question**, then recreates the 10 questions of `seed/questions.json`, images included. It only uses the Python standard library.

```sh
PASSWORD=... python3 seed/seed.py                                    # local
BASE_URL=https://quiz.moiiom.fr/api PASSWORD=... python3 seed/seed.py  # production (asks for confirmation)
```

## Environment variables

| Variable | Purpose | Default |
|---|---|---|
| `PASSWORD` | Admin area password | required |
| `JWT_SECRET` | JWT signing key (long and random) | required |
| `DB_FILE` | SQLite database path | `quiz.db` |
| `CORS_ORIGINS` | Allowed origins, comma-separated (development only) | none |
| `TRUSTED_PROXY_COUNT` | Number of proxies in front of the API, to find the real client IP | `1` |

## API

Every route is prefixed with `/api`. Routes marked 🔒 require the `Authorization: Bearer <token>` header.

| Method | Route | Description |
|---|---|---|
| `GET` | `/quiz-info` | Number of questions and leaderboard |
| `GET` | `/questions?position=N` | Question at position N (without the correct answers) |
| `POST` | `/participations` | Sends `{ playerName, answers: [1-4, …] }` and returns the score |
| `POST` | `/login` | Sends `{ password }` and returns `{ token }` |
| `GET` | `/questions/<id>` 🔒 | Full question, correct answers included |
| `POST` | `/questions` 🔒 | Creates a question |
| `PUT` | `/questions/<id>` 🔒 | Updates a question (and its position) |
| `DELETE` | `/questions/<id>` 🔒 | Deletes a question |
| `DELETE` | `/questions/all` 🔒 | Deletes every question |
| `DELETE` | `/participations/all` 🔒 | Clears the leaderboard |
| `POST` | `/rebuild-db` 🔒 | Resets the database from the empty template |

Question format:

```json
{
  "title": "L'Étymologie Sacrée",
  "text": "Quelle est l'origine étymologique exacte du mot \"Halloween\" ?",
  "image": "data:image/png;base64,...",
  "position": 1,
  "possibleAnswers": [
    { "text": "All Hallows' Eve", "isCorrect": true },
    { "text": "Festival des Esprits", "isCorrect": false }
  ]
}
```

## Database

Three SQLite tables: `Question` (title, text, image, position), `Answers` (up to 4 answers per question) and `Participation` (nickname, best score).

![Database schema](quiz-api/db_model.png)

## Security

The quiz is public, so several protections are in place:

- Correct answers are **never sent to players**: the score is computed by the server only.
- A player cannot lower someone else's score by reusing their nickname.
- Inputs are validated (nickname of 1 to 30 characters, integer answers from 1 to 4) and request size is limited.
- Per-IP rate limits on admin login (5 failures/min, 30/h) and on participations (30/min), with a global cap.
- Constant-time password comparison, signed JWTs with expiry.
- Parameterised SQL queries everywhere; both containers run without root privileges.
- HTTPS is handled by the reverse proxy in front of Traefik.

## Deployment

Every change goes through a pull request to `main`. The `CI` workflow lints and builds both images on each pull request; **merging to `main` deploys**: CI pushes `m0ii0m69/quiz-app-api` and `m0ii0m69/quiz-app-ui` (`latest` and the commit SHA) to Docker Hub, and the server pulls the new images within 5 minutes. To hold back a deployment, keep the pull request open or in draft.

On the server, `docker-compose.prod.yml` runs the images (`pull_policy: always`) and exposes them through Traefik on `quiz.moiiom.fr`:

```sh
docker compose -f docker-compose.prod.yml up -d
```

## Authors

- Ludovic Régnier
- Richard Ho
- Tom Raffner
