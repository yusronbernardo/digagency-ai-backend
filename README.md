# AI Business Automation & Data API (FastAPI + PostgreSQL + Docker)

A production-ready backend service built with **Python FastAPI**, **PostgreSQL (SQLAlchemy)**, **Docker Compose**, **Caddy Reverse Proxy**, **GitHub Actions CI/CD**, and **Multi-Provider LLM Integration** (OpenAI, Anthropic Claude, Google Gemini).

## Architecture

```text
Client / Frontend ──► Caddy Reverse Proxy (HTTPS / SSL)
                           │
                           ▼
                    FastAPI Backend (Python 3.12)
                     ├── /health
                     ├── /api/v1/analyze/text   (AI text automation)
                     ├── /api/v1/analyze/csv    (CSV parser + AI insights)
                     └── /api/v1/jobs           (Job history)
                           │
              ┌────────────┴────────────┐
              ▼                         ▼
      PostgreSQL 16             Multi-LLM API
   (AnalysisJob History)   (OpenAI / Claude / Gemini)
```

## Quick Start with Docker (Recommended)

```bash
cp .env.example .env
docker compose up --build
```

Open interactive Swagger API docs at `http://localhost:8000/docs` (or via Caddy at `http://localhost/docs`).

## Local Development (Without Docker)

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Running Automated Tests

```bash
pytest -v
```
