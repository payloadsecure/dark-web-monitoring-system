import jinja2
import os
from datetime import datetime
from email.mime.text import MIMEText

TEMPLATE_DIR = os.path.join(os.path.dirname(__file__), "templates")
env = jinja2.Environment(loader=jinja2.FileSystemLoader(TEMPLATE_DIR))

def render_html_report(client_id, findings):
    tpl = env.get_template("report.html")
    return tpl.render(client_id=client_id, findings=findings, generated_at=datetime.utcnow().isoformat())

def send_email(to_email, subject, html_body):
    import smtplib
    from email.mime.multipart import MIMEMultipart

    SMTP_HOST = os.getenv("SMTP_HOST")
    SMTP_PORT = int(os.getenv("SMTP_PORT","587"))
    SMTP_USER = os.getenv("SMTP_USER")
    SMTP_PASS = os.getenv("SMTP_PASS")
    FROM = os.getenv("EMAIL_FROM")

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = FROM
    msg["To"] = to_email
    msg.attach(MIMEText(html_body, "html"))

    s = smtplib.SMTP(SMTP_HOST, SMTP_PORT)
    s.starttls()
    s.login(SMTP_USER, SMTP_PASS)
    s.send_message(msg)
    s.quit()
