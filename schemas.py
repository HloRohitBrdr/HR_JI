from pydantic import BaseModel
from typing import Optional, List, Dict, Any

class CandidateCreate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None

class CandidateOut(BaseModel):
    id: int
    name: Optional[str]
    email: Optional[str]
    resume_filename: Optional[str]
    class Config: from_attributes = True

class JobCreate(BaseModel):
    title: str
    description: str

class JobOut(BaseModel):
    id: int
    title: str
    description: str
    class Config: from_attributes = True

class MatchOut(BaseModel):
    job_id: int
    candidate_id: int
    score: float
    gap: Dict[str, Any]

class EmailRequest(BaseModel):
    template: str
    interviewType: str
    urgencyLevel: str
    includeCalendarLink: bool = False
    includeInterviewPrep: bool = False
    requestPortfolio: bool = False
    selectedTimeSlot: Optional[Dict[str, str]] = None
    candidateSummary: str
    candidateScore: float

class JDRequest(BaseModel):
    jobTitle: str
    experienceLevel: str
    yearsOfExperience: Optional[str] = None
    department: Optional[str] = None
    employmentType: Optional[str] = "Full-time"
    workLocation: Optional[str] = None
    companySize: Optional[str] = None
    industry: Optional[str] = None
    keySkills: Optional[str] = None
    companyName: Optional[str] = None
    salaryRange: Optional[str] = None
    additionalRequirements: Optional[str] = None
