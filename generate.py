from fastapi import APIRouter
from ..schemas import EmailRequest, JDRequest
from ..services.emailer import generate_interview_email
from ..services.llm import chat
import textwrap

router = APIRouter(prefix="/api/generate", tags=["generate"])

@router.post("/email")
def gen_email(req: EmailRequest):
    email = generate_interview_email(req.model_dump())
    return {"email": email}

@router.post("/job_description")
def gen_jd(req: JDRequest):
    prompt = textwrap.dedent(f"""
    Create a comprehensive job description.

    Job Title: {req.jobTitle}
    Experience Level: {req.experienceLevel}
    Years of Experience: {req.yearsOfExperience or 'Not specified'}
    Department: {req.department or 'Not specified'}
    Employment Type: {req.employmentType or 'Full-time'}
    Work Location: {req.workLocation or 'Not specified'}
    Company Size: {req.companySize or 'Not specified'}
    Industry: {req.industry or 'Not specified'}
    Key Skills Required: {req.keySkills or 'Not specified'}
    Company Name: {req.companyName or '[Company Name]'}
    Salary Range: {req.salaryRange or 'Competitive'}
    Additional Requirements: {req.additionalRequirements or 'None'}

    Requirements:
    - 300-500 words
    - Plain text, no markdown
    - Sections: Job Overview, Key Responsibilities, Required Qualifications, Preferred Qualifications, Technical Skills, Soft Skills, What We Offer
    """).strip()
    jd = chat("You write job descriptions.", prompt)
    return {"jobDescription": jd}
