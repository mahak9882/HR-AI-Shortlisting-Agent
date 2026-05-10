"""
Async SQLite database using aiosqlite + SQLAlchemy.
Tables: candidates, scores, overrides, audit_logs, uploaded_files
"""
 
import logging
from datetime import datetime
from sqlalchemy import (
    Column, String, Float, Integer, Boolean,
    DateTime, Text, ForeignKey, JSON
)
from sqlalchemy.orm import DeclarativeBase, relationship
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
 
from config import get_settings
 
logger = logging.getLogger(__name__)
settings = get_settings()
 
engine = create_async_engine(settings.database_url, echo=False, future=True)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
 
 
class Base(DeclarativeBase):
    pass
 
 
# ── ORM Models ─────────────────────────────────────────────────────────────────
 
class UploadedFile(Base):
    __tablename__ = "uploaded_files"
 
    id           = Column(String, primary_key=True)
    filename     = Column(String, nullable=False)
    file_type    = Column(String)          # pdf | docx | json
    file_path    = Column(String)
    uploaded_at  = Column(DateTime, default=datetime.utcnow)
    job_run_id   = Column(String, index=True)
 
 
class Candidate(Base):
    __tablename__ = "candidates"
 
    id              = Column(String, primary_key=True)
    job_run_id      = Column(String, index=True)
    name            = Column(String)
    email           = Column(String)
    phone           = Column(String)
    total_score     = Column(Float, default=0.0)
    recommendation  = Column(String)       # HIRE | NO-HIRE | REVIEW
    structured_data = Column(JSON)         # parsed resume fields
    created_at      = Column(DateTime, default=datetime.utcnow)
 
    scores    = relationship("Score",    back_populates="candidate", cascade="all, delete")
    overrides = relationship("Override", back_populates="candidate", cascade="all, delete")
 
 
class Score(Base):
    __tablename__ = "scores"
 
    id                      = Column(String, primary_key=True)
    candidate_id            = Column(String, ForeignKey("candidates.id"))
    skills_score            = Column(Float, default=0.0)
    skills_justification    = Column(Text)
    experience_score        = Column(Float, default=0.0)
    experience_justification= Column(Text)
    education_score         = Column(Float, default=0.0)
    education_justification = Column(Text)
    projects_score          = Column(Float, default=0.0)
    projects_justification  = Column(Text)
    communication_score     = Column(Float, default=0.0)
    communication_justification = Column(Text)
    weighted_total          = Column(Float, default=0.0)
    scored_at               = Column(DateTime, default=datetime.utcnow)
    is_overridden           = Column(Boolean, default=False)
 
    candidate = relationship("Candidate", back_populates="scores")
 
 
class Override(Base):
    __tablename__ = "overrides"
 
    id           = Column(String, primary_key=True)
    candidate_id = Column(String, ForeignKey("candidates.id"))
    dimension    = Column(String)   # skills | experience | education | projects | communication | total
    old_score    = Column(Float)
    new_score    = Column(Float)
    reason       = Column(Text)
    override_by  = Column(String, default="HR")
    overridden_at= Column(DateTime, default=datetime.utcnow)
 
    candidate = relationship("Candidate", back_populates="overrides")
 
 
class AuditLog(Base):
    __tablename__ = "audit_logs"
 
    id         = Column(Integer, primary_key=True, autoincrement=True)
    job_run_id = Column(String, index=True)
    event      = Column(String)
    detail     = Column(Text)
    timestamp  = Column(DateTime, default=datetime.utcnow)
 
 
# ── DB Helpers ─────────────────────────────────────────────────────────────────
 
async def init_db():
    """Create all tables on startup."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables ready.")
 
 
async def get_db():
    """Dependency: yield an async DB session."""
    async with AsyncSessionLocal() as session:
        yield session
 