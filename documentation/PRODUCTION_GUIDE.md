# Production Deployment, Architecture & Admin Guide

Welcome to the **ParkSense AI** production guide. This document outlines the technical architecture, database schemas, local setup procedures, production Docker orchestration, ML pipeline operations, and system administration routines.

---

## 1. Architecture Overview

ParkSense AI is structured as a premium, low-latency, modular distributed system:

```mermaid
graph TD
    User([Web Browser Client]) -->|HTTPS Port 80/443| Nginx[Nginx Reverse Proxy]
    Nginx -->|Serves Static Files| HTML[Compiled Vite React SPA]
    Nginx -->|Proxies Requests /api| FastAPI[FastAPI Backend Server]
    Nginx -->|Proxies Sockets /ws| FastAPI
    FastAPI -->|Async Session Queries| Postgres[(PostgreSQL 17 DB)]
    FastAPI -->|In-Memory Cache TTL| Cache[(External API Cache)]
    Prometheus[Prometheus Metrics] -->|Scrapes /metrics| FastAPI
```

- **Frontend (Vite, React, TypeScript, Tailwind)**: A modern Single Page Application (SPA) utilizing modular states, custom hooks, and Tailwind CSS.
- **Backend (FastAPI, Python)**: Asynchronous REST and WebSocket server. Directs request lifecycle via repository and service patterns.
- **Reverse Proxy (Nginx)**: Handles SSL termination, gzip compression, client-side static assets rendering, and request routing.
- **Database (PostgreSQL 17)**: Handles spatial coordinates via Haversine distance calculations and allocation locks.
- **Monitoring (Prometheus)**: Scraping FastAPI throughput and latency metrics at `/metrics` endpoints.

---

## 2. Database Schema

The relational schema is configured in PostgreSQL:

### `users`
- `id` (VARCHAR(50), PK): Unique user identifier.
- `email` (VARCHAR(100), Unique Index): User email address.
- `hashed_password` (VARCHAR(255)): Cryptographically secure bcrypt hash.
- `full_name` (VARCHAR(100)): User display name.
- `is_active` (BOOLEAN): Activity status flag.
- `is_admin` (BOOLEAN): Authorization level flag.
- `created_at` / `updated_at` (TIMESTAMPTZ): Audit records.

### `user_preferences`
- `user_id` (VARCHAR(50), PK, FK users.id): Reference to user.
- `preferred_parking_type` (VARCHAR(50)): e.g. `'garage'`.
- `max_price` (FLOAT): Cost ceiling filter.
- `max_walking_distance_m` (FLOAT): Proximity walking ceiling.
- `require_ev` / `prefer_covered` / `require_accessible` (BOOLEAN): Personalization constraints.

### `user_favorites` (Join Table)
- `user_id` (VARCHAR(50), PK, FK users.id)
- `lot_id` (VARCHAR(50), PK, FK parking_lots.id)

### `parking_zones`
- `id` (VARCHAR(50), PK)
- `name` (VARCHAR(100))

### `parking_lots`
- `id` (VARCHAR(50), PK)
- `name` (VARCHAR(100))
- `latitude` / `longitude` (DOUBLE PRECISION)
- `capacity` (INTEGER)
- `price_per_hour` (DOUBLE PRECISION)
- `parking_zone_id` (VARCHAR(50), FK parking_zones.id)

---

## 3. Local Installation & Developer Setup

### Prerequisite Checklist
- Python 3.12+
- Node.js 20+
- PostgreSQL 17+

### 1. Database Creation
Create a PostgreSQL database:
```sql
CREATE DATABASE parksense_ai;
```

### 2. Backend Installation
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Or .venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### 3. Database Migration & Seeding
Apply Alembic migrations and seed the database with Oakland synthetic assets:
```bash
alembic upgrade head
python app/database/seed.py
```

### 4. Frontend Installation
```bash
cd ../frontend
npm install
```

### 5. Running in Development
- **Backend**: `uvicorn app.main:app --reload --port 8000`
- **Frontend**: `npm run dev`

---

## 4. Production Container Deployment

Production deployment is fully orchestrated using **Docker Compose**.

### 1. Configure Production Secrets
Create a `.env` file at the root of your project:
```env
DATABASE_URL=postgresql+psycopg://postgres:your_db_password@db:5432/parksense_ai
JWT_SECRET_KEY=your_production_jwt_secret_key_here
GOOGLE_MAPS_API_KEY=your_google_maps_api_key
OPENWEATHERMAP_API_KEY=your_openweathermap_api_key
```

### 2. Run the Container Cluster
Build and start all services (Nginx proxy, Frontend compiler, Backend FastAPI, Postgres, and Prometheus metrics):
```bash
docker compose -f docker-compose.prod.yml up --build -d
```

### 3. Run Container Migrations
Apply DB tables schema inside the running backend container:
```bash
docker exec -it parksense_backend_prod alembic upgrade head
```

---

## 5. Machine Learning Operations (MLOps)

### Model Metadata Retrieval
The FastAPI backend exposes the version and training parameters of the best-performing model at `/api/v1/predictions/metadata`.

### Retraining & Heuristics Heuristic
1. Save the new model pickle to `ml/saved_models/best_model.pkl`.
2. Update the model features pipeline inside `ml/preprocessing/preprocessor.pkl`.
3. Restart the backend container (`docker restart parksense_backend_prod`) to reload the memory-mapped artifacts during context start.

---

## 6. Administrator Guide

### Prometheus Scraping
Prometheus metrics are collected automatically at `http://localhost:9090`. Ensure the target scraping status displays `UP` for `fastapi-backend`.

### Log Streaming & Centralization
All logs from uvicorn and app layers are written to stdout/stderr. Administrators can view logs via docker daemon queries:
```bash
docker logs -f parksense_backend_prod
```
