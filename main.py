# backend/app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from .services.config import settings          # your Settings()
from .db import init_db                        # from backend/app/db/__init__.py
from .routers import candidates, jobs, match, generate

app = FastAPI(title="Agentic HR", version="1.0")

# CORS (allow your local frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,       # e.g. ["http://127.0.0.1:8002","http://localhost:8002"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve /static and index.html
app.mount("/static", StaticFiles(directory="backend/static"), name="static")

@app.get("/", include_in_schema=False)
def root():
    return FileResponse("backend/static/index.html")

# APIs
app.include_router(candidates.router, prefix="/api/candidates", tags=["candidates"])
app.include_router(jobs.router,       prefix="/api/jobs",       tags=["jobs"])
app.include_router(match.router,      prefix="/api/match",      tags=["match"])
app.include_router(generate.router,   prefix="/api/generate",   tags=["generate"])

@app.on_event("startup")
def _startup():
    init_db()   # creates tables if needed
