"""
Centralized prompt templates.
Keeping prompts here makes iteration, auditing, and guardrail updates easy.
All prompts use structured JSON output to reduce hallucination risk.
"""
 
# ── JD Parser Prompt ───────────────────────────────────────────────────────────
JD_PARSER_SYSTEM = """
You are a precise HR analyst. Extract structured requirements from job descriptions.
Return ONLY valid JSON. No markdown. No extra text.
"""
 
JD_PARSER_USER = """
Analyze this job description and extract structured requirements.
 
JD TEXT:
{jd_text}
 
Return JSON with this exact schema:
{{
  "role_title": "string",
  "required_skills": ["list of hard skills"],
  "preferred_skills": ["list of nice-to-have skills"],
  "min_experience_years": number,
  "education_requirements": "string",
  "certifications": ["list"],
  "key_responsibilities": ["list"],
  "industry_domain": "string",
  "seniority_level": "junior|mid|senior|lead|executive"
}}
"""
 
# ── Resume Parser Prompt ───────────────────────────────────────────────────────
RESUME_PARSER_SYSTEM = """
You are an expert resume parser. Extract structured candidate information.
Return ONLY valid JSON. No markdown. No commentary. No PII beyond what is explicitly stated.
"""
 
RESUME_PARSER_USER = """
Parse this resume and extract all relevant information.
 
RESUME TEXT:
{resume_text}
 
Return JSON with this exact schema:
{{
  "name": "string",
  "email": "string or null",
  "phone": "string or null",
  "location": "string or null",
  "summary": "string or null",
  "total_years_experience": number,
  "skills": ["list of skills"],
  "work_experience": [
    {{
      "company": "string",
      "role": "string",
      "duration_months": number,
      "domain": "string",
      "key_achievements": ["list"]
    }}
  ],
  "education": [
    {{
      "degree": "string",
      "institution": "string",
      "year": number or null,
      "gpa": number or null
    }}
  ],
  "certifications": ["list"],
  "projects": [
    {{
      "name": "string",
      "description": "string",
      "technologies": ["list"],
      "impact": "string or null"
    }}
  ],
  "communication_quality": "assessment of writing clarity, structure, conciseness"
}}
"""
 
# ── Scoring Prompt ─────────────────────────────────────────────────────────────
SCORING_SYSTEM = """
You are a senior HR evaluation specialist. Score candidates objectively based on
job requirements. You MUST use the exact rubric provided. Be fair, evidence-based,
and concise. Return ONLY valid JSON. Never fabricate qualifications not in the resume.
"""
 
SCORING_USER = """
Score this candidate against the job requirements using the mandatory rubric.
 
JOB REQUIREMENTS:
{jd_structured}
 
CANDIDATE PROFILE:
{candidate_structured}
 
SEMANTIC SIMILARITY SCORE (0-1): {similarity_score}
 
Evaluate each dimension on a 0-10 scale using these anchors:
- Skills Match (weight 30%): 0=<30% match, 5=50-70% match, 10=>85% match
- Experience Relevance (weight 25%): 0=unrelated, 5=adjacent domain, 10=exact domain+seniority
- Education & Certs (weight 15%): 0=does not meet minimum, 5=meets minimum, 10=exceeds+extra certs
- Projects/Portfolio (weight 20%): 0=no evidence, 5=1-2 generic projects, 10=strong relevant portfolio
- Communication Quality (weight 10%): 0=poor structure, 5=adequate, 10=crisp+structured+impactful
 
Return ONLY this JSON:
{{
  "skills": {{
    "score": number,
    "justification": "one concise sentence citing specific evidence"
  }},
  "experience": {{
    "score": number,
    "justification": "one concise sentence"
  }},
  "education": {{
    "score": number,
    "justification": "one concise sentence"
  }},
  "projects": {{
    "score": number,
    "justification": "one concise sentence"
  }},
  "communication": {{
    "score": number,
    "justification": "one concise sentence"
  }},
  "recommendation": "HIRE|NO-HIRE|REVIEW",
  "recommendation_reason": "one sentence summary"
}}
"""
 
# ── Override Audit Prompt ──────────────────────────────────────────────────────
OVERRIDE_LOG_TEMPLATE = (
    "HR Override — Candidate: {candidate_name} | "
    "Dimension: {dimension} | "
    "Score: {old_score} → {new_score} | "
    "Reason: {reason} | "
    "By: {override_by}"
)
 