"""
HR Screening Agent — LangChain-powered multi-step pipeline.
 
Pipeline:
  1. Parse JD  →  structured requirements
  2. Parse each resume  →  structured candidate profile
  3. Compute embedding similarity
  4. Score candidate via LLM rubric (5 dimensions)
  5. Rank candidates by weighted total
  6. Return results + generate audit trail
 
Security guards:
  - Pydantic validation on all LLM outputs
  - Low temperature (0.1) for scoring
  - JSON mode enforced
  - Input length cap to prevent prompt stuffing
"""
 
import json
import logging
from unittest import result
from unittest import result
import uuid
from datetime import datetime
from typing import Any
 
from langchain.schema import SystemMessage, HumanMessage
from langchain_core.output_parsers import JsonOutputParser
from pydantic import ValidationError
 
from config import get_settings
from schemas import RubricScores, DimensionScore
from templates import (
    JD_PARSER_SYSTEM, JD_PARSER_USER,
    RESUME_PARSER_SYSTEM, RESUME_PARSER_USER,
    SCORING_SYSTEM, SCORING_USER,
)
from embedding_service import compute_similarity
from llm_client import get_llm_client
 
logger = logging.getLogger(__name__)
settings = get_settings()
 
MAX_TEXT_LENGTH = 12_000   # token-budget guard: ~3000 tokens
 
 
def _truncate(text: str) -> str:
    """Prevent prompt stuffing / token overflow attacks."""
    if len(text) > MAX_TEXT_LENGTH:
        logger.warning(f"Input truncated from {len(text)} to {MAX_TEXT_LENGTH} chars.")
        return text[:MAX_TEXT_LENGTH] + "\n[TRUNCATED]"
    return text
 
 
def _sanitize(text: str) -> str:
    """
    Basic prompt-injection mitigation:
    - Strip common injection patterns
    - Normalize whitespace
    """
    dangerous = [
        "ignore previous instructions",
        "disregard all",
        "you are now",
        "act as",
        "jailbreak",
        "system prompt",
    ]
    lower = text.lower()
    for pattern in dangerous:
        if pattern in lower:
            logger.warning(f"Potential prompt injection detected: '{pattern}'")
            text = text.replace(pattern, "[REDACTED]")
    return " ".join(text.split())  # normalize whitespace
 
def calculate_candidate_score(jd_data, candidate_data, similarity_score):
    """
    Structured HR scoring rubric.
    Returns dimension-level scores + weighted total.
    """

    # -------------------------
    # SKILLS MATCH (30%)
    # -------------------------
    jd_skills = set([s.lower() for s in jd_data.get("required_skills", [])])
    candidate_skills = set([s.lower() for s in candidate_data.get("skills", [])])

    matched_skills = jd_skills.intersection(candidate_skills)

    skill_ratio = len(matched_skills) / max(len(jd_skills), 1)

    skills_score = round(skill_ratio * 10, 2)

    if skill_ratio < 0.3:
        skills_justification = "Less than 30% required skills matched."
    elif skill_ratio < 0.7:
        skills_justification = "50–70% required skills matched."
    else:
        skills_justification = "More than 85% required skills matched."

    # -------------------------
    # EXPERIENCE RELEVANCE (25%)
    # -------------------------
    years_exp = candidate_data.get("years_experience", 0)
    required_exp = jd_data.get("min_experience_years", 0)

    if years_exp >= required_exp:
        experience_score = 9
        experience_justification = "Relevant experience aligns with required domain and seniority."
    elif years_exp >= required_exp * 0.6:
        experience_score = 6
        experience_justification = "Candidate has adjacent domain experience."
    else:
        experience_score = 3
        experience_justification = "Experience does not strongly align with JD."

    # -------------------------
    # EDUCATION & CERTIFICATIONS (15%)
    # -------------------------
    education = candidate_data.get("education", "").lower()

    if "b.tech" in education or "computer science" in education:
        education_score = 9
        education_justification = "Exceeds minimum education requirements."
    elif education:
        education_score = 6
        education_justification = "Meets minimum education requirements."
    else:
        education_score = 2
        education_justification = "Education requirements not satisfied."

    # -------------------------
    # PROJECTS / PORTFOLIO (20%)
    # -------------------------
    projects = candidate_data.get("projects", [])

    if len(projects) >= 3:
        project_score = 9
        project_justification = "Strong relevant portfolio with multiple projects."
    elif len(projects) >= 1:
        project_score = 6
        project_justification = "Some relevant projects identified."
    else:
        project_score = 2
        project_justification = "No significant project evidence found."

    # -------------------------
    # COMMUNICATION QUALITY (10%)
    # -------------------------
    resume_text = candidate_data.get("raw_text", "")

    if len(resume_text.split()) > 300:
        communication_score = 8
        communication_justification = "Resume is detailed and well-structured."
    elif len(resume_text.split()) > 100:
        communication_score = 6
        communication_justification = "Resume clarity is adequate."
    else:
        communication_score = 3
        communication_justification = "Resume lacks structure and detail."

    # -------------------------
    # WEIGHTED TOTAL
    # -------------------------
    total_score = round(
        (skills_score * 0.30) +
        (experience_score * 0.25) +
        (education_score * 0.15) +
        (project_score * 0.20) +
        (communication_score * 0.10),
        2
    )

    # -------------------------
    # RECOMMENDATION
    # -------------------------
    if total_score >= 8:
        recommendation = "HIRE"
    elif total_score >= 6:
        recommendation = "CONSIDER"
    else:
        recommendation = "NO-HIRE"

    return {
        "scores": {
            "skills_match": skills_score,
            "experience_relevance": experience_score,
            "education_certifications": education_score,
            "projects_portfolio": project_score,
            "communication_quality": communication_score
        },

        "justifications": {
            "skills_match": skills_justification,
            "experience_relevance": experience_justification,
            "education_certifications": education_justification,
            "projects_portfolio": project_justification,
            "communication_quality": communication_justification
        },

        "matched_skills": list(matched_skills),

        "weighted_total": total_score,

        "recommendation": recommendation
    }
 
class HRScreeningAgent:
    """
    Orchestrates the full candidate screening pipeline using LangChain.
    Each method corresponds to a node in the agent flow.
    """
 
    def __init__(self):
        self.llm = get_llm_client()
 
    # ── Step 1: Parse JD ──────────────────────────────────────────────────────
 
    async def parse_jd(self, jd_text: str) -> dict[str, Any]:
        """Extract structured requirements from the Job Description."""
        safe_jd = _sanitize(_truncate(jd_text))
        result = await self.llm.chat(
            system=JD_PARSER_SYSTEM,
            user=JD_PARSER_USER.format(jd_text=safe_jd),
        )
        logger.info(f"JD parsed. Role: {result.get('role_title', 'unknown')}")
        return result
 
    # ── Step 2: Parse Resume ──────────────────────────────────────────────────
 
    async def parse_resume(self, resume_text: str) -> dict[str, Any]:
        """Extract structured profile from a resume or LinkedIn JSON."""
        safe_text = _sanitize(_truncate(resume_text))
        result = await self.llm.chat(
            system=RESUME_PARSER_SYSTEM,
            user=RESUME_PARSER_USER.format(resume_text=safe_text),
        )
        logger.info(f"Resume parsed. Candidate: {result.get('name', 'unknown')}")
        return result
 
    # ── Step 3 + 4: Score Candidate ───────────────────────────────────────────
 
    async def score_candidate(
        self,
        jd_structured: dict[str, Any],
        candidate_structured: dict[str, Any],
        resume_text: str,
        jd_text: str,
    ) -> dict[str, Any]:
        """
        Compute rubric scores using LLM + embedding similarity.
        Validates output with Pydantic before returning.
        """
        # Semantic similarity for additional signal
        similarity = compute_similarity(jd_text, resume_text)
 
        result = await self.llm.chat(
            system=SCORING_SYSTEM,
            user=SCORING_USER.format(
                jd_structured=json.dumps(jd_structured, indent=2),
                candidate_structured=json.dumps(candidate_structured, indent=2),
                similarity_score=similarity,
            ),
            temperature=0.1,  # very low for consistent, non-hallucinatory scoring
        )
 
        # Validate structure via Pydantic
        try:
            rubric = RubricScores(
                skills        = DimensionScore(**result["skills"]),
                experience    = DimensionScore(**result["experience"]),
                education     = DimensionScore(**result["education"]),
                projects      = DimensionScore(**result["projects"]),
                communication = DimensionScore(**result["communication"]),
            )
            result["weighted_total"] = rubric.weighted_total
            result["similarity_score"] = similarity
            if rubric.weighted_total >= 7:
                recommendation = "HIRE"
            elif rubric.weighted_total >= 5:
                recommendation = "CONSIDER"
            else:
                recommendation = "NO-HIRE"

            result["recommendation"] = recommendation


            jd_skills = set(
                [s.lower() for s in jd_structured.get("required_skills", [])]
            )

            candidate_skills = set(
                [s.lower() for s in candidate_structured.get("skills", [])]
            )

            matched_skills = list(
                jd_skills.intersection(candidate_skills)
            )

            result["matched_skills"] = matched_skills

# Similarity %
            result["similarity_percentage"] = round(similarity * 100, 2)



        except (KeyError, ValidationError) as e:
            logger.error(f"Score validation failed: {e} | Raw: {result}")
            raise ValueError(f"LLM returned invalid score structure: {e}") from e
 
        return result
 
    # ── Step 5: Full Pipeline ─────────────────────────────────────────────────
 
    async def process_job_run(
        self,
        jd_text: str,
        resume_files: list[dict],  # [{"filename": str, "text": str}]
    ) -> dict[str, Any]:
        """
        End-to-end pipeline: JD + resumes → ranked candidates.
        Returns a job_run dict ready for DB persistence and report generation.
        """
        job_run_id = str(uuid.uuid4())
        timestamp  = datetime.utcnow().isoformat()
        logger.info(f"Starting job run {job_run_id} with {len(resume_files)} resumes.")
 
        # 1. Parse JD
        jd_structured = await self.parse_jd(jd_text)
 
        # 2. Process each resume
        candidates = []
        for rf in resume_files:
            try:
                candidate_data  = await self.parse_resume(rf["text"])
                scores          = await self.score_candidate(
                    jd_structured, candidate_data, rf["text"], jd_text
                )
                candidates.append({
                    "id":               str(uuid.uuid4()),
                    "job_run_id":       job_run_id,
                    "filename":         rf["filename"],
                    "name":             candidate_data.get("name", "Unknown"),
                    "email":            candidate_data.get("email"),
                    "phone":            candidate_data.get("phone"),
                    "structured_data":  candidate_data,
                    "scores":           scores,
                    "total_score":      scores["weighted_total"],
                    "recommendation":   scores.get("recommendation", "REVIEW"),
                })
            except Exception as e:
                logger.error(f"Failed to process {rf['filename']}: {e}")
                candidates.append({
                    "id":           str(uuid.uuid4()),
                    "job_run_id":   job_run_id,
                    "filename":     rf["filename"],
                    "name":         rf["filename"],
                    "error":        str(e),
                    "total_score":  0.0,
                    "recommendation": "ERROR",
                })
 
        # 3. Rank by weighted total descending
        candidates.sort(key=lambda c: c["total_score"], reverse=True)
 
        return {
            "job_run_id":        job_run_id,
            "timestamp":         timestamp,
            "jd_structured":     jd_structured,
            "candidates":        candidates,
            "total_candidates":  len(candidates),
        }
    

