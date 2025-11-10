# app/alerts.py
import os, smtplib, json
from email.message import EmailMessage
from dotenv import load_dotenv
load_dotenv()
ANALYST_EMAIL = os.getenv("ANALYST_EMAIL")
SMTP_HOST = os.getenv("SMTP_HOST")
SMTP_PORT = int(os.getenv("SMTP_PORT",587))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASS = os.getenv("SMTP_PASS")
EMAIL_FROM = os.getenv("EMAIL_FROM")

def send_alert(subject, html_body):
    if not SMTP_HOST or not ANALYST_EMAIL:
        print("Alert not sent: SMTP/analyst missing")
        return False
    msg = EmailMessage()
    msg["From"] = EMAIL_FROM
    msg["To"] = ANALYST_EMAIL
    msg["Subject"] = subject
    msg.set_content("Open HTML-capable email to view this alert")
    msg.add_alternative(html_body, subtype="html")
    with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=20) as s:
        s.starttls()
        s.login(SMTP_USER, SMTP_PASS)
        s.send_message(msg)
    return True
