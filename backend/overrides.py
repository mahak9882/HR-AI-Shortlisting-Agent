"""Override routes — POST /api/overrides"""

import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from db import get_db, Candidate, Score, Override, AuditLog
from schemas import OverrideRequest
from templates import OVERRIDE_LOG_TEMPLATE

router = APIRouter()


@router.post("")
async def create_override(req: OverrideRequest, db=Depends(get_db)):
    """Apply HR override to a candidate's score dimension."""
    # Fetch candidate + scores
    stmt = (
        select(Candidate)
        .options(selectinload(Candidate.scores))
        .where(Candidate.id == req.candidate_id)
    )
    result = await db.execute(stmt)
    candidate = result.scalar_one_or_none()
    if not candidate:
        raise HTTPException(404, "Candidate not found")

    score = candidate.scores[0] if candidate.scores else None
    if not score:
        raise HTTPException(404, "Score record not found for this candidate")

    # Get old score for audit
    dim_map = {
        "skills":        "skills_score",
        "experience":    "experience_score",
        "education":     "education_score",
        "projects":      "projects_score",
        "communication": "communication_score",
    }
    col_name = dim_map.get(req.dimension)
    if not col_name and req.dimension != "total":
        raise HTTPException(400, f"Unknown dimension: {req.dimension}")

    old_score = getattr(score, col_name, 0.0) if col_name else candidate.total_score

    # Apply override
    if col_name:
        setattr(score, col_name, req.new_score)
        # Recalculate weighted total
        score.weighted_total = round(
            score.skills_score        * 0.30 +
            score.experience_score    * 0.25 +
            score.education_score     * 0.15 +
            score.projects_score      * 0.20 +
            score.communication_score * 0.10,
            2,
        )
        candidate.total_score = score.weighted_total
    else:
        candidate.total_score = req.new_score

    score.is_overridden = True

    # Create override record
    override = Override(
        id=str(uuid.uuid4()),
        candidate_id=req.candidate_id,
        dimension=req.dimension,
        old_score=old_score,
        new_score=req.new_score,
        reason=req.reason,
        override_by=req.override_by,
    )
    db.add(override)

    # Audit log
    log_msg = OVERRIDE_LOG_TEMPLATE.format(
        candidate_name=candidate.name,
        dimension=req.dimension,
        old_score=old_score,
        new_score=req.new_score,
        reason=req.reason,
        override_by=req.override_by,
    )
    db.add(AuditLog(job_run_id=candidate.job_run_id, event="OVERRIDE", detail=log_msg))
    await db.commit()

    return {
        "message":     "Override applied successfully",
        "candidate_id": req.candidate_id,
        "dimension":   req.dimension,
        "old_score":   old_score,
        "new_score":   req.new_score,
        "new_total":   candidate.total_score,
    }