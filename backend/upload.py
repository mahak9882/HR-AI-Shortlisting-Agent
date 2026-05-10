"""
Upload Route — POST /api/upload/run
Accepts JD + resume files, runs the full AI screening pipeline.
"""
 
import logging
import os
import shutil
import uuid
from pathlib import Path
from typing import List
 
from fastapi import APIRouter, File, Form, HTTPException, UploadFile, Depends
from fastapi.responses import JSONResponse
 
from sceening_agent import HRScreeningAgent
from config import get_settings
from db import get_db, AuditLog, UploadedFile, Candidate, Score
from auth import get_current_user
from resume_parser import extract_text_from_file

router   = APIRouter()
settings = get_settings()
logger   = logging.getLogger(__name__)
UPLOAD_DIR = Path(settings.upload_dir)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
 
MAX_SIZE = settings.max_upload_size_mb * 1024 * 1024  # bytes
 
 
@router.post("/run")
async def run_screening(
    jd_text:   str          = Form(..., description="Full job description text"),
    resumes:   List[UploadFile] = File(..., description="Resume files (PDF/DOCX) or LinkedIn JSON"),
    run_label: str          = Form("", description="Optional label for this run"),
    db        = Depends(get_db),
    # user      = Depends(get_current_user),   # Uncomment to enforce auth
):
    """
    Full screening pipeline:
    1. Validate & save uploaded files
    2. Extract text from each resume
    3. Run AI agent pipeline
    4. Persist results to DB
    5. Return ranked candidates
    """
    if not jd_text.strip():
        raise HTTPException(400, "Job description cannot be empty.")
    if not resumes:
        raise HTTPException(400, "At least one resume file is required.")
 
    job_run_id  = str(uuid.uuid4())
    saved_files = []
 
    # ── 1. Validate & save files ──────────────────────────────────────────────
    for upload in resumes:
        ext = Path(upload.filename).suffix.lower().lstrip(".")
        if ext not in settings.allowed_ext_list:
            raise HTTPException(400, f"File type '{ext}' not allowed. Allowed: {settings.allowed_extensions}")
 
        # Size check
        content = await upload.read()
        if len(content) > MAX_SIZE:
            raise HTTPException(413, f"File {upload.filename} exceeds {settings.max_upload_size_mb}MB limit.")
 
        # Save to disk
        safe_name = f"{uuid.uuid4().hex}_{Path(upload.filename).name}"
        file_path = UPLOAD_DIR / safe_name
        with open(file_path, "wb") as f:
            f.write(content)
 
        file_record = UploadedFile(
            id=str(uuid.uuid4()),
            filename=upload.filename,
            file_type=ext,
            file_path=str(file_path),
            job_run_id=job_run_id,
        )
        db.add(file_record)
        saved_files.append({"filename": upload.filename, "path": str(file_path), "ext": ext})
 
    await db.commit()
    logger.info(f"Job run {job_run_id}: saved {len(saved_files)} files.")
 
    # ── 2. Extract text from each file ────────────────────────────────────────
    resume_texts = []
    for sf in saved_files:
        try:
            text = extract_text_from_file(sf["path"])
            resume_texts.append({"filename": sf["filename"], "text": text})
        except Exception as e:
            logger.error(f"Text extraction failed for {sf['filename']}: {e}")
            resume_texts.append({"filename": sf["filename"], "text": f"[EXTRACTION FAILED: {e}]"})
 
    # ── 3. Run AI pipeline ────────────────────────────────────────────────────
    try:
        agent  = HRScreeningAgent()
        result = await agent.process_job_run(jd_text, resume_texts)
    except Exception as e:
        logger.error(f"AI pipeline error: {e}", exc_info=True)
        raise HTTPException(500, f"AI screening pipeline failed: {e}")
 
    result["job_run_id"] = job_run_id
 
    # ── 4. Persist to DB ──────────────────────────────────────────────────────
    for c in result["candidates"]:
        candidate = Candidate(
            id=c["id"],
            job_run_id=job_run_id,
            name=c.get("name", "Unknown"),
            email=c.get("email"),
            phone=c.get("phone"),
            total_score=c.get("total_score", 0.0),
            recommendation=c.get("recommendation", "REVIEW"),
            structured_data=c.get("structured_data", {}),
        )
        db.add(candidate)
 
        if "scores" in c and not c.get("error"):
            s = c["scores"]
            score = Score(
                id=str(uuid.uuid4()),
                candidate_id=c["id"],
                skills_score=s.get("skills", {}).get("score", 0),
                skills_justification=s.get("skills", {}).get("justification", ""),
                experience_score=s.get("experience", {}).get("score", 0),
                experience_justification=s.get("experience", {}).get("justification", ""),
                education_score=s.get("education", {}).get("score", 0),
                education_justification=s.get("education", {}).get("justification", ""),
                projects_score=s.get("projects", {}).get("score", 0),
                projects_justification=s.get("projects", {}).get("justification", ""),
                communication_score=s.get("communication", {}).get("score", 0),
                communication_justification=s.get("communication", {}).get("justification", ""),
                weighted_total=s.get("weighted_total", 0),
            )
            db.add(score)
 
    # Audit log
    db.add(AuditLog(
        job_run_id=job_run_id,
        event="JOB_RUN_COMPLETE",
        detail=f"Processed {len(result['candidates'])} candidates. Label: {run_label or 'none'}",
    ))
    await db.commit()
 
    return {
        "job_run_id":       job_run_id,
        "total_candidates": len(result["candidates"]),
        "candidates":       result["candidates"],
        "jd_parsed":        result.get("jd_structured", {}),
        "message":          "Screening complete.",
    }
 