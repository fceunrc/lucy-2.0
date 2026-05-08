# LUCY 2.0 - TOOLCHAIN & ENVIRONMENT

**Status:** Production Specification  
**Last Updated:** May 2026  
**Author:** Carlos

---

## 1. STACK OVERVIEW

```
Backend:        Python 3.12 + FastAPI + SQLAlchemy
Frontend:       Vue 3 + TypeScript + Vite
Database:       PostgreSQL 15
Cache/Queue:    Redis 7
Containers:     Docker 27 + docker-compose
Testing:        pytest + pytest-asyncio
CI/CD:          GitHub Actions (optional)
Deployment:     DonWeb VPS (4 cores, 64GB RAM)
OS:             Ubuntu 24.04 LTS
```

---

## 2. BACKEND STACK

### 2.1 Python Version

**Python 3.12**

```bash
# Check version
python3 --version
# Output: Python 3.12.x
```

**Why 3.12:**
- ✅ Latest stable LTS
- ✅ Type hints fully mature
- ✅ Performance improvements
- ✅ Support until Oct 2028
- ✅ asyncio production-ready

**Installation:**
```bash
# Ubuntu 24.04 comes with 3.12
sudo apt update
sudo apt install python3.12 python3.12-venv python3.12-dev

# Or: use pyenv (recommended for multiple versions)
curl https://pyenv.run | bash
pyenv install 3.12.0
pyenv local 3.12.0
```

---

### 2.2 Python Framework: FastAPI

**Version: 0.104.1** (latest stable)

```python
# requirements.txt
fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0
pydantic-settings==2.1.0
sqlalchemy==2.0.23
alembic==1.12.1
```

**Why FastAPI:**
- ✅ Type hints required (forces good code)
- ✅ Async/await native (fast)
- ✅ Automatic OpenAPI docs (Swagger UI)
- ✅ Pydantic validation (no surprises)
- ✅ Lightweight (vs Django)
- ✅ Easy to learn and test

**Uvicorn:**
- ASGI server (async)
- Runs FastAPI
- Production-ready with `--workers` flag

---

### 2.3 ORM: SQLAlchemy 2.0

**Version: 2.0.23**

```python
# Core
sqlalchemy[postgresql]==2.0.23
alembic==1.12.1  # Migrations
psycopg[binary]==3.1.13  # PostgreSQL driver
```

**Why SQLAlchemy:**
- ✅ Full ORM (similar to Laravel Eloquent)
- ✅ Type hints with `Mapped[]`
- ✅ Alembic migrations (like Laravel migrations)
- ✅ Relationships (Student.accounts)
- ✅ Flexible queries (raw SQL when needed)

**Example:**
```python
from sqlalchemy import Column, String, DateTime
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class Student(Base):
    __tablename__ = "students"
    
    id: str = Column(String(36), primary_key=True)
    dni: str = Column(String(20), unique=True)
    email: str = Column(String(255))
    estado: str = Column(String(50))
    created_at: datetime = Column(DateTime, default=datetime.utcnow)
```

---

### 2.4 Async Task Queue: Celery + Redis

**Versions:**
```python
celery==5.3.4
redis==5.0.1
```

**Why Celery + Redis:**
- ✅ Same concept as Laravel Jobs + Redis
- ✅ Distributed task processing
- ✅ Retry logic built-in
- ✅ Monitoring via Flower (optional)
- ✅ Scales horizontally

**Example:**
```python
from celery import Celery

app = Celery('lucy')

@app.task(bind=True, max_retries=3)
def process_student(self, student_id: str):
    try:
        # Do work
        return {"status": "success"}
    except Exception as exc:
        raise self.retry(exc=exc, countdown=60)
```

---

### 2.5 Validation & Serialization: Pydantic

**Version: 2.5.0**

```python
from pydantic import BaseModel, Field, EmailStr

class StudentSchema(BaseModel):
    id: str
    dni: str
    email: EmailStr
    estado: str
    
    model_config = {"from_attributes": True}  # ORM mode
```

**Why:**
- ✅ Type validation (no surprises)
- ✅ Custom validators
- ✅ JSON serialization
- ✅ Auto-docs generation
- ✅ Error messages are clear

---

### 2.6 Testing: pytest + pytest-asyncio

**Versions:**
```python
pytest==7.4.3
pytest-asyncio==0.21.1
pytest-cov==4.1.0
httpx==0.25.2  # async HTTP client for testing
```

**Why pytest:**
- ✅ Simple syntax (no unittest boilerplate)
- ✅ Fixtures (setup/teardown)
- ✅ Async support (FastAPI is async)
- ✅ Coverage reports
- ✅ Parallel execution

**Example:**
```python
import pytest
from httpx import AsyncClient
from main import app

@pytest.mark.asyncio
async def test_sync_sial():
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post("/api/sync/sial")
        assert response.status_code == 202
        assert response.json()["status"] == "queued"
```

---

### 2.7 Environment Management: python-dotenv

**Version: 1.0.0**

```python
python-dotenv==1.0.0
```

```bash
# .env (never commit)
DATABASE_URL=postgresql://user:pass@localhost/lucy
REDIS_URL=redis://localhost:6379/0
SIAL_API_KEY=xxx
SIAL_API_URL=https://sial.unrc.edu.ar/api
```

---

## 3. FRONTEND STACK

### 3.1 Node.js + npm

**Version: 20.x LTS**

```bash
# Install via nvm (recommended)
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash
nvm install 20
nvm use 20

# Verify
node --version  # v20.x.x
npm --version   # 10.x.x
```

**Why Node 20:**
- ✅ LTS (support until 2026)
- ✅ npm 10 (latest stable)
- ✅ Performance improvements
- ✅ Wide ecosystem

---

### 3.2 Vue 3 + TypeScript

**Versions:**
```json
{
  "dependencies": {
    "vue": "^3.3.8",
    "vue-router": "^4.2.5",
    "pinia": "^2.1.6"
  },
  "devDependencies": {
    "typescript": "^5.3.3",
    "@vitejs/plugin-vue": "^5.0.0",
    "vite": "^5.0.7"
  }
}
```

**Why Vue 3:**
- ✅ Composition API (modern, cleaner)
- ✅ Type hints with TypeScript
- ✅ Smaller bundle size
- ✅ You already know Vue (PrimeVue experience)
- ✅ Great docs

---

### 3.3 Build Tool: Vite

**Version: 5.0.7**

```bash
npm create vite@latest lucy-frontend -- --template vue-ts
cd lucy-frontend
npm install
npm run dev
```

**Why Vite:**
- ✅ Lightning fast (HMR)
- ✅ Modern (ES modules)
- ✅ Small config
- ✅ Production-optimized

**Build commands:**
```json
{
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview",
    "type-check": "vue-tsc --noEmit"
  }
}
```

---

### 3.4 Component Library: PrimeVue (Optional but recommended)

**Version: 14.0.0** (Vue 3)

```json
{
  "dependencies": {
    "primevue": "^14.0.0",
    "primeicons": "^6.0.1"
  }
}
```

**Why PrimeVue:**
- ✅ You know it from experience
- ✅ Professional UI components
- ✅ DataTable (you love it)
- ✅ Responsive design
- ✅ Good docs

**Alternative:** TailwindCSS + shadcn/ui (if you want to learn)

---

### 3.5 HTTP Client: axios

**Version: 1.6.2**

```python
axios==1.6.2
```

```typescript
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000/api',
  headers: { 'Content-Type': 'application/json' }
});

export default api;
```

---

### 3.6 Real-Time: Socket.IO

**Version: 4.7.2**

```json
{
  "dependencies": {
    "socket.io-client": "^4.7.2"
  }
}
```

**For WebSocket connection to FastAPI:**
```python
# Backend: python-socketio
python-socketio==5.9.0
python-engineio==4.7.1
aioredis==2.0.1  # For scaling across workers
```

```typescript
// Frontend: connect to WebSocket
import { io } from 'socket.io-client';

const socket = io('http://localhost:8000', {
  reconnection: true,
  reconnectionDelay: 1000,
  reconnectionAttempts: 10
});

socket.on('queue_update', (data) => {
  console.log('Queue status:', data);
});
```

---

## 4. DATABASE

### 4.1 PostgreSQL 15

**Installation:**
```bash
# Ubuntu 24.04
sudo apt install postgresql-15 postgresql-contrib-15

# Verify
psql --version  # psql (PostgreSQL) 15.x
```

**Create database:**
```sql
CREATE DATABASE lucy_db;
CREATE USER lucy WITH PASSWORD 'secure_password';
ALTER ROLE lucy SET client_encoding TO 'utf8';
ALTER ROLE lucy SET default_transaction_isolation TO 'read committed';
ALTER ROLE lucy SET default_transaction_deferrable TO on;
ALTER ROLE lucy SET default_timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE lucy_db TO lucy;
```

**Connection string:**
```
postgresql://lucy:secure_password@localhost:5432/lucy_db
```

**Why PostgreSQL 15:**
- ✅ Latest stable
- ✅ JSON support (for audit logs)
- ✅ ENUM types
- ✅ Reliability
- ✅ Good with SQLAlchemy

---

### 4.2 Migrations: Alembic

**Version: 1.12.1**

```bash
# Initialize
alembic init alembic

# Create migration
alembic revision --autogenerate -m "Create students table"

# Apply
alembic upgrade head

# Downgrade
alembic downgrade -1
```

---

## 5. CACHE & QUEUE

### 5.1 Redis 7

**Installation:**
```bash
# Ubuntu 24.04
sudo apt install redis-server

# Verify
redis-cli --version  # Redis server v=7.x.x
```

**Start:**
```bash
redis-server  # or systemctl start redis-server
redis-cli     # Test connection
```

**Uses:**
- Session cache
- Job queue (Celery)
- Real-time updates (WebSocket)

---

## 6. CONTAINERIZATION

### 6.1 Docker 27 + docker-compose

**Installation:**
```bash
# Ubuntu 24.04
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# Verify
docker --version  # Docker version 27.x.x
docker-compose --version  # Docker Compose version v2.x.x
```

---

### 6.2 Dockerfile (Backend)

```dockerfile
# backend/Dockerfile

FROM python:3.12-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app
COPY . .

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health')"

# Run
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

### 6.3 Dockerfile (Frontend)

```dockerfile
# frontend/Dockerfile

# Build stage
FROM node:20-alpine as build

WORKDIR /app
COPY package*.json .
RUN npm ci
COPY . .
RUN npm run build

# Production stage
FROM nginx:alpine

COPY nginx.conf /etc/nginx/nginx.conf
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

---

### 6.4 docker-compose.yml

```yaml
version: '3.8'

services:
  # Backend API
  backend:
    build: ./backend
    container_name: lucy-backend
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://lucy:password@db:5432/lucy_db
      REDIS_URL: redis://redis:6379/0
      SIAL_API_KEY: ${SIAL_API_KEY}
      SIAL_API_URL: ${SIAL_API_URL}
    depends_on:
      db:
        condition: service_healthy
      redis:
        condition: service_started
    volumes:
      - ./backend:/app
    command: uvicorn app.main:app --host 0.0.0.0 --reload

  # Frontend
  frontend:
    build: ./frontend
    container_name: lucy-frontend
    ports:
      - "3000:80"
    depends_on:
      - backend
    volumes:
      - ./frontend/src:/app/src

  # Database
  db:
    image: postgres:15-alpine
    container_name: lucy-db
    ports:
      - "5432:5432"
    environment:
      POSTGRES_USER: lucy
      POSTGRES_PASSWORD: password
      POSTGRES_DB: lucy_db
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U lucy"]
      interval: 10s
      timeout: 5s
      retries: 5

  # Cache & Queue
  redis:
    image: redis:7-alpine
    container_name: lucy-redis
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

  # Celery Worker (Job Processor)
  celery-worker:
    build: ./backend
    container_name: lucy-celery
    command: celery -A app.celery_app worker --loglevel=info
    environment:
      DATABASE_URL: postgresql://lucy:password@db:5432/lucy_db
      REDIS_URL: redis://redis:6379/0
    depends_on:
      - db
      - redis
    volumes:
      - ./backend:/app

volumes:
  postgres_data:
  redis_data:
```

**Run:**
```bash
docker-compose up -d
docker-compose logs -f backend
docker-compose down
```

---

## 7. PROJECT STRUCTURE

```
lucy-2.0/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py           # FastAPI app
│   │   ├── celery_app.py     # Celery setup
│   │   ├── models/           # SQLAlchemy models
│   │   ├── schemas/          # Pydantic schemas
│   │   ├── services/         # Business logic
│   │   ├── api/              # API routes
│   │   ├── jobs/             # Celery tasks
│   │   └── config.py         # Settings
│   ├── tests/
│   │   ├── test_models.py
│   │   ├── test_api.py
│   │   └── test_jobs.py
│   ├── migrations/           # Alembic
│   ├── requirements.txt
│   ├── .env
│   ├── Dockerfile
│   └── README.md
│
├── frontend/
│   ├── src/
│   │   ├── pages/            # Vue pages
│   │   ├── components/       # Vue components
│   │   ├── composables/      # Vue composables
│   │   ├── stores/           # Pinia stores
│   │   ├── api/              # API client
│   │   ├── App.vue
│   │   └── main.ts
│   ├── public/
│   ├── package.json
│   ├── vite.config.ts
│   ├── Dockerfile
│   ├── nginx.conf
│   └── README.md
│
├── docker-compose.yml
├── .env.example
└── README.md (main)
```

---

## 8. DEVELOPMENT WORKFLOW

### 8.1 Local Setup

```bash
# Clone
git clone <repo>
cd lucy-2.0

# Backend
cd backend
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

---

### 8.2 With Docker (Recommended)

```bash
docker-compose up -d
# Backend: http://localhost:8000
# Frontend: http://localhost:3000
# Docs: http://localhost:8000/docs
```

---

### 8.3 Testing

```bash
# Backend
cd backend
pytest                    # All tests
pytest -v               # Verbose
pytest --cov           # Coverage report
pytest -k test_sync    # Specific test

# Frontend
cd frontend
npm run type-check      # TypeScript check
npm test               # Jest (if configured)
```

---

## 9. SUMMARY TABLE

| Layer | Tech | Version | Why |
|-------|------|---------|-----|
| **Backend** | Python | 3.12 | Modern, type-safe, async |
| | FastAPI | 0.104 | Fast, async, self-documenting |
| | SQLAlchemy | 2.0 | Full ORM, type hints |
| | Celery | 5.3 | Job queuing, retry logic |
| **Frontend** | Node.js | 20 LTS | Stable, mature ecosystem |
| | Vue 3 | 3.3 | Simple, you know it |
| | TypeScript | 5.3 | Type safety |
| | Vite | 5.0 | Fast, modern build tool |
| **Database** | PostgreSQL | 15 | Reliable, JSON support |
| | Redis | 7 | Cache, queue, real-time |
| **Containers** | Docker | 27 | Isolation, reproducibility |
| | docker-compose | 2.x | Local orchestration |
| **Testing** | pytest | 7.4 | Simple, async-friendly |

---

## 10. IMPORTANT NOTES

### 10.1 Versions are PINNED

**Why pinning?**
- Reproducibility (same build every time)
- No surprises
- Easy rollback

```txt
# requirements.txt (backend)
fastapi==0.104.1  # Pinned, not ~0.104
sqlalchemy==2.0.23  # Pinned, not >=2.0

# package.json (frontend)
"vue": "3.3.8"  # Pinned exact version
```

### 10.2 Upgrades Plan

- Monthly: Check security updates
- Quarterly: Upgrade minor versions
- Annually: Upgrade major versions (with tests)

### 10.3 Local vs Docker

**Local (development):**
- Fast iteration
- Easier debugging
- Requires manual setup

**Docker (production + testing):**
- Reproducible
- Clean isolation
- Mimics production

**Recommendation:** Use local for fast dev, Docker for final testing.

---

**Last Updated:** May 2026  
**Next Review:** Q3 2026 (version updates)
