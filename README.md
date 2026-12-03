# TrustLens

TrustLens is a scam and phishing safety assistant. Visitors can check suspicious messages without creating an account; signed-in users can additionally report incidents to the community dashboard.

## Why this project matters

Scam detection is a practical trust-and-safety problem: the system must classify risky content, explain the result to users, accept community feedback, and keep the dashboard responsive as reports arrive. TrustLens is designed to demonstrate product sense, backend API design, frontend implementation, security awareness, and system design tradeoffs in one coherent project.

## Core Features

- Authenticated signup, login, and protected write operations with JWT access tokens.
- Anonymous message checking that does not persist the submitted text.
- Local URL structure checks. The server never fetches user-submitted links.
- Explainable detector with keyword, pattern, URL, urgency, impersonation, and payment-risk signals.
- Real-time Socket.IO feed for new submissions and community votes.
- Community voting with duplicate-vote protection.
- Search, pagination, category filtering, trending reports, and daily risk charts.
- Redis-backed dashboard cache with in-memory fallback for local development.
- Health and readiness endpoints for deployment platforms.
- Security headers, CORS restrictions, input sanitization, password hashing, and rate limits.
- Docker Compose for PostgreSQL, Redis, Flask API, and React frontend.
- Pytest API/unit tests and GitHub Actions CI.

**Detection transparency:** the current detector is rules-based, not machine learning. There is no reviewed dataset or trained model in this repository. The public API labels ML as `not_configured`; scores are heuristic and are not probabilities. “No obvious warning signs” does not mean safe.

## Stack

- Frontend: React, Vite, Recharts, Socket.IO client, lucide-react
- Backend: Flask, Flask-SocketIO, SQLAlchemy, Flask-JWT-Extended, Flask-Limiter
- Database: PostgreSQL in Docker, SQLite fallback for local development
- Cache: Redis in Docker, in-memory TTL fallback locally
- Deployment: Dockerfiles, Docker Compose, health endpoints
- Quality: Pytest, GitHub Actions

## Quick Start With Docker

```powershell
cd "C:\Users\bhuva\Documents\build-a-production-ready-full-stack"
Copy-Item backend\.env.example backend\.env
docker compose up --build
```

Open:

- Frontend: http://localhost:5173
- Backend API: http://localhost:5000
- Health: http://localhost:5000/health
- Readiness: http://localhost:5000/ready

## Local Development

Backend:

```powershell
cd "C:\Users\bhuva\Documents\build-a-production-ready-full-stack\backend"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python run.py
```

Frontend:

```powershell
cd "C:\Users\bhuva\Documents\build-a-production-ready-full-stack\frontend"
npm ci
npm run dev
```

For complete Windows setup, database details, troubleshooting, and Docker options, see [Run TrustLens](docs/RUN_TRUSTLENS.md). For a real API-backed walkthrough with fictional messages, see [Demo TrustLens](docs/DEMO_TRUSTLENS.md).

## Tests

Backend:

```powershell
cd "C:\Users\bhuva\Documents\build-a-production-ready-full-stack\backend"
python -m pytest -q
```

Frontend build check:

```powershell
cd "C:\Users\bhuva\Documents\build-a-production-ready-full-stack\frontend"
npm ci
npm test
npm run build
```

## Environment

Backend configuration lives in `backend/.env`.

```ini
FLASK_ENV=development
SECRET_KEY=replace-this-secret
JWT_SECRET_KEY=replace-this-jwt-secret
DATABASE_URL=sqlite:///trustlens.db
REDIS_URL=
CORS_ORIGINS=http://localhost:5173
RATELIMIT_STORAGE_URI=memory://
SOCKETIO_ASYNC_MODE=eventlet
```

For Docker Compose, the backend receives PostgreSQL and Redis URLs from `docker-compose.yml`.

## Documentation

- [API](docs/API.md)
- [System Design](docs/SYSTEM_DESIGN.md)
- [Security](docs/SECURITY.md)
- [Deployment](docs/DEPLOYMENT.md)
- [Resume and Interview Story](docs/RESUME_STORY.md)
- [Beginner Learning Guide](docs/LEARN_TRUSTLENS.md)
- [Interview Guide](docs/INTERVIEW_GUIDE.md)
- [Windows Run Guide](docs/RUN_TRUSTLENS.md)
- [Demonstration Walkthrough](docs/DEMO_TRUSTLENS.md)

## Production Checklist

- Replace default secrets and rotate them through a secret manager.
- Use managed PostgreSQL and Redis with backups enabled.
- Run behind TLS at a reverse proxy, load balancer, or platform edge.
- Restrict CORS origins to the deployed frontend domain.
- Add structured logs, request tracing, and metrics dashboards.
- Add a queue for asynchronous enrichment if detector latency grows.
- Add model evaluation data before calling the detector machine learning.
