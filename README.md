# Debate Partner

On Fedora 44, install it and start it. The command needs no API key. The mock opponent is the default.

```bash
sudo dnf install -y pipx git && pipx install "git+https://github.com/patreides10176/ai-debate-partner.git"
```

```bash
debate-partner
```

That opens http://127.0.0.1:8000. The first run writes `~/.config/debate-partner/config.env` and prints the path. Put a Grok, Claude, or GPT key there if you want a live model. The database is `~/.local/share/debate-partner/debate.db`, not inside the install. If the shell cannot find `debate-partner`, open a new terminal, or run `~/.local/bin/debate-partner`.

`debate-partner --show-config` prints the config path. `--port`, `--host`, and `--no-browser` change how it listens. `--version` prints the version. Same-machine use does not need a firewall change. For other machines on the LAN, start with `--host 0.0.0.0` and open the port: `sudo firewall-cmd --add-port=8000/tcp --permanent && sudo firewall-cmd --reload`.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![CI](https://github.com/patreides10176/ai-debate-partner/actions/workflows/ci.yml/badge.svg)](https://github.com/patreides10176/ai-debate-partner/actions/workflows/ci.yml)
[![Python 3.14](https://img.shields.io/badge/python-3.14-3776AB?logo=python&logoColor=white)](https://www.python.org/downloads/)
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
| API | Python 3.11 or newer, FastAPI | Typed HTTP routes and an OpenAPI document with little boilerplate. Fedora 44's `python3` is 3.14. |
| Data | SQLite via SQLAlchemy 2 | One file, real relational tables, no separate database service for the MVP. |
| Contracts | Pydantic v2 | Request bodies and the analysis JSON the model must return. |
| Models | A small provider interface | One debate loop. Mock, Grok, Claude, and GPT are adapters behind it. |
| UI | React 19, TypeScript, Vite 6 | Four screens. The production build is committed into the Python package, so installing does not need Node. |

## Development setup

The sections below are for working on the source. They are not required to use the app. Fedora 44's `python3` is 3.14 and includes `venv`. GitHub Actions tests Python 3.12 and Node.js 22 on Ubuntu. Node is only for rebuilding the UI.

`python3` on Fedora includes the `venv` module. There is no separate `python3-venv` package to install.

```bash
sudo dnf install -y python3 python3-pip git nodejs22 nodejs22-npm podman podman-compose curl
```

`nodejs22` pulls the `node` and `npm` commands (Node.js 22 and npm 10). Fedora 44 also has `nodejs24`. This guide uses 22 so local Node matches CI and `package-lock.json`.

Check:

```bash
python3 --version
node --version
npm --version
podman-compose version
```

`podman-compose version` is only required for the container section.

### Other operating systems

Debian and Ubuntu do not put `venv` in the base `python3` package, so install it explicitly. The `nodejs` package in those repos is often older than 22. Install Node.js 22 from Node's packages or a version manager, then confirm `node --version` prints v22.

```bash
sudo apt-get update
sudo apt-get install -y python3 python3-pip python3-venv git curl
```

On macOS, Homebrew's `python3` includes `venv`:

```bash
brew install python node podman
```

### Firewall

Traffic to `127.0.0.1` does not pass through firewalld. The dev servers in this guide bind to `127.0.0.1`, and opening `http://127.0.0.1:5173` or `http://127.0.0.1:8000` on the same machine needs no firewall change.

firewalld does filter connections from other machines. The published Compose ports and a dev server bound to `0.0.0.0` are reachable on the LAN only after you open the port. Fedora Workstation and Server run firewalld already. For the dev UI and API:

```bash
sudo firewall-cmd --add-port=5173/tcp --permanent
sudo firewall-cmd --add-port=8000/tcp --permanent
sudo firewall-cmd --reload
```

For Compose, open the published UI port (and `8000/tcp` only if other machines call the API directly):

```bash
sudo firewall-cmd --add-port=8080/tcp --permanent
sudo firewall-cmd --add-port=8000/tcp --permanent
sudo firewall-cmd --reload
```

The `npm run dev` script and the uvicorn command below listen on `127.0.0.1` only, so a firewall opening is not enough for LAN clients. Bind the wider address as well:

```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

```bash
npx vite --host 0.0.0.0 --port 5173
```

The Vite server proxies `/api`, so a browser on another machine can use port 5173 without a CORS change. Add that machine's origin to `CORS_ORIGINS` only if it calls the API directly.

## Development install

Clone the repository and create a local env file from the example. The example contains no secrets. Run these commands from the repository root.

```bash
git clone https://github.com/patreides10176/ai-debate-partner.git
cd ai-debate-partner
cp .env.example .env
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

Frontend dependencies, only when you change the UI:

```bash
cd frontend
npm ci
```

`npm ci` installs the exact versions in `package-lock.json`. `npm run build` writes the production UI to `backend/app/static`, which is part of the Python package. Commit that directory when the UI changes.

### Environment variables

In development the process reads `.env` from the repository root. The installed `debate-partner` command reads `~/.config/debate-partner/config.env` instead, and stores SQLite under `~/.local/share/debate-partner/` unless `DATABASE_URL` is set. Restart after you change either file. Uvicorn's reloader watches Python files, not env files.

| Variable | Example | Purpose |
| --- | --- | --- |
| `LLM_PROVIDER` | `mock` | Which model adapter to use: `mock`, `grok`, `anthropic`, or `openai`. `mock` is the default and needs no key. |
| `LLM_MODEL` | *(empty)* | Model id for a live provider. Leave empty for `mock`. See [Plug in Grok, Claude, or GPT](#plug-in-grok-claude-or-gpt) for defaults. |
| `LLM_API_KEY` | *(empty)* | API key for the live provider. Leave empty for `mock`. Never commit a real key. |
| `LLM_BASE_URL` | *(empty)* | Optional override of the provider base URL. Leave empty to use the default for Grok, Anthropic, or OpenAI. |
| `LLM_TIMEOUT_SECONDS` | `60` | HTTP timeout, in seconds, for a live model call. |
| `RESEARCH_PROVIDER` | `mock` | Source retriever. `mock` is the only adapter shipped in this MVP. |
| `DATABASE_URL` | `sqlite:///./data/debate.db` | SQLAlchemy URL for a development checkout. The installed command uses `~/.local/share/debate-partner/debate.db` when this is unset. |
| `CORS_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | Comma-separated browser origins allowed to call the API directly. The Vite dev server uses these. |

## Run in development

Use two terminals. Both commands keep running until you stop them with Ctrl+C.

Terminal 1, from the repository root, with the virtualenv activated:

```bash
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

### Containers

From the repository root, after `cp .env.example .env`. Podman is the default on Fedora. The same `docker-compose.yml` works with Docker Compose.

Podman:

```bash
podman-compose up --build
```

```bash
podman-compose down
```

Docker, after the engine is installed:

```bash
docker compose up --build
```

```bash
docker compose down
```

- App: http://127.0.0.1:8080
- API: http://127.0.0.1:8000/api/health

Compose serves the built frontend on port 8080 and proxies `/api` to the API container. It overrides `DATABASE_URL` to `sqlite:////data/debate.db` and stores that file in the named volume `debate-data`, so the database survives a rebuild.

That volume is not a bind mount of a directory on the host. Podman applies an SELinux label to named volumes, so the compose file does not set `:z` or `:Z`. Those suffixes are for host-path bind mounts. If you change `debate-data` to a host directory, append `:Z` (private label for this container), for example `./backend/data:/data:Z`. Without it, SELinux on Fedora denies the write and the API fails to create the SQLite file.

`podman-compose up` and `docker compose up` keep running until you stop them with Ctrl+C. Run the matching `down` command after that. After you edit `.env`, run the same `up --build` command again so the API process reads the new variables.

Docker CE is the alternative to Podman. Fedora's dnf5 accepts the upstream repo directly (`config-manager` is built in; `dnf-plugins-core` is not required):

```bash
sudo dnf config-manager addrepo --from-repofile=https://download.docker.com/linux/fedora/docker-ce.repo
sudo dnf install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
sudo systemctl enable --now docker
```

On a stock Fedora install your user is not in the `docker` group until you add it and log in again. Until then, `sudo docker compose up --build` is the command that works. Rootless Podman does not need that group.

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

Keep `RESEARCH_PROVIDER=mock` until you add a search adapter. For the installed app, edit the config file printed at startup (`debate-partner --show-config`) and start the command again. In a development checkout, set the same variables in `.env` and restart uvicorn.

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

From the repository root, with the virtualenv activated:

```bash
source .venv/bin/activate
python -m ruff check backend
python -m pytest
```

Frontend typecheck and production build, from the repository root:

```bash
cd frontend
npm run lint
npm run build
```

`npm run lint` is `tsc --noEmit`. `npm run build` typechecks and writes `backend/app/static`. CI fails if that committed build does not match a fresh `npm run build`. CI runs the Python checks on Ubuntu with Python 3.12 and Node.js 22.

The pytest suite uses the mock provider and a temporary SQLite file. It covers the debate loop and mock citations, analysis validation and profile updates, memory injection into the next debate's prompt, and that the packaged server returns the built UI.

## Project structure

```
.
├── .dockerignore
├── .env.example
├── .github/workflows/ci.yml
├── .gitignore
├── docker-compose.yml
├── LICENSE
├── pyproject.toml
├── README.md
├── backend
│   ├── .dockerignore
│   ├── Dockerfile
│   ├── README.md
│   ├── app
│   │   ├── __init__.py
│   │   ├── cli.py
│   │   ├── main.py
│   │   ├── runtime.py
│   │   ├── static
│   │   │   ├── favicon.svg
│   │   │   ├── index.html
│   │   │   └── assets
│   │   │       ├── index-AX_pABrH.js
│   │   │       └── index-C51VZeS4.css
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
2. From the repository root, with the dev extra installed, run `python -m ruff check backend` and `python -m pytest`.
3. Run `npm run lint` and `npm run build` in `frontend/`.
4. Open a pull request that describes the behavior change.

Do not commit `.env`, database files, or virtual environments. They are listed in `.gitignore`.

## License

MIT. See [LICENSE](LICENSE).
