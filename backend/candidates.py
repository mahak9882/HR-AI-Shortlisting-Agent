"""
Candidates Routes — GET /api/candidates
List, retrieve, and filter candidates with their scores.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from db import get_db, Candidate, Score

router = APIRouter()


@router.get("")
async def list_candidates(
    job_run_id: str | None = Query(None, description="Filter by job run"),
    search:     str | None = Query(None, description="Search by name or email"),
    min_score:  float      = Query(0.0,  ge=0, le=10),
    db = Depends(get_db),
):
    """List candidates with optional filtering."""
    stmt = select(Candidate).options(selectinload(Candidate.scores))

    if job_run_id:
        stmt = stmt.where(Candidate.job_run_id == job_run_id)
    if search:
        q = f"%{search.lower()}%"
        stmt = stmt.where(
            (Candidate.name.ilike(q)) | (Candidate.email.ilike(q))
        )
    if min_score > 0:
        stmt = stmt.where(Candidate.total_score >= min_score)

    stmt = stmt.order_by(Candidate.total_score.desc())
    result = await db.execute(stmt)
    candidates = result.scalars().all()

    return [_serialize_candidate(c) for c in candidates]


@router.get("/{candidate_id}")
async def get_candidate(candidate_id: str, db=Depends(get_db)):
    """Get a single candidate with full score breakdown."""
    stmt = (
        select(Candidate)
        .options(selectinload(Candidate.scores), selectinload(Candidate.overrides))
        .where(Candidate.id == candidate_id)
    )
    result = await db.execute(stmt)
    c = result.scalar_one_or_none()
    if not c:
        raise HTTPException(404, "Candidate not found")
    return _serialize_candidate(c, detailed=True)


def _serialize_candidate(c: Candidate, detailed: bool = False) -> dict:
    score = c.scores[0] if c.scores else None
    data  = {
        "id":             c.id,
        "job_run_id":     c.job_run_id,
        "name":           c.name,
        "email":          c.email,
        "phone":          c.phone,
        "total_score":    c.total_score,
        "recommendation": c.recommendation,
        "created_at":     c.created_at.isoformat() if c.created_at else None,
        "scores": _serialize_score(score) if score else None,
    }
    if detailed:
        data["structured_data"] = c.structured_data
        data["overrides"] = [
            {
                "dimension":     ov.dimension,
                "old_score":     ov.old_score,
                "new_score":     ov.new_score,
                "reason":        ov.reason,
                "override_by":   ov.override_by,
                "overridden_at": ov.overridden_at.isoformat(),
            }
            for ov in c.overrides
        ]
    return data


def _serialize_score(s: Score) -> dict:
    return {
        "skills_score":               s.skills_score,
        "skills_justification":       s.skills_justification,
        "experience_score":           s.experience_score,
        "experience_justification":   s.experience_justification,
        "education_score":            s.education_score,
        "education_justification":    s.education_justification,
        "projects_score":             s.projects_score,
        "projects_justification":     s.projects_justification,
        "communication_score":        s.communication_score,
        "communication_justification":s.communication_justification,
        "weighted_total":             s.weighted_total,
        "is_overridden":              s.is_overridden,
    }