from .llm import chat

def generate_interview_email(payload: dict) -> str:
    template = payload["template"]
    interviewType = payload["interviewType"]
    urgencyLevel = payload["urgencyLevel"]
    includeCalendarLink = payload.get("includeCalendarLink", False)
    includeInterviewPrep = payload.get("includeInterviewPrep", False)
    requestPortfolio = payload.get("requestPortfolio", False)
    selectedTimeSlot = payload.get("selectedTimeSlot")
    candidateSummary = payload.get("candidateSummary","")
    candidateScore = payload.get("candidateScore", 0)

    templateContext = {
        "technical": "Focus on technical assessment, coding challenges, and system design.",
        "cultural": "Emphasize team fit, culture, values, collaboration and communication.",
        "standard": "Balanced focus on role expectations and interpersonal skills."
    }.get(template,"standard")

    urgencyContext = {
        "Urgent": "Express urgency and expedited timeline.",
        "High Priority": "Mention priority consideration and prompt scheduling.",
    }.get(urgencyLevel, "Standard professional tone.")

    extras = []
    if includeCalendarLink: extras.append("include a scheduling link")
    if includeInterviewPrep: extras.append("provide interview prep tips")
    if requestPortfolio: extras.append("request portfolio/work samples")
    extras_str = ", ".join(extras) if extras else "None"

    system = "You write concise, polished recruiting emails."
    user = f"""Generate a professional interview invitation email.

TEMPLATE: {template} | FOCUS: {templateContext}
INTERVIEW TYPE: {interviewType}
URGENCY: {urgencyLevel} ({urgencyContext})
EXTRAS: {extras_str}
{f"SUGGESTED SLOT: {selectedTimeSlot['time']} on {selectedTimeSlot['date']}" if selectedTimeSlot else ""}

CANDIDATE:
- Summary: {candidateSummary}
- Match Score: {candidateScore}/10

Requirements:
- Warm but professional tone
- Personalized with candidate context
- Clear next steps
- 120-220 words
- Company enthusiasm
- If technical, include quick assessment details
Return only the email text, plain.
"""
    return chat(system, user)
