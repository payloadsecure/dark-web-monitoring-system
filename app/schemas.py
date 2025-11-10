from pydantic import BaseModel
from typing import Optional, Any, Dict

class ClientCreate(BaseModel):
    name: str
    contact_email: Optional[str]

class ClientOut(BaseModel):
    id: str
    name: str
    contact_email: Optional[str]

class FindingOut(BaseModel):
    id: str
    client_id: str
    source: str
    title: Optional[str]
    content: str
    metadata: Optional[Dict[str,Any]]
    score: float
    status: str
