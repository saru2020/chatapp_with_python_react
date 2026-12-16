# Improvement plan

*Read time: 1 min*

For `main` at [52283f4](https://github.com/saru2020/chatapp_with_python_react/tree/52283f4329fee1686317c5ac17805e388526938c) (2025-09-15). Five items have pull requests, the README part of IMP-16 is done in this change, and the rest are proposed. There are no open issues.

- **IMP-01, P0:** Bind both dev servers to localhost, so others on the network cannot read or post in rooms or reach the Vite dev server, which the critical advisory GHSA-p4f5-76q4-ffq7 needs. Addressed in [#4](https://github.com/saru2020/chatapp_with_python_react/pull/4).
- **IMP-07, P0:** Upgrade to Vite 8.4.4, or to 6.4.6 if Node.js 18 must keep working; no 5.x release fixes the advisory. Proposed.
- **IMP-02, P0:** Update Vite to 5.4.21, which stops the dev server serving files from outside the project. Addressed in [#1](https://github.com/saru2020/chatapp_with_python_react/pull/1).
- **IMP-03, P1:** Keep the name fixed inside a room and say when the server cannot be reached or the socket closes. Addressed in [#5](https://github.com/saru2020/chatapp_with_python_react/pull/5).
- **IMP-04 and IMP-05, P1:** Backend tests, and CI that builds the frontend and checks the backend on every pull request. Addressed in [#3](https://github.com/saru2020/chatapp_with_python_react/pull/3) and [#2](https://github.com/saru2020/chatapp_with_python_react/pull/2).

Next comes IMP-06, Python 3.11 or newer with current FastAPI and uvicorn; in a scratch check the backend tests passed unchanged on the new versions. Merge the CI pull request first, so the others get CI runs.

[Detailed improvement plan](IMPROVEMENT_PLAN_DETAILED.md).
