# Chat App

Stack

- Frontend: React + Vite (port 5173)
- Backend: FastAPI + Uvicorn (port 8000)

Getting started

- Ensure Node.js 18+ and Python 3.10+
- Run `chmod +x ./start.sh` once
- Start both apps: `./start.sh`

URLs

- Frontend: http://localhost:5173
- Backend: http://localhost:8000

Notes

- No database. Messages are broadcast in-memory per room and not stored.
- Rooms are in-memory; restarting the backend clears them.
