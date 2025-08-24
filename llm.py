# backend/app/services/llm.py
from typing import List, Tuple
import re, hashlib
import numpy as np
from openai import AzureOpenAI
from ..config import settings

client = AzureOpenAI(
    api_key=settings.AZURE_OPENAI_API_KEY,
    api_version=settings.AZURE_OPENAI_API_VERSION,
    azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
)

CHAT_DEPLOYMENT = settings.AZURE_OPENAI_DEPLOYMENT
EMB_DEPLOYMENT = settings.AZURE_OPENAI_EMBEDDINGS_DEPLOYMENT  # may be None


# ------------ Embeddings ------------
def _local_hash_embed(text: str, dim: int = 768) -> List[float]:
    # Simple bag-of-words hashing trick so you can run without Azure embeddings
    v = np.zeros(dim, dtype=np.float32)
    for tok in re.findall(r"\w+", (text or "").lower()):
        h = int(hashlib.sha256(tok.encode()).hexdigest(), 16)
        v[h % dim] += 1.0
    n = np.linalg.norm(v) + 1e-8
    return (v / n).tolist()

def embed_text(text: str) -> List[float]:
    txt = (text or "").strip().replace("\n", " ")
    if EMB_DEPLOYMENT:
        resp = client.embeddings.create(
            input=[txt],
            model=EMB_DEPLOYMENT,
        )
        return resp.data[0].embedding
    # fallback: local hashing (works out of the box)
    return _local_hash_embed(txt)


# ------------ Chat (for general prompts) ------------
def chat(system: str, user: str) -> str:
    # Prefer new Responses API (works with gpt-4.1 + 2025-01-01-preview)
    try:
        resp = client.responses.create(
            model=CHAT_DEPLOYMENT,
            input=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=0.2,
        )
        out = getattr(resp, "output_text", None)
        if out:
            return out.strip()
        if hasattr(resp, "output") and getattr(resp.output, "text", None):
            return resp.output.text.strip()
    except Exception:
        pass

    # Fallback: Chat Completions (for older deployments)
    resp = client.chat.completions.create(
        model=CHAT_DEPLOYMENT,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=0.2,
    )
    return resp.choices[0].message.content.strip()


# ------------ Targeted helper: generate interview email ------------
def generate_interview_email(
    candidate_name: str,
    candidate_email: str,
    summary: str,
    score: float,
    job_title: str,
    interview_type: str = "Technical Round (60 min)",
    urgency: str = "Normal",
) -> Tuple[str, str]:
    """
    Returns (subject, body) for an interview invitation.
    Uses Azure Responses API; falls back to chat.completions if needed.
    """
    prompt = f"""
Write a concise, professional interview invitation email.

Job Title: {job_title}
Interview Type: {interview_type}
Urgency: {urgency}
Candidate: {candidate_name} <{candidate_email}>
Candidate Summary: {summary}
Match Score: {score:.2f} (0-1)

Constraints:
- Friendly but professional tone
- 2–3 short paragraphs
- Clear next steps, add a scheduling placeholder: [Schedule Link]
- No markdown, no bullets, plain text only
Return only the email body.
"""
    subject = f"Interview Invitation – {job_title}"

    # Try Responses API first
    try:
        resp = client.responses.create(
            model=CHAT_DEPLOYMENT,
            input=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_output_tokens=700,
        )
        body = getattr(resp, "output_text", "") or ""
        body = body.strip()
        if body:
            return subject, body
    except Exception:
        pass

    # Fallback: Chat Completions
    body = client.chat.completions.create(
        model=CHAT_DEPLOYMENT,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
    ).choices[0].message.content.strip()

    return subject, body


# ------------ Math utility ------------
def cosine(a: List[float], b: List[float]) -> float:
    va, vb = np.array(a, dtype=np.float32), np.array(b, dtype=np.float32)
    denom = (np.linalg.norm(va) * np.linalg.norm(vb) + 1e-8)
    return float(np.dot(va, vb) / denom)
