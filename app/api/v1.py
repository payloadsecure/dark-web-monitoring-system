from fastapi import APIRouter, Header, HTTPException
from typing import List
from ..db import SessionLocal
from ..models import Client, Finding
from ..schemas import ClientCreate, ClientOut, FindingOut
from ..tasks import process_new_finding
import os
from ..reports import render_html_report, send_email
import subprocess

router = APIRouter()
ADMIN_API_KEY = os.getenv("ADMIN_API_KEY", "replace_with_api_key")

def check_api_key(x_api_key: str = Header(...)):
    if x_api_key != ADMIN_API_KEY:
        raise HTTPException(status_code=401, detail="invalid api key")

@router.post("/clients", response_model=ClientOut)
def register_client(payload: ClientCreate, x_api_key: str = Header(...)):
    check_api_key(x_api_key)
    session = SessionLocal()
    c = Client(name=payload.name, contact_email=payload.contact_email)
    session.add(c)
    session.commit()
    session.refresh(c)
    session.close()
    return {"id": c.id, "name": c.name, "contact_email": c.contact_email}

@router.get("/clients", response_model=List[ClientOut])
def list_clients(x_api_key: str = Header(...)):
    check_api_key(x_api_key)
    session = SessionLocal()
    items = session.query(Client).all()
    session.close()
    return [{"id": c.id, "name": c.name, "contact_email": c.contact_email} for c in items]

@router.post("/scan/trigger")
def trigger_scan(client_id: str, source: str, title: str = "", content: str = "", x_api_key: str = Header(...)):
    check_api_key(x_api_key)
    job = process_new_finding.delay(client_id, source, title, content, {})
    return {"status":"queued", "task_id": job.id}

@router.get("/findings", response_model=List[FindingOut])
def list_findings(client_id: str = None, x_api_key: str = Header(...)):
    check_api_key(x_api_key)
    session = SessionLocal()
    q = session.query(Finding)
    if client_id:
        q = q.filter_by(client_id=client_id)
    items = q.order_by(Finding.created_at.desc()).limit(200).all()
    session.close()
    return [{"id": f.id,"client_id": f.client_id,"source": f.source,"title": f.title,"content": f.content,"metadata": f.metadata,"score": f.score,"status": f.status} for f in items]

@router.post("/findings/{finding_id}/triage")
def triage_finding(finding_id: str, verdict: str, x_api_key: str = Header(...)):
    check_api_key(x_api_key)
    session = SessionLocal()
    f = session.query(Finding).filter_by(id=finding_id).first()
    if not f:
        raise HTTPException(status_code=404, detail="not found")
    if verdict not in ("valid","fp"):
        raise HTTPException(status_code=400, detail="verdict must be 'valid' or 'fp'")
    f.status = "triaged_valid" if verdict=="valid" else "triaged_fp"
    session.commit()
    session.close()
    return {"id": finding_id, "status": f.status}

@router.post("/report/generate")
def generate_report(client_id: str, email: str = None, x_api_key: str = Header(...)):
    check_api_key(x_api_key)
    session = SessionLocal()
    findings = session.query(Finding).filter_by(client_id=client_id, status="triaged_valid").order_by(Finding.created_at.desc()).all()
    findings_data = [{"id": f.id, "title": f.title, "content": f.content, "score": f.score, "status": f.status, "source": f.source} for f in findings]
    html = render_html_report(client_id, findings_data)
    outdir = "/tmp/dwms_reports"
    import os
    os.makedirs(outdir, exist_ok=True)
    fname = f"{outdir}/report_{client_id}.html"
    with open(fname,"w") as fh:
        fh.write(html)
    pdf_path = None
    try:
        pdf_path = f"{outdir}/report_{client_id}.pdf"
        subprocess.run(["wkhtmltopdf", fname, pdf_path], check=True, timeout=60)
    except Exception:
        pdf_path = None
    if email:
        try:
            send_email(email, f"DWMS Report for {client_id}", html)
        except Exception as e:
            return {"status":"generated","html": fname, "pdf": pdf_path, "email_sent": False, "email_error": str(e)}
    return {"status":"generated","html": fname, "pdf": pdf_path, "email_sent": bool(email)}
