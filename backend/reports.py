"""Reports routes — GET /api/reports"""

import json
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from config import get_settings
from db import get_db, Candidate, Score
from pdf_generator import generate_pdf_report

router   = APIRouter()
settings = get_settings()


@router.get("/pdf/{job_run_id}")
async def download_pdf(job_run_id: str, db=Depends(get_db)):
    """Generate and download the PDF shortlist report."""
    candidates = await _fetch_candidates(job_run_id, db)
    if not candidates:
        raise HTTPException(404, f"No candidates found for job run: {job_run_id}")

    job_run_data = _build_report_data(job_run_id, candidates)
    try:
        pdf_path = generate_pdf_report(job_run_data, output_dir=settings.reports_dir)
    except Exception as e:
        raise HTTPException(500, f"PDF generation failed: {e}")

    return FileResponse(
        path=pdf_path,
        media_type="application/pdf",
        filename=f"shortlist_{job_run_id[:8]}.pdf",
    )


@router.get("/json/{job_run_id}")
async def download_json(job_run_id: str, db=Depends(get_db)):
    """Return a structured JSON report."""
    candidates = await _fetch_candidates(job_run_id, db)
    if not candidates:
        raise HTTPException(404, f"No candidates found for job run: {job_run_id}")
    return _build_report_data(job_run_id, candidates)


async def _fetch_candidates(job_run_id: str, db):
    stmt = (
        select(Candidate)
        .options(selectinload(Candidate.scores), selectinload(Candidate.overrides))
        .where(Candidate.job_run_id == job_run_id)
        .order_by(Candidate.total_score.desc())
    )
    result = await db.execute(stmt)
    return result.scalars().all()


def _build_report_data(job_run_id: str, candidates) -> dict:
    cand_list = []
    for c in candidates:
        score = c.scores[0] if c.scores else None
        cand_list.append({
            "id":             c.id,
            "name":           c.name,
            "email":          c.email,
            "total_score":    c.total_score,
            "recommendation": c.recommendation,
            "scores": {
                "skills":        {"score": score.skills_score if score else 0,        "justification": score.skills_justification if score else ""},
                "experience":    {"score": score.experience_score if score else 0,    "justification": score.experience_justification if score else ""},
                "education":     {"score": score.education_score if score else 0,     "justification": score.education_justification if score else ""},
                "projects":      {"score": score.projects_score if score else 0,      "justification": score.projects_justification if score else ""},
                "communication": {"score": score.communication_score if score else 0, "justification": score.communication_justification if score else ""},
                "weighted_total":score.weighted_total if score else 0,
                "is_overridden": score.is_overridden if score else False,
            } if score else None,
        })
    return {
        "job_run_id":   job_run_id,
        "total":        len(cand_list),
        "candidates":   cand_list,
    }