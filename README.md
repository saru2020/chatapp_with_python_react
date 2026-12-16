# Chat App

Stack

- Frontend: React + Vite (port 5173)
- Backend: FastAPI + Uvicorn (port 8000)

Documentation

- [Project analysis](docs/PROJECT_ANALYSIS.md): what the app is, how it works, its state and main risks. Detailed version: [PROJECT_ANALYSIS_DETAILED.md](docs/PROJECT_ANALYSIS_DETAILED.md).
- [Improvement plan](docs/IMPROVEMENT_PLAN.md): prioritised fixes and upgrades, and which pull requests address them. Detailed version: [IMPROVEMENT_PLAN_DETAILED.md](docs/IMPROVEMENT_PLAN_DETAILED.md).

Getting started

- Ensure Node.js 18+, Python 3.10+ and zsh (`start.sh` runs under zsh)
- Run `chmod +x ./start.sh` once
- Start both apps: `./start.sh`

URLs

- Frontend: http://localhost:5173
- Backend: http://localhost:8000

Notes

- No database. Messages are broadcast in-memory per room and not stored.
- Rooms are in-memory; restarting the backend clears them.
