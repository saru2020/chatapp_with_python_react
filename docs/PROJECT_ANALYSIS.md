# Project analysis

*Read time: 1 min*

Based on `main` at [52283f4](https://github.com/saru2020/chatapp_with_python_react/tree/52283f4329fee1686317c5ac17805e388526938c) (2025-09-15).

Chat App is a small real-time chat demo: pick a name, join a room, and every message goes to everyone in it. Nothing is stored. It suits local WebSocket experiments, not a shared network.

The FastAPI backend (`backend/app`) keeps rooms and sockets in memory and relays each message to the room. The React 18 frontend (`frontend/src`, built with Vite) polls the room list every two seconds and opens one WebSocket per room. `start.sh` starts both, on ports 8000 and 5173.

It is about 320 lines of code in one commit and works as described: the backend ran on Python 3.9, 3.10, 3.13 and 3.14, and the frontend built on Node.js 18, 22 and 24. The top three risks:

1. Both dev servers listen on every network interface, so anyone on the network can read and post in any room and, through critical advisory GHSA-p4f5-76q4-ffq7, run code. [#1](https://github.com/saru2020/chatapp_with_python_react/pull/1) stops Vite 5.4.6 serving files outside the project to any site, but no Vite 5 release fixes the advisory. [#4](https://github.com/saru2020/chatapp_with_python_react/pull/4) binds both to localhost; a Vite major upgrade fixes the flaw.
2. The stack is dated: FastAPI 0.115 pins an old Starlette, and the README minimums, Python 3.10 and Node.js 18, are past end of life.
3. There were no tests or CI, and the page gave no sign of a lost connection. Addressed in [#3](https://github.com/saru2020/chatapp_with_python_react/pull/3), [#2](https://github.com/saru2020/chatapp_with_python_react/pull/2) and [#5](https://github.com/saru2020/chatapp_with_python_react/pull/5).

To run it, follow the [README](../README.md). [Detailed analysis](PROJECT_ANALYSIS_DETAILED.md).
