# backend/app/services/email.py
import os, smtplib
from email.mime.text import MIMEText
from email.utils import formataddr
from typing import Optional

SMTP_HOST = os.getenv("SMTP_HOST")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASS = os.getenv("SMTP_PASS")
SMTP_FROM = os.getenv("SMTP_FROM", SMTP_USER or "no-reply@example.com")
SMTP_FROM_NAME = os.getenv("SMTP_FROM_NAME", "Agentic HR")

def send_email(to_addr: str, subject: str, body: str, *, dry_run_fallback: bool = True) -> dict:
  """Send plain-text email via SMTP. If SMTP_* envs are missing and dry_run_fallback=True,
  we don't error: we just return the payload (so the UI still works in dev)."""
  payload = {"to": to_addr, "subject": subject, "body": body}
  if not all([SMTP_HOST, SMTP_USER, SMTP_PASS]):
    if dry_run_fallback:
      return {"status": "DRY_RUN", **payload}
    raise RuntimeError("SMTP env not configured")
  msg = MIMEText(body, "plain", "utf-8")
  msg["Subject"] = subject
  msg["From"] = formataddr((SMTP_FROM_NAME, SMTP_FROM))
  msg["To"] = to_addr

  with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as s:
    s.starttls()
    s.login(SMTP_USER, SMTP_PASS)
    s.sendmail(SMTP_FROM, [to_addr], msg.as_string())
  return {"status": "SENT", **payload}
