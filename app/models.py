from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Integer, String, Text

from app.database import Base


class AnalysisJob(Base):
    """Menyimpan riwayat analisis teks & CSV ke PostgreSQL."""

    __tablename__ = "analysis_jobs"

    id = Column(Integer, primary_key=True, index=True)
    job_type = Column(String(32), nullable=False, index=True)  # "text" | "csv"
    source_name = Column(String(160), nullable=False)
    provider = Column(String(32), nullable=False)
    input_preview = Column(Text, nullable=False)
    ai_summary = Column(Text, nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
