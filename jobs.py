from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..db import get_db
from ..db.models import Job
from ..schemas import JobCreate, JobOut
from ..services.llm import embed_text

router = APIRouter(prefix="/api/jobs", tags=["jobs"])

@router.post("/", response_model=JobOut)
def create_job(payload: JobCreate, db: Session = Depends(get_db)):
    emb = embed_text(payload.description)
    job = Job(title=payload.title, description=payload.description, embedding=emb)
    db.add(job)
    db.commit()
    db.refresh(job)
    return job
