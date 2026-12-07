import csv
import io
from fastapi import Depends, FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.config import settings
from app.database import Base, engine, get_db
from app.models import AnalysisJob
from app.schemas import AnalysisJobResponse, HealthResponse, TextAnalysisRequest
from app.services.ai_service import resolve_provider, run_ai_analysis

# Buat tabel otomatis saat aplikasi start (untuk production besar gunakan Alembic)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="Production-ready Python FastAPI + PostgreSQL + Docker + Multi-LLM Automation API.",
)


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/docs")


@app.get("/health", response_model=HealthResponse, tags=["System"])
def health_check():
    db_type = (
        "postgresql"
        if settings.DATABASE_URL.startswith("postgresql")
        else "sqlite-local"
    )
    return HealthResponse(
        status="ok",
        database=db_type,
        active_provider=resolve_provider(),
    )


@app.post(
    "/api/v1/analyze/text",
    response_model=AnalysisJobResponse,
    tags=["AI Automation"],
)
def analyze_text(payload: TextAnalysisRequest, db: Session = Depends(get_db)):
    summary, provider = run_ai_analysis(
        content=payload.content,
        instruction=payload.instruction,
        requested_provider=payload.provider,
    )

    job = AnalysisJob(
        job_type="text",
        source_name=payload.title,
        provider=provider,
        input_preview=payload.content[:300],
        ai_summary=summary,
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


@app.post(
    "/api/v1/analyze/csv",
    response_model=AnalysisJobResponse,
    tags=["AI Automation"],
)
async def analyze_csv(
    file: UploadFile = File(...),
    instruction: str = Form(
        default="Analisis tren utama dari data CSV ini dan berikan 3 rekomendasi bisnis."
    ),
    provider: str | None = Form(default=None),
    db: Session = Depends(get_db),
):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="File harus berformat .csv")

    raw_bytes = await file.read()
    try:
        text_stream = io.StringIO(raw_bytes.decode("utf-8-sig"))
        reader = list(csv.DictReader(text_stream))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Gagal membaca CSV: {exc}")

    if not reader:
        raise HTTPException(status_code=400, detail="File CSV kosong")

    columns = list(reader[0].keys())
    sample_rows = reader[:15]
    structured_context = (
        f"Nama File: {file.filename}\n"
        f"Total Baris: {len(reader)}\n"
        f"Kolom: {', '.join(columns)}\n"
        f"Sampel 15 Baris Pertama:\n{sample_rows}"
    )

    summary, used_provider = run_ai_analysis(
        content=structured_context,
        instruction=instruction,
        requested_provider=provider,
    )

    job = AnalysisJob(
        job_type="csv",
        source_name=file.filename,
        provider=used_provider,
        input_preview=f"{len(reader)} rows | cols: {', '.join(columns)}",
        ai_summary=summary,
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


@app.get(
    "/api/v1/jobs",
    response_model=list[AnalysisJobResponse],
    tags=["History"],
)
def list_jobs(limit: int = 20, db: Session = Depends(get_db)):
    return (
        db.query(AnalysisJob)
        .order_by(AnalysisJob.created_at.desc())
        .limit(min(limit, 100))
        .all()
    )
