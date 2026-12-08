# Debate Partner

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![CI](https://github.com/patreides10176/ai-debate-partner/actions/workflows/ci.yml/badge.svg)](https://github.com/patreides10176/ai-debate-partner/actions/workflows/ci.yml)
[![Python 3.12](https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/downloads/release/python-3120/)
[![Node.js 22](https://img.shields.io/badge/node.js-22-339933?logo=nodedotjs&logoColor=white)](https://nodejs.org/)

Debate Partner is a local web app for arguing with a prepared opponent. You choose a topic and a stance. The partner takes the other side, cites the sources it was given, and remembers the weak spots from earlier debates. When you close a session it writes a structured review and folds that review into your rhetorical profile.

## Features

- Debate setup for a topic and the side you will defend.
- Turn-based text debate. Each of your turns gets an opposing reply.
- Citations on every reply. The included retriever returns labeled mock sources (`mock://`) and does not invent real URLs. The retriever is an interface you can replace.
- Post-debate analysis: strongest points, weakest points, logical fallacies, suggested improvements, and style notes.
- A rhetorical profile that accumulates those findings across finished debates.
- Memory on later debates: recent session summaries, weak spots, recurring fallacies, and style traits are injected into the opponent prompt.
- A pluggable model layer. The default provider is an offline mock, so the app runs with no API key. Grok, Claude, and GPT are selected with environment variables.

## Tech stack

| Piece | Choice | Why |
| --- | --- | --- |
| API | Python 3.12, FastAPI | Typed HTTP routes and an OpenAPI document with little boilerplate. |
| Data | SQLite via SQLAlchemy 2 | One file, real relational tables, no separate database service for the MVP. |
| Contracts | Pydantic v2 | Request bodies and the analysis JSON the model must return. |
| Models | A small provider interface | One debate loop. Mock, Grok, Claude, and GPT are adapters behind it. |
| UI | React 19, TypeScript, Vite 6 | Four screens, a fast dev server, and a static build the Compose file can serve. |

## Prerequisites

Versions below are what CI installs and what this guide was run against.

- Python 3.12 (the package also accepts 3.11 or newer)
- Node.js 22, which includes npm 10
- Docker Engine with the Compose v2 plugin, only if you use the container path
- A shell that can `source` a virtualenv (`bash` or `zsh`)

Debian and Ubuntu ship Python without the `venv` module. Install it once before the backend setup:

```bash
sudo apt-get update
sudo apt-get install -y python3.12-venv
```

Check:

```bash
python3 --version
node --version
npm --version
docker compose version
```

`docker compose version` is only required for the Compose section.

## Installation

Clone the repository and create a local env file from the example. The example contains no secrets.

```bash
git clone https://github.com/patreides10176/ai-debate-partner.git
cd ai-debate-partner
cp .env.example .env
```

### Environment variables

The backend reads `.env` from the repository root when you start it from `backend/`. Restart the API process after you change the file. Uvicorn's reloader watches Python files, not `.env`.

| Variable | Example | Purpose |
| --- | --- | --- |
| `LLM_PROVIDER` | `mock` | Which model adapter to use: `mock`, `grok`, `anthropic`, or `openai`. `mock` is the default and needs no key. |
| `LLM_MODEL` | *(empty)* | Model id for a live provider. Leave empty for `mock`. See [Plug in Grok, Claude, or GPT](#plug-in-grok-claude-or-gpt) for defaults. |
| `LLM_API_KEY` | *(empty)* | API key for the live provider. Leave empty for `mock`. Never commit a real key. |
| `LLM_BASE_URL` | *(empty)* | Optional override of the provider base URL. Leave empty to use the default for Grok, Anthropic, or OpenAI. |
| `LLM_TIMEOUT_SECONDS` | `60` | HTTP timeout, in seconds, for a live model call. |
| `RESEARCH_PROVIDER` | `mock` | Source retriever. `mock` is the only adapter shipped in this MVP. |
| `DATABASE_URL` | `sqlite:///./data/debate.db` | SQLAlchemy database URL. The SQLite path is relative to the `backend/` working directory. The file is created on startup. |
| `CORS_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | Comma-separated browser origins allowed to call the API directly. The Vite dev server uses these. |

### Backend

From the repository root:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

### Frontend

From the repository root, in a second terminal (the first one is now inside `backend/` with the virtualenv active):

```bash
cd frontend
npm ci
```

`npm ci` installs the exact versions in `package-lock.json`.

## Run in development

Use two terminals. Both commands keep running until you stop them with Ctrl+C.

Terminal 1, from the repository root:

```bash
cd backend
source .venv/bin/activate
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Terminal 2, from the repository root:

```bash
cd frontend
npm run dev
```

- App: http://127.0.0.1:5173
- API health: http://127.0.0.1:8000/api/health
- OpenAPI: http://127.0.0.1:8000/docs

Confirm the API before opening the app:

```bash
curl -fsS http://127.0.0.1:8000/api/health
```

You should see `"llm_provider":"mock"`.

### Docker Compose

From the repository root, after `cp .env.example .env`:

```bash
docker compose up --build
```

- App: http://127.0.0.1:8080
- API: http://127.0.0.1:8000/api/health

Compose serves the built frontend on port 8080 and proxies `/api` to the API container. It overrides `DATABASE_URL` to `sqlite:////data/debate.db` and stores that file in the `debate-data` volume, so the database survives a rebuild.

Stop the containers with Ctrl+C, then remove them:

```bash
docker compose down
```

After you edit `.env`, stop Compose and run `docker compose up --build` again so the API process picks up the new variables.

## Usage

1. Open http://127.0.0.1:5173 (or http://127.0.0.1:8080 if you used Compose).
2. Enter your name, a topic, and the stance you will defend. Choose **Start the debate**.
3. Write an opening argument and choose **Send**. The partner replies on the other side. Mock sources are listed under the reply and use a `mock://` locator.
4. Exchange as many turns as you want. Choose **End debate and analyze**.
5. Read the summary, strongest and weakest points, fallacies, and suggested improvements.
6. Open **Profile** in the header. Finished debates accumulate strengths, weak spots, recurring fallacies, and style traits. The next debate's prompt includes that profile and the recent session summaries.

The name and user id are stored in this browser's `localStorage`. Clearing site data starts a new local profile. There is no login in this MVP.

### API walkthrough

With the API already running on port 8000, this script opens a debate, takes one turn, asks for analysis, and prints the profile count. It uses only the Python standard library.

```bash
python3 - <<'PY'
import json
import urllib.request

def call(method, path, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    request = urllib.request.Request(
        "http://127.0.0.1:8000" + path,
        data=data,
        method=method,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request) as response:
        return json.load(response)

user = call("POST", "/api/users", {"display_name": "Avery"})
debate = call("POST", "/api/debates", {
    "user_id": user["id"],
    "topic": "Four-day work week",
    "user_stance": "Employers should adopt a four-day week",
})
turn = call("POST", f"/api/debates/{debate['id']}/turns", {
    "content": "A four-day week raises focus because people recover, so output holds.",
})
print(turn["assistant_message"]["content"])
print(turn["assistant_message"]["citations"][0]["locator"])
analysis = call("POST", f"/api/debates/{debate['id']}/analysis")
print(analysis["session_summary"])
profile = call("GET", f"/api/users/{user['id']}/profile")
print(profile["session_count"])
PY
```

The locator line starts with `mock://`. The last line is `1`.

## Plug in Grok, Claude, or GPT

Keep `RESEARCH_PROVIDER=mock` until you add a search adapter. Set the model variables in `.env`, then restart the API (or recreate the Compose API container).

Grok, through the xAI OpenAI-compatible API:

```bash
LLM_PROVIDER=grok
LLM_MODEL=grok-3
LLM_API_KEY=your-xai-key
# LLM_BASE_URL=https://api.x.ai/v1
```

Claude, through the Anthropic Messages API:

```bash
LLM_PROVIDER=anthropic
LLM_MODEL=claude-sonnet-4-5
LLM_API_KEY=your-anthropic-key
# LLM_BASE_URL=https://api.anthropic.com
```

GPT, through the OpenAI Chat Completions API:

```bash
LLM_PROVIDER=openai
LLM_MODEL=gpt-4o-mini
LLM_API_KEY=your-openai-key
# LLM_BASE_URL=https://api.openai.com/v1
```

`LLM_MODEL` and `LLM_BASE_URL` can be omitted. The defaults are `grok-3`, `claude-sonnet-4-5`, and `gpt-4o-mini` with the base URLs commented above. Model ids change; set `LLM_MODEL` to a current id from that provider if the default is rejected.

The adapters are thin HTTP clients:

- `backend/app/llm/factory.py` selects the adapter.
- `backend/app/llm/openai_compatible.py` covers Grok and OpenAI.
- `backend/app/llm/anthropic.py` covers Claude.
- `backend/app/llm/mock.py` is the offline default.

Both live adapters are asked for a single JSON object. Debate replies look like `{"reply": "...", "cited_source_ids": ["src_..."]}`. Analysis replies match the schema in `backend/app/schemas/analysis.py`. The service drops any citation id that was not in the retrieved source list, so a model cannot attach an unknown URL.

Prompts live in `backend/app/prompts/`: the opponent persona and rules, the memory block, and the analysis instructions.

To use a real search tool later, implement `ResearchProvider.retrieve` in `backend/app/services/research.py` and register it in `build_research`. Return `Source` objects from `backend/app/schemas/citation.py`. Mock sources set `is_mock=True` and a `mock://` locator. A live adapter should set `is_mock=False` and the real locator.

## Tests and lint

From the repository root, with the backend virtualenv activated:

```bash
cd backend
source .venv/bin/activate
python -m ruff check .
python -m pytest
```

Frontend typecheck and production build, from the repository root:

```bash
cd frontend
npm run lint
npm run build
```

`npm run lint` is `tsc --noEmit`. `npm run build` typechecks and writes `frontend/dist/`. CI runs the same four commands on Ubuntu with Python 3.12 and Node.js 22.

The pytest suite uses the mock provider and a temporary SQLite file. It covers the debate loop and mock citations, analysis validation and profile updates, and memory injection into the next debate's prompt.

## Project structure

```
.
├── .env.example
├── .github/workflows/ci.yml
├── .gitignore
├── docker-compose.yml
├── LICENSE
├── README.md
├── backend
│   ├── .dockerignore
│   ├── Dockerfile
│   ├── README.md
│   ├── pyproject.toml
│   ├── app
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── api
│   │   │   ├── __init__.py
│   │   │   ├── deps.py
│   │   │   └── routes
│   │   │       ├── __init__.py
│   │   │       ├── debates.py
│   │   │       ├── health.py
│   │   │       └── users.py
│   │   ├── core
│   │   │   ├── __init__.py
│   │   │   ├── config.py
│   │   │   └── errors.py
│   │   ├── db
│   │   │   ├── __init__.py
│   │   │   ├── base.py
│   │   │   └── session.py
│   │   ├── llm
│   │   │   ├── __init__.py
│   │   │   ├── anthropic.py
│   │   │   ├── base.py
│   │   │   ├── factory.py
│   │   │   ├── mock.py
│   │   │   ├── openai_compatible.py
│   │   │   └── parsing.py
│   │   ├── models
│   │   │   ├── __init__.py
│   │   │   ├── entities.py
│   │   │   └── types.py
│   │   ├── prompts
│   │   │   ├── __init__.py
│   │   │   ├── analysis.py
│   │   │   ├── debate.py
│   │   │   ├── memory.py
│   │   │   └── persona.py
│   │   ├── schemas
│   │   │   ├── __init__.py
│   │   │   ├── analysis.py
│   │   │   ├── citation.py
│   │   │   ├── debate.py
│   │   │   ├── message.py
│   │   │   ├── profile.py
│   │   │   └── user.py
│   │   └── services
│   │       ├── __init__.py
│   │       ├── analysis.py
│   │       ├── debate.py
│   │       ├── profile.py
│   │       └── research.py
│   └── tests
│       ├── conftest.py
│       ├── test_analysis.py
│       ├── test_debate_loop.py
│       └── test_memory.py
└── frontend
    ├── .dockerignore
    ├── Dockerfile
    ├── index.html
    ├── nginx.conf
    ├── package.json
    ├── package-lock.json
    ├── public
    │   └── favicon.svg
    ├── tsconfig.json
    ├── vite.config.ts
    └── src
        ├── api.ts
        ├── App.tsx
        ├── main.tsx
        ├── storage.ts
        ├── styles.css
        ├── types.ts
        ├── vite-env.d.ts
        ├── components
        │   ├── Citations.tsx
        │   ├── Layout.tsx
        │   └── Notice.tsx
        └── pages
            ├── AnalysisPage.tsx
            ├── DebatePage.tsx
            ├── ProfilePage.tsx
            └── SetupPage.tsx
```

## Architecture

The browser talks only to the HTTP API. The debate service loads memory, asks the research adapter for sources, and calls the configured model. The analysis service validates the coach JSON, stores it, and updates the profile that later debates read back.

```mermaid
flowchart LR
  UI[React UI] --> API[FastAPI routes]
  API --> Debate[Debate service]
  API --> Analysis[Analysis service]
  Debate --> Memory[Memory block]
  Debate --> Research[Research provider]
  Debate --> LLM[LLM provider]
  Analysis --> LLM
  Analysis --> Profile[Rhetorical profile]
  Memory --> DB[(SQLite)]
  Profile --> DB
  Debate --> DB
  Analysis --> DB
  LLM --> Mock[Mock]
  LLM --> Grok[Grok]
  LLM --> Claude[Claude]
  LLM --> GPT[OpenAI]
```

A turn is saved only after the model returns valid JSON. Unknown citation ids are discarded. Analysis is allowed once per debate; that call marks the session completed so another turn is rejected.

## API

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/api/health` | Reports process status and the active LLM and research providers. |
| `POST` | `/api/users` | Creates a local debater. Body: `{"display_name": "Avery"}`. |
| `GET` | `/api/users/{user_id}` | Fetches that debater. |
| `GET` | `/api/users/{user_id}/profile` | Returns the rhetorical profile. Counts are empty until a debate is analyzed. |
| `GET` | `/api/users/{user_id}/debates` | Lists that person's debates, newest first. |
| `POST` | `/api/debates` | Opens a debate. Body: `user_id`, `topic`, `user_stance`. |
| `GET` | `/api/debates/{debate_id}` | Returns the debate, its messages, and analysis when one exists. |
| `POST` | `/api/debates/{debate_id}/turns` | Stores your turn and the opponent reply. Body: `{"content": "..."}`. |
| `POST` | `/api/debates/{debate_id}/analysis` | Writes the analysis, closes the debate, and updates the profile. |

Errors use FastAPI's `{"detail": "..."}` shape. An unknown id is `404`. A turn on a closed debate, or a second analysis, is `409`. Analysis with no user turns is `400`. A live provider without a key is `503`. Invalid model JSON is `502`.

## Roadmap

- Stream the opponent reply over server-sent events.
- Add a real research adapter (web search) behind `ResearchProvider`.
- Replace the browser-local user id with accounts.
- Coach during a debate, naming a fallacy without ending the session.
- Export a transcript and its analysis.

## Contributing

Issues and pull requests are welcome. Please:

1. Branch from `main`.
2. Run `python -m ruff check .` and `python -m pytest` in `backend/` with the dev extra installed.
3. Run `npm run lint` and `npm run build` in `frontend/`.
4. Open a pull request that describes the behavior change.

Do not commit `.env`, database files, or virtual environments. They are listed in `.gitignore`.

## License

MIT. See [LICENSE](LICENSE).
