from datetime import datetime
from pydantic import BaseModel, Field


class TextAnalysisRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=120, examples=["Laporan Penjualan Mei"])
    content: str = Field(..., min_length=10, max_length=10000)
    instruction: str = Field(
        default="Ringkas poin utama dan berikan 3 rekomendasi aksi bisnis.",
        max_length=500,
    )
    provider: str | None = Field(default=None, examples=["gemini", "openai", "claude", "demo"])


class AnalysisJobResponse(BaseModel):
    id: int
    job_type: str
    source_name: str
    provider: str
    input_preview: str
    ai_summary: str
    created_at: datetime

    model_config = {"from_attributes": True}


class HealthResponse(BaseModel):
    status: str
    database: str
    active_provider: str
