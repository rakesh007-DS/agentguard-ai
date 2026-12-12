# AgentGuard AI frontend

Next.js app that serves the Ops Arena dashboard and proxies `/api/agentguard/*` to the FastAPI backend (see `next.config.ts`, `BACKEND_URL`).

```bash
cd frontend
npm install
BACKEND_URL=http://127.0.0.1:8000 npm run dev
```

Static dashboard pages live in `public/`: `ops-arena.html`, `admin.html` and `login.html`. In Docker, run everything from the repository root with `docker compose up --build`.
