# Backend (FastAPI)

- Dev server: `uvicorn app.main:app --reload --port 8000`
- Endpoints: `GET /rooms`, `POST /rooms`, `WS /ws/{roomId}?username=`
- No persistence; in-memory broadcasting only.
