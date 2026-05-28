# Market Pulse

Personal stock watchlist tracker that detects significant moves (>2% close-to-close) daily after market close, runs an LLM causal attribution pipeline, and displays results in a feed UI.

## Stack
- **Frontend**: Next.js 14 (App Router) + TypeScript + Tailwind CSS
- **Backend**: FastAPI (Python 3.11+) + APScheduler
- **Database**: Supabase (Postgres)
- **LLM**: OpenAI GPT-4o

## Getting Started

### Prerequisites
- Node.js 20+
- Python 3.11+
- Docker + Docker Compose (optional)
- Supabase project

### Environment
Copy `.env.example` to `.env` and fill in all values.

### Run with Docker
```bash
docker compose up --build
```

### Run locally
```bash
# Frontend
cd frontend && npm install && npm run dev

# Backend
cd backend && pip install -r requirements.txt && uvicorn main:app --reload --port 8000
```

### Database
Apply the schema to your Supabase project:
```bash
psql $DATABASE_URL -f supabase/schema.sql
```

## Project Structure
```
/frontend        ← Next.js 14 app (port 3000)
/backend         ← FastAPI app (port 8000)
/supabase        ← SQL schema + migrations
docker-compose.yml
.env.example
```
