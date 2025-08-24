# backend/app/routers/candidates.py
from fastapi import APIRouter, UploadFile, File, Form, Depends
from sqlalchemy.orm import Session
from ..db import get_db                 # ✅ now resolves to package export
from ..db.models import Candidate
from ..schemas import CandidateOut
from ..services.parser import pdf_to_text
from ..services.llm import embed_text


router = APIRouter(prefix="/api/candidates", tags=["candidates"])

@router.post("/upload", response_model=CandidateOut)
async def upload_candidate(
    file: UploadFile = File(...),
    name: str = Form(None),
    email: str = Form(None),
    db: Session = Depends(get_db)
):
    if not file.filename.lower().endswith(".pdf"):
        raise ValueError("Please upload a PDF.")
    raw = await file.read()
    text = pdf_to_text(raw)
    emb = embed_text(text)
    cand = Candidate(name=name, email=email, resume_filename=file.filename, resume_text=text, embedding=emb)
    db.add(cand)
    db.commit()
    db.refresh(cand)
    return cand
