# Run TrustLens on Windows

These steps run the existing Flask API and React frontend on your laptop. They use SQLite for local data and do not require Docker, PostgreSQL, or Redis. Redis is optional; the app falls back to an in-memory cache.

## Requirements

- Windows 10 or 11
- Python 3.10 or newer
- Node.js 22 or newer with npm
- PowerShell

## Open the project

Open PowerShell and move to the verified project directory:

```powershell
cd "C:\Users\bhuva\Documents\build-a-production-ready-full-stack"
```

## Configure and start the backend

In the first PowerShell window:

```powershell
cd "C:\Users\bhuva\Documents\build-a-production-ready-full-stack\backend"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python run.py
```

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that window, then activate again. The example environment uses SQLite at `backend/trustlens.db`. Flask currently creates the existing tables at startup; do not delete that database if you want to preserve local community reports. Redis is not required for this SQLite setup.

The API listens on `http://localhost:5000`. Check `http://localhost:5000/health` for liveness. The readiness endpoint is `http://localhost:5000/ready`.

## Install and start the frontend

Open a second PowerShell window:

```powershell
cd "C:\Users\bhuva\Documents\build-a-production-ready-full-stack\frontend"
npm ci
npm run dev
```

Open `http://localhost:5173`. The anonymous checker calls the API at `http://localhost:5000/api` by default. Checks are not stored. Sign-in gives access to community reporting and dashboard functions.

## Run tests and production build

Backend, from the backend folder with its virtual environment active:

```powershell
python -m pytest -q
```

Frontend, from the frontend folder:

```powershell
npm test
npm run build
```

## Stop the application

Press `Ctrl+C` in each window. Local database content remains in `backend/trustlens.db`.

## Troubleshooting

- `python` not found: install Python and enable its PATH option, then reopen PowerShell.
- `npm` not found: install Node.js 22 or later and reopen PowerShell.
- `npm ci` fails: confirm the committed `package-lock.json` exists and the network can reach the npm registry.
- Frontend cannot reach API: ensure the backend is running on port 5000 and visit the frontend at `localhost:5173` (the default CORS origin).
- Port 5000 or 5173 is occupied: stop the process using it or adjust the backend port and Vite command, and update `CORS_ORIGINS` to match.
- Backend import errors: confirm the backend virtual environment is active and rerun `python -m pip install -r requirements.txt`.
- SQLite data is missing: check `backend/trustlens.db`; the database path is relative to the backend process working directory.

## Docker alternative

Docker Compose uses PostgreSQL and Redis and requires Docker Desktop. From the project root, create `backend/.env` from `.env.example`, then run:

```powershell
docker compose up --build
```

The frontend is at `http://localhost:5173`; API at `http://localhost:5000`. Stop with `Ctrl+C`, or `docker compose down`. Do not add `-v` if you need to keep the PostgreSQL volume.
