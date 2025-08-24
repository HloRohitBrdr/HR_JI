# backend/app/routers/match.py
from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ..db import get_db
from ..db.models import Candidate, Job
from ..agents.hr_graph import HR_GRAPH

router = APIRouter(tags=["match"])


# ---------- Schemas (lightweight, optional) ----------
class ScoreRequest(BaseModel):
    job_text: str
    resume_text: str


class ScoreResponse(BaseModel):
    score: float


class ShortlistItem(BaseModel):
    candidate_id: int
    name: str
    email: Optional[str] = None
    score: float


class ShortlistResponse(BaseModel):
    job_id: int
    top: List[ShortlistItem]
    all: List[ShortlistItem]


# ---------- Utility ----------
def _rank_to_items(
    candidates: List[Candidate], scores: List[float], top_k: Optional[int] = None
) -> Dict[str, List[Dict[str, Any]]]:
    ranked = sorted(
        [{"idx": i, "score": float(scores[i])} for i in range(len(candidates))],
        key=lambda x: x["score"],
        reverse=True,
    )
    all_items = [
        {
            "candidate_id": candidates[r["idx"]].id,
            "name": candidates[r["idx"]].name,
            "email": candidates[r["idx"]].email,
            "score": round(r["score"], 4),
        }
        for r in ranked
    ]
    top_items = all_items[: top_k or len(all_items)]
    return {"top": top_items, "all": all_items}


# ---------- Endpoints ----------
@router.get("/{job_id}/shortlist", response_model=ShortlistResponse)
def shortlist(
    job_id: int,
    top_k: int = Query(5, ge=1, le=50, description="How many top candidates to return"),
    db: Session = Depends(get_db),
):
    """
    Compute similarity scores for ALL candidates against the given job and
    return a ranked shortlist. Uses the LangGraph batch path.
    """
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    candidates = db.query(Candidate).all()
    if not candidates:
        return {"job_id": job_id, "top": [], "all": []}

    resume_texts = [c.resume_text or "" for c in candidates]

    # ✅ Graph expects 'job_description' and 'resume_texts'
    state = HR_GRAPH.invoke(
        {"job_description": job.description or "", "resume_texts": resume_texts}
    )

    scores: List[float] = state.get("scores", []) or [0.0] * len(candidates)
    ranked = _rank_to_items(candidates, scores, top_k=top_k)

    return {"job_id": job_id, **ranked}


@router.post("/score", response_model=ScoreResponse)
def score_one(req: ScoreRequest) -> ScoreResponse:
    """
    Quick single-pair scoring (useful for debugging without DB).
    """
    state = HR_GRAPH.invoke(
        {"job_description": req.job_text, "resume_texts": [req.resume_text]}
    )
    score = float((state.get("scores") or [0.0])[0])
    return ScoreResponse(score=round(score, 4))


@router.get("/ping")
def ping() -> Dict[str, str]:
    return {"status": "ok"}
