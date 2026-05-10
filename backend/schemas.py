"""
Pydantic schemas for request validation and response serialization.
Using strict typing to reduce hallucination surface and enforce structure.
"""
 
from __future__ import annotations
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, field_validator
 
 
# ── Scoring ────────────────────────────────────────────────────────────────────
 
class DimensionScore(BaseModel):
    score: float = Field(..., ge=0, le=10, description="Score 0–10")
    justification: str = Field(..., min_length=5)
 
 
class RubricScores(BaseModel):
    """Structured rubric — exactly 5 mandatory dimensions."""
    skills:        DimensionScore
    experience:    DimensionScore
    education:     DimensionScore
    projects:      DimensionScore
    communication: DimensionScore
 
    @property
    def weighted_total(self) -> float:
        return round(
            self.skills.score        * 0.30 +
            self.experience.score    * 0.25 +
            self.education.score     * 0.15 +
            self.projects.score      * 0.20 +
            self.communication.score * 0.10,
            2,
        )
 
 
# ── Candidate ──────────────────────────────────────────────────────────────────
 
class CandidateBase(BaseModel):
    name:  str
    email: Optional[str] = None
    phone: Optional[str] = None
 
 
class CandidateCreate(CandidateBase):
    job_run_id:      str
    structured_data: dict
 
 
class CandidateOut(CandidateBase):
    id:             str
    job_run_id:     str
    total_score:    float
    recommendation: str
    created_at:     datetime
    scores:         Optional[ScoreOut] = None
 
    model_config = {"from_attributes": True}
 
 
# ── Scores ─────────────────────────────────────────────────────────────────────
 
class ScoreOut(BaseModel):
    skills_score:               float
    skills_justification:       str
    experience_score:           float
    experience_justification:   str
    education_score:            float
    education_justification:    str
    projects_score:             float
    projects_justification:     str
    communication_score:        float
    communication_justification:str
    weighted_total:             float
    is_overridden:              bool
    scored_at:                  datetime
 
    model_config = {"from_attributes": True}
 
 
# ── Override ───────────────────────────────────────────────────────────────────
 
class OverrideRequest(BaseModel):
    candidate_id: str
    dimension:    str = Field(..., pattern="^(skills|experience|education|projects|communication|total)$")
    new_score:    float = Field(..., ge=0, le=10)
    reason:       str   = Field(..., min_length=10)
    override_by:  str   = "HR"
 
    @field_validator("reason")
    @classmethod
    def sanitize_reason(cls, v: str) -> str:
        """Basic input sanitization — strip control characters."""
        return " ".join(v.split())
 
 
class OverrideOut(BaseModel):
    id:           str
    candidate_id: str
    dimension:    str
    old_score:    float
    new_score:    float
    reason:       str
    override_by:  str
    overridden_at:datetime
 
    model_config = {"from_attributes": True}
 
 
# ── Upload / Job Run ───────────────────────────────────────────────────────────
 
class JobRunRequest(BaseModel):
    jd_text:    str = Field(..., min_length=50, description="Full job description text")
    run_label:  Optional[str] = None
 
 
class JobRunResponse(BaseModel):
    job_run_id:  str
    message:     str
    candidate_count: int
 
 
# ── Auth ───────────────────────────────────────────────────────────────────────
 
class TokenResponse(BaseModel):
    access_token: str
    token_type:   str = "bearer"
 
 
class LoginRequest(BaseModel):
    username: str
    password: str
 
 
# ── Report ─────────────────────────────────────────────────────────────────────
 
class ReportRequest(BaseModel):
    job_run_id: str
    format:     str = Field("pdf", pattern="^(pdf|json)$")
 
 
# Fix forward ref
CandidateOut.model_rebuild()
 