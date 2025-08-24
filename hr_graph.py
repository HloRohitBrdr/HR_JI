# backend/app/agents/hr_graph.py
from __future__ import annotations
from typing import Dict, List, TypedDict, Optional
from langgraph.graph import StateGraph, START, END
from ..services.llm import embed_text

def cosine_sim(a: List[float], b: List[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    num = sum(x*y for x, y in zip(a, b))
    da = sum(x*x for x in a) ** 0.5
    db = sum(y*y for y in b) ** 0.5
    if da == 0 or db == 0:
        return 0.0
    return num / (da * db)

# ---------- Graph State ----------
class HRState(TypedDict, total=False):
    # inputs
    job_description: str
    resume_texts: List[str]          # one or many resumes
    # derived
    embeddings: Dict[str, List[float]]  # {"job":[...], "res_0":[...], ...}
    scores: List[float]                 # per resume
    shortlist: List[Dict]               # ranked list
    notes: str
    # optional (not used here but kept for compatibility)
    reqs: List[str]

# ---------- Nodes ----------
def normalize_node(state: HRState) -> HRState:
    """
    Accept alternate field names and ensure required keys exist.
    """
    out: HRState = {}
    if "job_description" not in state and "job_text" in state:
        out["job_description"] = state["job_text"]
    if "resume_texts" not in state:
        # accept single resume_text
        if "resume_text" in state and state["resume_text"]:
            out["resume_texts"] = [state["resume_text"]]  # normalize to list
    # If inputs already correct, still "write" something so graph is satisfied
    if "job_description" in state:
        out.setdefault("job_description", state["job_description"])
    if "resume_texts" in state:
        out.setdefault("resume_texts", state["resume_texts"])
    return out

def embed_node(state: HRState) -> HRState:
    job = state.get("job_description", "")
    resumes = state.get("resume_texts", []) or []
    emb: Dict[str, List[float]] = {}
    # embed job
    emb["job"] = embed_text(job)
    # embed resumes
    for i, r in enumerate(resumes):
        emb[f"res_{i}"] = embed_text(r)
    return {"embeddings": emb}

def score_node(state: HRState) -> HRState:
    emb = state.get("embeddings", {})
    resumes = state.get("resume_texts", []) or []
    job_vec = emb.get("job", [])
    scores: List[float] = []
    for i in range(len(resumes)):
        r_vec = emb.get(f"res_{i}", [])
        scores.append(round(cosine_sim(job_vec, r_vec), 4))
    return {"scores": scores}

def rank_node(state: HRState) -> HRState:
    resumes = state.get("resume_texts", []) or []
    scores = state.get("scores", []) or []
    items = [{"index": i, "score": float(scores[i])} for i in range(len(resumes))]
    items.sort(key=lambda x: x["score"], reverse=True)
    return {"shortlist": items}

# ---------- Build Graph ----------
def build_hr_graph():
    graph = StateGraph(HRState)
    graph.add_node("normalize", normalize_node)
    graph.add_node("embed", embed_node)
    graph.add_node("score_calc", score_node)
    graph.add_node("rank", rank_node)

    graph.add_edge(START, "normalize")
    graph.add_edge("normalize", "embed")
    graph.add_edge("embed", "score_calc")
    graph.add_edge("score_calc", "rank")
    graph.add_edge("rank", END)
    return graph.compile()

HR_GRAPH = build_hr_graph()
