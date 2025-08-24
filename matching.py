from typing import Dict, Any, List
import json
from .llm import chat, embed_text, cosine

SYS_PARSE_RESUME = """You are an expert HR analyst.
Extract a JSON with fields:
skills: list of strings
experience_years: number (estimate)
highlights: list of short bullet strings
"""

USR_PARSE_RESUME = """Resume Text:
---
{resume}
---
Return strictly compact JSON without comments."""

SYS_PARSE_JOB = """You analyze job descriptions to extract requirements."""
USR_PARSE_JOB = """Job Description:
---
{job}
---
Return JSON with:
required_skills: list of {{"skill": str, "importance": 0-1, "difficulty": "beginner|intermediate|advanced", "category": str}}
nice_to_have: list of strings (optional)"""

def extract_resume_info(resume_text: str) -> Dict[str, Any]:
    res = chat(SYS_PARSE_RESUME, USR_PARSE_RESUME.format(resume=resume_text))
    try:
        return json.loads(res)
    except Exception:
        return {"skills": [], "experience_years": 0, "highlights": []}

def extract_job_requirements(job_text: str) -> Dict[str, Any]:
    res = chat(SYS_PARSE_JOB, USR_PARSE_JOB.format(job=job_text))
    try:
        return json.loads(res)
    except Exception:
        return {"required_skills": [], "nice_to_have": []}

def compute_gap(resume_info: Dict[str, Any], job_req: Dict[str, Any]) -> Dict[str, Any]:
    rskills = {s.lower().strip() for s in resume_info.get("skills", [])}
    gaps = {"critical": [], "important": [], "nice_to_have": []}
    strengths = []
    for item in job_req.get("required_skills", []):
        skill = item.get("skill","").lower().strip()
        if skill in rskills:
            strengths.append({"skill": item["skill"], "category": item.get("category","general"),
                              "subcategory": item.get("category","general"),
                              "confidence": 0.9})
        else:
            sev = "critical" if item.get("importance",0)>=0.7 else "important" if item.get("importance",0)>=0.4 else "nice_to_have"
            gaps[sev].append({
                "skill": item["skill"],
                "importance": item.get("importance",0),
                "difficulty": item.get("difficulty","intermediate"),
                "category": item.get("category","general"),
                "resources": [
                    {"name":"Official Docs","duration":"2-4h"},
                    {"name":"Fast Crash Course","duration":"1-2h"},
                    {"name":"Hands-on Project","duration":"6-8h"},
                ]
            })
    # simple scores
    total = len(job_req.get("required_skills", [])) or 1
    matched = len(strengths)
    overall = round(100 * matched/total)
    category_scores = {"technical": overall, "soft_skills": min(100, overall+5), "domain": max(0, overall-5)}
    recs = {
        "immediate":[{"skill":g["skill"],"action":"Complete quick-start resource and build a mini demo.","priority":"high","timeline":"1 week","resources":g["resources"]} for g in gaps["critical"][:3]],
        "short_term":[{"skill":g["skill"],"action":"Finish project-based course and write a blog post.","priority":"medium","timeline":"2-4 weeks","resources":g["resources"]} for g in gaps["important"][:3]],
        "long_term":[{"skill":g["skill"],"action":"Deep-dive specialization path with mentorship.","priority":"low","timeline":"6-12 weeks","resources":g["resources"]} for g in gaps["nice_to_have"][:3]],
    }
    market = {
        "trending_skills": [s for s in rskills if s][:8],
        "salary_potential": [{"skill": s, "impact": "High", "avg_salary": "Varies"} for s in list(rskills)[:3]],
        "market_demand": "high"
    }
    return {
        "overall_score": overall,
        "category_scores": category_scores,
        "gaps": gaps,
        "strengths": strengths,
        "recommendations": recs,
        "marketInsights": market,
    }

def score_with_embeddings(resume_text: str, job_text: str) -> float:
    re = embed_text(resume_text)
    je = embed_text(job_text)
    return cosine(re, je), re, je
