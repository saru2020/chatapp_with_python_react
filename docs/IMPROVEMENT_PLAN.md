# Improvement plan

*Read time: 1 min*

For `main` at [52283f4](https://github.com/saru2020/chatapp_with_python_react/tree/52283f4329fee1686317c5ac17805e388526938c) (2025-09-15). Five items have pull requests; the rest are proposed. There are no open issues.

- **IMP-01, P0:** Bind both dev servers to localhost, so others on the network cannot read or post in rooms or reach the Vite dev server. Addressed in PR-PLACEHOLDER(fix/dev-servers-localhost).
- **IMP-02, P0:** Update Vite to 5.4.21, which stops the dev server serving files from outside the project. Addressed in [#1](https://github.com/saru2020/chatapp_with_python_react/pull/1).
- **IMP-03, P1:** Keep the name fixed inside a room and say when the server cannot be reached or the socket closes. Addressed in PR-PLACEHOLDER(fix/frontend-connection-handling).
- **IMP-04, P1:** Backend tests for rooms, the REST API and the WebSocket broadcast. Addressed in PR-PLACEHOLDER(test/backend-rooms).
- **IMP-05, P1:** CI that builds the frontend and checks the backend on every pull request. Addressed in PR-PLACEHOLDER(ci/add-checks).

Next come IMP-06, Python 3.11 or newer with current FastAPI and uvicorn, and IMP-07, a Vite major upgrade that clears the remaining npm audit findings. In scratch checks the backend tests passed unchanged on the new FastAPI and uvicorn, and the frontend built on Vite 8.

[Detailed improvement plan](IMPROVEMENT_PLAN_DETAILED.md).
