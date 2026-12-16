# Project analysis (detailed)

*Read time: 13 mins*

Based on `main` at [52283f4](https://github.com/saru2020/chatapp_with_python_react/tree/52283f4329fee1686317c5ac17805e388526938c) (2025-09-15), analysed on 2026-12-16. Short version: [PROJECT_ANALYSIS.md](PROJECT_ANALYSIS.md).

## Purpose and current status

Chat App is a real-time chat demo with a React frontend and a FastAPI backend. Users pick a name, create or join a room, and every message is broadcast to everyone in the room, the sender included. Nothing is stored: rooms and connections live in the backend's memory and disappear when it restarts. [requirements.md](../requirements.md) is the original brief and task list (create, list and join rooms, broadcast without storing, WebSockets, separate frontend and backend directories, one start script), with every task ticked.

The repository is public and was created on 2025-09-15 with a single commit, `52283f4`, that holds all 21 files. It has no licence. No issue or pull request was opened before 2026-12-16, when [#1](https://github.com/saru2020/chatapp_with_python_react/pull/1) and the pull requests linked from the improvement plan were opened. The app is complete for its brief and has not changed since.

Size (cloc, code lines): TypeScript 176 in 7 files, Python 103 in 2, shell 29, HTML 12. `frontend/package-lock.json` accounts for most of the 1,696 JSON lines.

## Tech stack

| Component | In use | Latest on 2026-12-16 | End of life |
|-|-|-|-|
| Python | README: 3.10 or newer; checked on 3.9.6, 3.10.20, 3.13.13 and 3.14.4 | 3.15.3; 3.14.11 in its line | 3.9 on 2025-10-31 and 3.10 on 2026-10-01 (both passed); 3.11 on 2027-10-31 |
| Node.js | README: 18 or newer; checked on 18.20.8, 22.15.0 and 24.20.0 | 26.15.0 (LTS since 2026-10-28) | 18 on 2025-04-30 and 20 on 2026-04-30 (both passed); 22 on 2027-04-30 |
| fastapi | 0.115.0 (2024-09-17), pinned | 0.168.1, needs Python 3.11 or newer | n/a |
| uvicorn[standard] | 0.30.6 (2024-08-13), pinned | 0.58.0, needs Python 3.11 or newer | n/a |
| starlette, through fastapi | 0.38.6 (fastapi 0.115.0 allows `<0.39.0`) | 1.10.0 | n/a |
| pydantic, through fastapi | 2.14.4 (2.13.5 on Python 3.9) | 2.14.4 | n/a |
| react, react-dom | 18.3.1 | 19.3.1 | 18 has had no active support since 2024-12-05 |
| vite | 5.4.6 (5.4.21 in #1) | 8.4.4, needs Node.js `^20.19.0` or `>=22.12.0` | the 5.x line ends at 5.4.21 |
| @vitejs/plugin-react | 4.3.3 | 6.3.1 | n/a |
| typescript | 5.6.2 | 7.0.2; 5.9.3 in the 5.x line | n/a |
| @types/react, @types/react-dom | 18.3.11, 18.3.1 | 19.3.4, 19.3.0 | n/a |

Versions come from the npm registry and the PyPI JSON API, and the end-of-life dates from endoflife.date, all on 2026-12-16. Every npm package is pinned to an exact version and `package-lock.json` (lockfileVersion 3) lists the esbuild and Rollup binaries for each platform they publish, so `npm ci` works on Linux runners too. The backend pins only its two direct packages, with no lock or constraints file, so the rest of the tree depends on the Python version and the day of the install.

## Architecture

### Components and directory map

```
.
├── start.sh              installs both apps and starts them in the background (zsh)
├── requirements.md       the original brief and task list
├── backend/
│   ├── requirements.txt  fastapi==0.115.0, uvicorn[standard]==0.30.6
│   └── app/
│       ├── main.py       FastAPI app: CORS, GET and POST /rooms, WebSocket /ws/{room_id}
│       └── rooms.py      Room dataclass and RoomManager: rooms, members, broadcast
└── frontend/
    ├── package.json      react 18.3.1, vite 5.4.6; scripts dev, build, preview
    ├── vite.config.ts    port 5173, host: true
    └── src/
        ├── main.tsx      mounts App inside React.StrictMode
        ├── App.tsx       room list polling, room creation, username, current room
        └── components/   RoomList, CreateRoomForm, UsernameInput, ChatRoom
```

### Entry points

- `./start.sh` creates `backend/.venv` if missing, upgrades pip and installs `backend/requirements.txt` on every start, runs `uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload` in the background, runs `npm install` in `frontend/` if there is no `node_modules`, then `npm run dev -- --host` (`start.sh:9-31`). Ctrl+C stops both through a trap (`start.sh:40`).
- Backend alone: `uvicorn app.main:app` from `backend/` ([backend/README.md](../backend/README.md)).
- Frontend alone: `npm run dev` from `frontend/` ([frontend/README.md](../frontend/README.md)).

### Data flow

1. On load, `App` fetches `GET /rooms` and repeats it every two seconds for as long as the page is open, also while in a room (`frontend/src/App.tsx:35-41`).
2. Creating a room posts `{"name": ...}` to `POST /rooms` and reloads the list (`App.tsx:25-33`). `CreateRoomForm` trims the name and skips empty ones; the API accepts any string.
3. Join is enabled once the trimmed username is not empty (`App.tsx:17`). `ChatRoom` then opens `ws://localhost:8000/ws/<room id>?username=<name>` in an effect that depends on the room id and the name (`frontend/src/components/ChatRoom.tsx:13-31`).
4. The backend accepts the socket, adds it to the room and broadcasts `{"system": true, "message": "<name> joined"}`. Each text frame becomes `{"system": false, "username": "<name>", "message": "<text>"}` for every socket in the room, the sender included. On disconnect it removes the socket and broadcasts `"<name> left"` (`backend/app/main.py:42-63`).
5. `broadcast` sends to each member in turn and drops sockets whose send fails (`backend/app/rooms.py:46-58`).

```mermaid
flowchart LR
    browser["Browser: React app from the Vite dev server, port 5173"]
    api["FastAPI app on uvicorn, port 8000"]
    rooms["RoomManager: rooms and sockets in memory"]
    browser -->|"GET /rooms every 2 s, POST /rooms"| api
    browser -->|"WebSocket /ws/ROOM_ID?username=NAME"| api
    api -->|"JSON broadcast to every socket in the room"| browser
    api --> rooms
```

### Data model and storage

`RoomManager._rooms` maps a room id (a `uuid4` string) to a `Room` with a name, a set of WebSocket objects and a dictionary from socket to username (`rooms.py:6-21`). There is no database, file or cache. Nothing ever deletes a room: an empty room stays listed with 0 participants until the backend restarts.

### APIs

| Endpoint | Behaviour, checked against a running backend |
|-|-|
| `GET /rooms` | `[{"id", "name", "participants"}]`, where participants is a count |
| `POST /rooms` | body `{"name": "..."}`; returns the room with 0 participants; `{}` gives 422; empty, blank and 10,000-character names are accepted |
| `WS /ws/{room_id}?username=` | no or blank username: the app closes the socket before accepting it (code 1008), which the client sees as an HTTP 403 handshake failure; unknown room: accepted, then closed with 1003; duplicate names are accepted |
| `/docs`, `/redoc`, `/openapi.json` | FastAPI's defaults, enabled |

CORS allows `http://localhost:5173` and `http://127.0.0.1:5173` with credentials, all methods and all headers (`main.py:9-20`). The frontend sends no cookies or credentials.

### External services

None. The app calls no outside service and reads no environment variable.

## Getting started, as verified

Commands run for this analysis, on macOS unless stated:

- Prerequisites: Node.js 18 or newer and Python 3.10 or newer, as the README says, plus zsh, because `start.sh` starts with `#!/bin/zsh`. No configuration or environment variables; the backend address is fixed to `http://localhost:8000` in `App.tsx:9` and `ChatRoom.tsx:14`.
- Backend: `python3 -m venv .venv`, `.venv/bin/pip install -r requirements.txt` and `.venv/bin/python -c "import app.main"` in `backend/` pass on Python 3.9.6, 3.10.20, 3.13.13 and 3.14.4, and in Linux containers on 3.10.22 and 3.14.11. `uvicorn app.main:app --host 127.0.0.1 --port <port>` serves the API described above.
- Frontend: `npm ci`, `npx tsc --noEmit` and `npm run build` in `frontend/` pass on Node.js 18.20.8, 22.15.0 and 24.20.0, and in Linux containers on Node.js 18 and 22; the bundle is 146.00 kB (47.18 kB gzipped). npm 11 on Node.js 24 warns that the install scripts of esbuild and fsevents were not run; the build still passes.
- Dev server: `npm run dev -- --host 127.0.0.1` serves the app on 127.0.0.1 only. Plain `npm run dev` listens on every interface because of `host: true`.
- Both apps: `./start.sh` was run with the localhost binding from PR-PLACEHOLDER(fix/dev-servers-localhost), where both apps answer on `localhost` and `127.0.0.1`. On `main` it binds to every interface, so it was not run as is.
- Tests: none on `main`. With PR-PLACEHOLDER(test/backend-rooms): `python -m pip install -r requirements-dev.txt` and `python -m pytest` in `backend/`.
- Deploy: no deployment configuration. `npm run preview` exists but was not run.

## Code quality

The code is short and easy to follow, and the frontend is split into the four components the brief asked for. Findings:

- Duplication: the `Room` type is declared three times (`App.tsx:7`, `ChatRoom.tsx:3`, `RoomList.tsx:3`) and the backend address is written twice.
- Dead code: `HTTPException` is imported but unused (`main.py:1`, ruff F401). `import React` is unused in all five `.tsx` files that have it, since `tsconfig.json` uses the `react-jsx` transform (TS6133 with `--noUnusedLocals`). `leave_room` ignores its `username` argument (`rooms.py:39`). An empty `<div>` sits inside the message form (`ChatRoom.tsx:64-66`).
- Error handling: a failed `GET /rooms` was an unhandled promise rejection on every two-second poll and left the list silently stale (`App.tsx:19-23`); a closed socket was ignored (`ws.onclose = () => {}`, `ChatRoom.tsx:26`); the username field stayed editable inside a room, and each change closed the socket and opened a new one under the new name. These three are fixed in PR-PLACEHOLDER(fix/frontend-connection-handling). On the backend, a binary frame makes `receive_text` raise `KeyError: 'text'` (`main.py:56`): uvicorn logs a traceback, the `except Exception` branch removes the member but broadcasts nothing, so the room never sees "<name> left".
- UI: Leave is a submit button inside the message form (`ChatRoom.tsx:63`, no `type`). In a jsdom test a scripted click on Leave with text in the box sent that text first; a real browser was not checked.
- Typing: `tsc` in strict mode passes. mypy passes; `--strict` reports a bare `dict` (`rooms.py:46`) and a missing return type (`main.py:43`).
- Style and tooling: Python and some config files use tabs, TypeScript two spaces. There is no linter or formatter configuration and no `lint`, `typecheck` or `test` script, although `requirements.md` ticks off a linter pass and an editor rules file (`.gitignore` excludes `.cursor/`).

## Testing

`main` has no tests. PR-PLACEHOLDER(test/backend-rooms) adds 15 pytest tests for `RoomManager` and for the REST and WebSocket endpoints; they pass on Python 3.10 and 3.14 and fail for each of six deliberate bugs. The frontend has no test setup; adding one changes `package-lock.json`, so it is best done after #1. The frontend fix was checked with a temporary vitest and jsdom setup that was not committed.

## Security

- Network exposure: `start.sh:19` runs uvicorn on `0.0.0.0`, and `start.sh:31` and `vite.config.ts:8` make Vite listen on every interface; Vite printed LAN addresses when started from the repository config. Anyone who can reach the machine can list rooms, read every message and post under any name. Opening the app from another device does not work anyway, because the page calls `localhost:8000` and CORS allows only localhost origins. Addressed in PR-PLACEHOLDER(fix/dev-servers-localhost).
- Vite 5.4.6: a request with `?import&raw??` returned a file from outside the project root, and every response carried `Access-Control-Allow-Origin: *` for any origin (GHSA-4r4m-qw57-chr8, GHSA-vg6x-rcgg-rjx6, among others). npm audit reports 10 findings (6 high), all in dev dependencies; `--omit=dev` reports none. [#1](https://github.com/saru2020/chatapp_with_python_react/pull/1) moves to 5.4.21 and leaves 3 findings (1 high): eight Vite advisories for versions up to 6.4.x, five of them Windows-only or in launch-editor; esbuild GHSA-67mh-4wv8-2f99; and @vitejs/plugin-react, reported through Vite. npm audit's suggested fix is Vite 8.4.4, a major upgrade; in a scratch copy with Vite 8.4.4 and @vitejs/plugin-react 6.3.1 it reports 0.
- Starlette 0.38.6 has seven advisories (PYSEC-2026-161, -248, -249, -1941, -1943, -2280 and -2281, fixed by 1.3.1). None is reachable from this code: they need form or multipart parsing, code that trusts `request.url`, `HTTPEndpoint` or `StaticFiles`, and the app uses none of them. FastAPI 0.115.0 caps Starlette below 0.39, so the fix comes with a FastAPI upgrade.
- Identity: there is no authentication. Names are free text and duplicates are allowed, so anyone connected can post as anyone. Room ids are random `uuid4` values, but `GET /rooms` lists them all.
- WebSocket origin: the endpoint does not check `Origin`, and a client sending `Origin: http://evil.example` joined and received messages. A page on another site could connect to `ws://localhost:8000` but cannot read `GET /rooms`, which CORS blocks, so it would need a room id.
- Input: room names have no length limit and messages are limited only by uvicorn's 16 MiB WebSocket default (a 17 MiB message closed the sender with 1009). React escapes message text and nothing uses `dangerouslySetInnerHTML`, so HTML is shown as text.
- Secrets: gitleaks found nothing in the tree or the history (one commit). No `.env` or key files are tracked and `.gitignore` covers them. GitHub secret scanning and push protection are on; Dependabot alerts are off.

## Performance and scalability

All state lives in one process, so a second uvicorn worker or instance would see different rooms. `broadcast` awaits each send in turn; with one member that never read, 2,000 messages of 64 KiB still reached the other member within 6 seconds, so no stall showed at that volume. Every open page polls `GET /rooms` every two seconds, also while in a room. The message list in `ChatRoom` only grows. This is fine for a demo and would need a shared message bus and a database for more.

## Tooling and delivery

- No CI on `main`: no workflows, no runs, no deployments, no webhooks and no GitHub Pages site. PR-PLACEHOLDER(ci/add-checks) adds a workflow that builds the frontend on Node.js 18 and 22 and checks the backend on Python 3.10 and 3.14.
- No git hooks, containers or environment files.
- `start.sh` runs `npm install` rather than `npm ci`, and upgrades pip and reinstalls the requirements on every start.
- uvicorn 0.30.6 uses the websockets library's legacy API, which prints a DeprecationWarning on start; on Python 3.14, Starlette 0.38.6 and FastAPI 0.115.0 warn that `asyncio.iscoroutinefunction` is removed in Python 3.16.

## Documentation

The README matches the code: the ports, URLs, the single start command and the in-memory notes are right, and the stated minimums work. It did not mention zsh, which `start.sh` needs; this change adds it. The `chmod +x ./start.sh` step is harmless but unneeded, as the file is already executable in git. `backend/README.md` and `frontend/README.md` are accurate. `requirements.md` reads as the brief rather than documentation.

## Risks and known issues

| Risk | Severity | Evidence | Plan |
|-|-|-|-|
| Dev servers on every interface; with Vite 5.4.6, files outside the project can be read from the network | High | `start.sh:19`, `start.sh:31`, `vite.config.ts:8`; file read reproduced on 127.0.0.1 | IMP-01, IMP-02 |
| Three npm audit findings remain after #1; they need a Vite major upgrade | Medium | npm audit on the head of #1 | IMP-07 |
| README minimums past end of life, and the newest FastAPI and uvicorn need Python 3.11 | Medium | endoflife.date; PyPI metadata | IMP-06 |
| No feedback on lost connections; name edits reconnect inside a room | Medium | `App.tsx:19-23`, `App.tsx:46`, `ChatRoom.tsx:26` | IMP-03 |
| No tests or CI | Medium | no test files or workflows | IMP-04, IMP-05 |
| No authentication; anyone connected can post under any name | Low for a local demo | `main.py:43-44` | IMP-15 |
| Binary frames end a connection with a traceback and no "left" message; room names unbounded; rooms never removed | Low | `main.py:56-63`, `rooms.py:17-21` | IMP-08, IMP-15 |

## Strengths

- Small and readable, with a clean split between the backend and frontend and between components.
- One command starts everything, and the README is accurate.
- Typed throughout: TypeScript strict mode, Pydantic models for the REST API, mypy clean.
- Exact npm pins and a lockfile with the esbuild and Rollup binaries for each platform make frontend installs repeatable.
- Message text is escaped by React, and no secrets are in the repository.

Next: [detailed improvement plan](IMPROVEMENT_PLAN_DETAILED.md).
