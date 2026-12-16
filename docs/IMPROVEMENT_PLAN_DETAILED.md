# Improvement plan (detailed)

*Read time: 17 mins*

For `main` at [52283f4](https://github.com/saru2020/chatapp_with_python_react/tree/52283f4329fee1686317c5ac17805e388526938c) (2025-09-15), written on 2026-12-16. Short version: [IMPROVEMENT_PLAN.md](IMPROVEMENT_PLAN.md). Evidence: [detailed analysis](PROJECT_ANALYSIS_DETAILED.md).

Priorities: P0 critical or security, P1 high value, P2 worthwhile, P3 long term. Five items have pull requests and part of IMP-16 is done in the same change as this plan. No two of those pull requests change the same file, so they merge cleanly in any order. Merging IMP-05 first gives the others a CI run: GitHub takes a pull request's workflows from its merge commit and starts no run when `main` changes, so a pull request opened before IMP-05 is on `main`, #1 included, is checked only after it is updated. From then on, CI also runs the tests from IMP-04.

| ID | Item | Priority | Group | Effort | Status |
|-|-|-|-|-|-|
| IMP-01 | Bind the dev servers to localhost | P0 | Security | S | Addressed in [#4](https://github.com/saru2020/chatapp_with_python_react/pull/4) |
| IMP-02 | Update Vite within 5.x | P0 | Security | S | Addressed in [#1](https://github.com/saru2020/chatapp_with_python_react/pull/1) |
| IMP-07 | Vite major upgrade | P0 | Security | M | Proposed |
| IMP-03 | Report lost connections, keep the name in a room | P1 | Fixes | S | Addressed in [#5](https://github.com/saru2020/chatapp_with_python_react/pull/5) |
| IMP-04 | Backend tests | P1 | Testing | S | Addressed in [#3](https://github.com/saru2020/chatapp_with_python_react/pull/3) |
| IMP-05 | CI | P1 | Infrastructure | S | Addressed in [#2](https://github.com/saru2020/chatapp_with_python_react/pull/2) |
| IMP-06 | Python 3.11 or newer, current FastAPI and uvicorn | P1 | Upgrades | S | Proposed |
| IMP-08 | Backend disconnect and input handling | P2 | Fixes | S | Proposed |
| IMP-09 | Lint and type-check scripts | P2 | Developer experience | S | Proposed |
| IMP-10 | Frontend tests | P2 | Testing | M | Proposed |
| IMP-11 | Turn on Dependabot alerts | P2 | Security | S | Proposed |
| IMP-12 | Make `start.sh` portable and repeatable | P2 | Developer experience | S | Proposed |
| IMP-17 | Stop one stuck member from stalling a room | P2 | Fixes | S | Proposed |
| IMP-13 | React 19 and TypeScript 5.9 | P3 | Upgrades | M | Proposed |
| IMP-14 | Frontend tidy-ups | P3 | Fixes | S | Proposed |
| IMP-15 | Identity, room lifecycle and scaling | P3 | Enhancements | L | Proposed |
| IMP-16 | README and licence | P3 | Documentation | S | README part addressed in the same change as this plan |

## Security

### IMP-01, P0: Bind the dev servers to localhost

- Problem and evidence: `start.sh:19` starts uvicorn with `--host 0.0.0.0`, and `start.sh:31` (`npm run dev -- --host`) and `vite.config.ts:8` (`host: true`) make Vite listen on every interface. Anyone on the same network can list rooms, read messages, post under any name, stall any room (IMP-17) and reach the Vite dev server. That is the condition for GHSA-p4f5-76q4-ffq7 (critical): per the advisory, requests to a Vite dev server exposed with `--host` or `server.host` can run code on the machine, and no Vite 5 release fixes it (IMP-07). Access from another device never worked, because the page calls `http://localhost:8000` and CORS allows only localhost origins. See [Security](PROJECT_ANALYSIS_DETAILED.md#security).
- Proposed change: `--host 127.0.0.1` for uvicorn, no `--host` for Vite, and `host: '127.0.0.1'` in `vite.config.ts`.
- Benefit: the chat and the dev server are reachable from the machine only, which takes Vite out of the advisory's condition until IMP-07 is done.
- Effort: S. Risk: low; LAN use would also need a configurable API URL (IMP-14) and more CORS origins.
- Dependencies: none.
- Acceptance criteria: after `./start.sh`, both ports listen on 127.0.0.1 only, `http://localhost:5173` and `http://127.0.0.1:5173` load, and the machine's LAN address refuses ports 8000 and 5173.
- Status: Addressed in [#4](https://github.com/saru2020/chatapp_with_python_react/pull/4).

### IMP-02, P0: Update Vite within 5.x

- Problem and evidence: Vite 5.4.6 returned a file from outside the project for `?import&raw??` and sent `Access-Control-Allow-Origin: *` to any origin. npm audit reports 10 findings (1 critical, 5 high), all in dev dependencies.
- Proposed change: Vite 5.4.21, the last 5.x release, plus `npm audit fix` for in-range transitive updates (Rollup, PostCSS, nanoid, browserslist, Babel).
- Benefit: closes the file read and the cross-origin read without a major upgrade. It does not fix GHSA-p4f5-76q4-ffq7, which affects every 5.x release; that needs IMP-07, and IMP-01 until then.
- Effort: S. Risk: low; `npm ci` and the build pass.
- Dependencies: none.
- Acceptance criteria: npm audit drops to 3 findings (1 critical, 2 moderate), which need IMP-07.
- Status: Addressed in [#1](https://github.com/saru2020/chatapp_with_python_react/pull/1).

### IMP-07, P0: Vite major upgrade

- Problem and evidence: GHSA-p4f5-76q4-ffq7 (CVE-2026-140097, critical, published on 2026-12-16) covers Vite 4.0.0 up to 6.4.6, so every 5.x release is affected, 5.4.21 included, and the 5.x line ended with 5.4.21 on 2025-10-20. The first patched releases are 6.4.6, 7.3.8, 8.1.7, 8.2.6 (the advisory names 8.2.5, which was never published) and 8.3.7; 8.4.4 is not affected. After #1, npm audit reports 3 dev-only findings (1 critical, 2 moderate) and suggests Vite 8.4.4; @vitejs/plugin-react 4.x ended with 4.7.0. See [Security](PROJECT_ANALYSIS_DETAILED.md#security).
- Proposed change: `npm install -D -E vite@8.4.4 @vitejs/plugin-react@6.3.1`, raise the README minimum to Node.js 22.12 (Vite 8 needs `^20.19.0` or `>=22.12.0`, and Node.js 20 has reached end of life), and move the CI matrix to Node.js 22 and 24. If Node.js 18 has to keep working for now, Vite 6.4.6 with @vitejs/plugin-react 4.7.0 is the smallest patched step.
- Breaking changes and migration: Vite 8 no longer supports Node.js 18. `vite.config.ts` uses only `plugins`, `server.port` and `server.host`; check the Vite 6, 7 and 8 migration guides for those. In scratch copies on top of #1, both options passed `tsc --noEmit` and `npm run build` on Node.js 22.15.0 (bundle 143.75 kB with Vite 8.4.4, 147.20 kB with Vite 6.4.6), npm audit reported 0 findings, and a dev server on 127.0.0.1 served the page and its modules. Vite 6.4.6 did the same on Node.js 18.20.8. The chat itself was not tried in a browser.
- Benefit: fixes GHSA-p4f5-76q4-ffq7 and clears the other remaining advisories.
- Effort: M; S for the Vite 6.4.6 step. Risk: medium for dev server behaviour, lowered by IMP-10 and a manual check.
- Dependencies: #1 merged first, as both change `package-lock.json`; IMP-05.
- Acceptance criteria: npm audit reports 0; CI passes on the chosen Node.js versions; `npm run dev` serves a working chat.
- Status: Proposed.

### IMP-11, P2: Turn on Dependabot alerts

- Problem and evidence: Dependabot alerts are off for the repository (the alerts API returns 404), so the vulnerable Vite and Starlette pins were only found by a manual audit.
- Proposed change: enable Dependabot alerts in the repository's Code security settings. This is a setting, not a file change.
- Benefit: new advisories for the pinned packages show up without a manual audit.
- Effort: S. Risk: none.
- Dependencies: none.
- Acceptance criteria: the Security tab lists Dependabot alerts.
- Status: Proposed. Needs the owner, as it is a repository setting.

## Fixes

### IMP-03, P1: Report lost connections and keep the name in a room

- Problem and evidence: the username field is rendered outside the room view (`App.tsx:46`) and `ChatRoom` reconnects whenever the name changes (`ChatRoom.tsx:13-31`). Typing in it inside a room opened a new socket per keystroke, and the server broadcast a "left" and "joined" pair for each; clearing it reconnected with an empty name, which the server rejects. A failed `GET /rooms` was an unhandled rejection on every poll with a silently stale list (`App.tsx:19-23`), and a closed socket was ignored (`ChatRoom.tsx:26`). See [Code quality](PROJECT_ANALYSIS_DETAILED.md#code-quality).
- Proposed change: show the username field only in the lobby and send the trimmed name; catch fetch errors in `loadRooms` and `createRoom` and show "Cannot reach the chat server" until a request succeeds; add "Disconnected from the server" when the server closes the socket, but not when the page closes it.
- Benefit: no reconnect churn, and the user can tell when the backend is gone.
- Effort: S. Risk: low; the name can no longer be changed inside a room, only in the lobby.
- Dependencies: none.
- Acceptance criteria: in a jsdom run, five scenarios that fail on `main` pass and a StrictMode remount adds no notice; against a running backend, stopping it shows both notices.
- Status: Addressed in [#5](https://github.com/saru2020/chatapp_with_python_react/pull/5).

### IMP-08, P2: Backend disconnect and input handling

- Problem and evidence: a binary frame makes `receive_text` raise `KeyError` (`main.py:56`); the `except Exception` branch removes the member and re-raises, so uvicorn logs a traceback and the room never sees "<name> left" (`main.py:61-63`). Empty, blank and 10,000-character room names are accepted (`CreateRoomRequest`, `main.py:24-25`), and messages are limited only by uvicorn's 16 MiB default.
- Proposed change: broadcast "<name> left" on every exit after a successful join, close with 1003 on a non-text frame, strip room names and require 1 to 100 characters, and cap message length (for example 2,000 characters).
- Benefit: membership messages stay consistent and memory per message stays small.
- Effort: S. Risk: low; the API returns 422 for names the frontend never sends.
- Dependencies: IMP-04, to add tests.
- Acceptance criteria: tests show that a binary frame leads to "<name> left" for the others and that a blank room name gets 422.
- Status: Proposed.

### IMP-17, P2: Stop one stuck member from stalling a room

- Problem and evidence: `broadcast` awaits each send in turn (`rooms.py:51-55`). With a raw socket that joined and never read, the other member stopped receiving after 9 of 200 messages of 64 KiB (18 in a second run) and got nothing for 75 seconds; uvicorn closed the sender's connection on a keepalive timeout instead of the stuck one, and the room moved only when the stuck socket closed. On `main` anyone on the network can do this to any room (IMP-01). See [Performance and scalability](PROJECT_ANALYSIS_DETAILED.md#performance-and-scalability).
- Proposed change: send to the members concurrently, each send with a timeout of a few seconds (`asyncio.wait_for`), and close and remove a member whose send times out; or give each member a bounded queue drained by its own task.
- Benefit: one stuck client cannot stop a room or get other members disconnected.
- Effort: S. Risk: low; a member on a very slow link is dropped.
- Dependencies: IMP-04, to add tests.
- Acceptance criteria: a `RoomManager` test with a member whose send never completes shows `broadcast` returning within the timeout and that member removed; with the raw socket above, the other member gets all 200 messages.
- Status: Proposed.

### IMP-14, P3: Frontend tidy-ups

- Problem and evidence: Leave is a submit button inside the message form (`ChatRoom.tsx:63`), which in jsdom sent the typed text before leaving; an empty `<div>` sits in the form (`ChatRoom.tsx:64-66`); the `Room` type is declared three times and the backend address twice; the room list is polled every two seconds while in a room (`App.tsx:35-41`); the message list only grows.
- Proposed change: `type="button"` on Leave, remove the empty element, one shared `Room` type, one API address read from `import.meta.env.VITE_API_URL` with `http://localhost:8000` as the default, pause polling inside a room, and keep the last few hundred messages.
- Benefit: less code and traffic, and the API address can change without editing two files.
- Effort: S. Risk: low.
- Dependencies: IMP-10, so the changes come with tests.
- Acceptance criteria: frontend tests cover Leave with typed text and the polling pause.
- Status: Proposed.

## Testing

### IMP-04, P1: Backend tests

- Problem and evidence: there are no tests ([Testing](PROJECT_ANALYSIS_DETAILED.md#testing)).
- Proposed change: pytest tests for `RoomManager` and for the REST and WebSocket endpoints through FastAPI's `TestClient`, with a fresh `RoomManager` per test, in `backend/tests`; `backend/requirements-dev.txt` with httpx, pytest and pytest-timeout, so a missing WebSocket message fails after 10 seconds instead of hanging.
- Benefit: the room and broadcast protocol is checked in under a second, which IMP-06 and IMP-08 need.
- Effort: S. Risk: none; no runtime file changes.
- Dependencies: none.
- Acceptance criteria: 15 tests pass on Python 3.10 and 3.14, and each of 15 deliberate bugs, such as blank names accepted, failed sockets kept, the wrong room returned for an unknown id, or a join or left message dropped, makes a test fail.
- Status: Addressed in [#3](https://github.com/saru2020/chatapp_with_python_react/pull/3).

### IMP-10, P2: Frontend tests

- Problem and evidence: the frontend has no test setup; IMP-03 was checked with a temporary vitest and jsdom setup that was not committed.
- Proposed change: add vitest, jsdom and Testing Library as dev dependencies, an `npm test` script, and the IMP-03 scenarios (name fixed in a room, server unreachable, error response, create while down, socket closed, StrictMode remount) with fake `fetch` and `WebSocket`; run it in CI.
- Benefit: frontend changes and upgrades get checked like the backend.
- Effort: M. Risk: low; dev dependencies only.
- Dependencies: #1 merged first, as both change `package-lock.json`; best done after IMP-07 so the test tooling matches the Vite version.
- Acceptance criteria: `npm test` passes in CI, and the IMP-03 scenarios fail when run against `52283f4`.
- Status: Proposed.

## Infrastructure

### IMP-05, P1: CI

- Problem and evidence: `main` at 52283f4 has no workflows ([Tooling and delivery](PROJECT_ANALYSIS_DETAILED.md#tooling-and-delivery)).
- Proposed change: one GitHub Actions workflow on pull requests and pushes to `main`, read-only token, 10-minute timeout, superseded runs cancelled: `npm ci`, `tsc --noEmit` and `npm run build` on Node.js 18 and 22; backend install and import on Python 3.10 and 3.14, plus the tests when `backend/tests` exists.
- Benefit: every change is built and tested before merge.
- Effort: S. Risk: none; it deploys nothing.
- Dependencies: none; it passes with or without IMP-04.
- Acceptance criteria: actionlint is clean and all four jobs pass on the pull request.
- Status: Addressed in [#2](https://github.com/saru2020/chatapp_with_python_react/pull/2).

## Upgrades

### IMP-06, P1: Python 3.11 or newer, current FastAPI and uvicorn

- Problem and evidence: the README minimum, Python 3.10, reached end of life on 2026-10-01. fastapi 0.115.0 caps Starlette below 0.39, and Starlette 0.38.6 has seven advisories that this code does not reach; uvicorn 0.30.6 uses the deprecated websockets legacy API. fastapi 0.168.1 and uvicorn 0.58.0 need Python 3.11; the newest releases that still allow 3.10 are fastapi 0.162.5 and uvicorn 0.54.0. See [Tech stack](PROJECT_ANALYSIS_DETAILED.md#tech-stack).
- Proposed change: pin `fastapi==0.168.1` and `uvicorn[standard]==0.58.0`, raise the README minimum to Python 3.11, and move the CI matrix to 3.11 and 3.14. A constraints file for the transitive packages would also make installs repeatable.
- Breaking changes and migration: Python 3.10 is no longer supported, and Starlette moves to 1.x. In a scratch environment the 15 tests from IMP-04 passed unchanged on Python 3.11 and 3.14 with fastapi 0.168.1, uvicorn 0.58.0 and Starlette 1.10.0. After the bump, reinstall, run the tests and chat in two browser tabs once.
- Benefit: a supported runtime and no Starlette advisories.
- Effort: S. Risk: low with the tests in place.
- Dependencies: IMP-04; IMP-05 for the matrix.
- Acceptance criteria: the tests pass in CI on 3.11 and 3.14, and pip-audit reports no Starlette advisory.
- Status: Proposed.

### IMP-13, P3: React 19 and TypeScript 5.9

- Problem and evidence: React 18.3.1 has had no active support since 2024-12-05; React 19.3.1 is current. TypeScript is 5.6.2; 5.9.3 is the last 5.x release and 7.0.2 a new major.
- Proposed change: react, react-dom 19.3.1 and their types 19.3.4 and 19.3.0; TypeScript 5.9.3; TypeScript 7 later and separately.
- Breaking changes and migration: in a scratch copy on top of Vite 8.4.4 from IMP-07, `tsc --noEmit` and the build passed with React 19.3.1 and its types, and the bundle grew from 143.75 kB to 222.46 kB (69.69 kB gzipped). The behaviour was not checked.
- Benefit: supported React line and current types.
- Effort: M. Risk: medium without frontend tests.
- Dependencies: IMP-07 and IMP-10.
- Acceptance criteria: `tsc`, the build and the frontend tests pass.
- Status: Proposed.

## Developer experience

### IMP-09, P2: Lint and type-check scripts

- Problem and evidence: there is no linter configuration or `lint` script, although `requirements.md` ticks off a linter pass. ruff with its defaults reports the unused `HTTPException` import (`main.py:1`); `tsc --noUnusedLocals --noUnusedParameters` reports the unused `import React` in five files.
- Proposed change: run `ruff check` with its defaults on `backend/`, turn on `noUnusedLocals` and `noUnusedParameters` in `tsconfig.json`, add a `typecheck` script, remove the six unused imports, and add both checks to CI. Formatting tools would rewrite the tab indentation, so leave them out unless wanted.
- Benefit: dead code is caught in review.
- Effort: S. Risk: none at runtime.
- Dependencies: IMP-05.
- Acceptance criteria: `ruff check backend` and `npx tsc --noEmit` are clean locally and in CI.
- Status: Proposed.

### IMP-12, P2: Make `start.sh` portable and repeatable

- Problem and evidence: `start.sh` needs zsh (`#!/bin/zsh`), which most Linux systems do not install; it runs `npm install` rather than `npm ci`, so the lockfile is not enforced; and it upgrades pip and reinstalls the requirements on every start (`start.sh:13-14`). The script also passes `bash -n`, and shellcheck in bash mode reports only that it does not follow the venv's `activate` script (SC1091).
- Proposed change: `#!/usr/bin/env bash`, `npm ci`, install the requirements only when they change, and print a clear message when `python3`, `node` or `npm` is missing or too old.
- Benefit: the one-command start works on Linux and does not touch the lockfile.
- Effort: S. Risk: low.
- Dependencies: none; after IMP-01, to avoid editing the same lines twice.
- Acceptance criteria: `./start.sh` starts both apps on macOS and on a Linux machine without zsh, and `git status` is clean afterwards.
- Status: Proposed.

## Enhancements

### IMP-15, P3: Identity, room lifecycle and scaling

- Problem and evidence: there is no authentication and duplicate names are accepted; the WebSocket endpoint does not check `Origin`; rooms are never removed; all state is in one process. See [Performance and scalability](PROJECT_ANALYSIS_DETAILED.md#performance-and-scalability).
- Proposed change, only if the demo grows into something people share: unique names per room or a sign-in, an `Origin` check, removal of rooms that stay empty for a while, and a shared message bus with storage so that more than one process can serve rooms.
- Benefit: makes a hosted version possible.
- Effort: L. Risk: changes the scope of the project.
- Dependencies: IMP-04, IMP-06 and IMP-08.
- Acceptance criteria: decided per feature.
- Status: Proposed.

## Documentation

### IMP-16, P3: README and licence

- Problem and evidence: the README did not mention zsh and had no links to these documents. The repository is public without a licence, so by default others may not reuse the code ([Documentation](PROJECT_ANALYSIS_DETAILED.md#documentation)).
- Proposed change: a Documentation section in the README and zsh in the prerequisites; a licence of the owner's choice; update the stated minimums with IMP-06 and IMP-07.
- Benefit: readers find the analysis, and reuse terms are clear.
- Effort: S. Risk: none.
- Dependencies: none.
- Acceptance criteria: the README links all four documents and the prerequisites match the code; a `LICENSE` file exists if the owner wants one.
- Status: README part addressed in the same change as this plan; the licence needs the owner's decision.

## Open issues

There are no open issues; none had been opened by 2026-12-16. There were no pull requests from others to review.

## Suggested order

1. Quick wins: merge the pull request for IMP-05 first, so the others get CI runs, then the one for IMP-01 together with [#1](https://github.com/saru2020/chatapp_with_python_react/pull/1), as each closes what the other leaves open, then those for IMP-03 and IMP-04; turn on Dependabot alerts (IMP-11); add the linters (IMP-09).
2. Next: IMP-07 straight after, because no Vite 5 release fixes GHSA-p4f5-76q4-ffq7 and IMP-01 only removes the exposure it needs; then IMP-06, frontend tests on the new toolchain (IMP-10), IMP-08, IMP-17 and IMP-12.
3. Later: IMP-13, IMP-14 and the licence in IMP-16; IMP-15 only if the project grows beyond a demo.
