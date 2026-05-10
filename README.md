# HR Resume & LinkedIn Shortlisting Agent

An AI-powered candidate screening and ranking platform that helps HR teams automate resume evaluation using semantic matching, embeddings, and LLM-based scoring.

---

# Features

## JD Parser
Extracts:
- Required skills
- Experience
- Education requirements
- Certifications
- Seniority level

from Job Descriptions using AI.

---

## Resume / LinkedIn Ingestion
Supports:
- PDF resumes
- DOCX resumes
- LinkedIn JSON profile data

---

## Semantic Matching Engine
Uses:
- Sentence Transformers embeddings
- LLM reasoning

to compare candidate profiles against the Job Description.

---

## AI Scoring Rubric

Each candidate is scored across 5 dimensions:

| Dimension | Weight |
|---|---|
| Skills Match | 30% |
| Experience Relevance | 25% |
| Education & Certifications | 15% |
| Projects / Portfolio | 20% |
| Communication Quality | 10% |

The system generates:
- dimension-level scores
- weighted total score
- recommendation
- AI justifications

---

## Human-in-the-Loop Override
HR managers can:
- override AI recommendations
- add reasoning
- flag candidates for review

---

## Dashboard Analytics
Interactive dashboard showing:
- recent candidates
- average scores
- recommendation distribution
- run history

---

## PDF Report Generation
Generate downloadable PDF reports containing:
- candidate rankings
- score breakdowns
- AI justifications
- hiring recommendations

---

# Tech Stack

## Frontend
- React.js
- Tailwind CSS
- React Router
- Axios

## Backend
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic

## AI / ML
- SentenceTransformers
- Semantic Similarity
- Mistral / Gemini / OpenAI APIs

---

# System Architecture

```text
Resume/JD Upload
       ↓
Resume Parser
       ↓
Embedding Engine
       ↓
LLM Scoring Engine
       ↓
Ranking System
       ↓
Dashboard + PDF Reports
