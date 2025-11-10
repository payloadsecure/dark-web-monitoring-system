from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, Float, func, ForeignKey
from .db import Base
import uuid
from sqlalchemy.orm import relationship

def gen_uuid():
    return str(uuid.uuid4())

class Client(Base):
    __tablename__ = "clients"
    id = Column(String, primary_key=True, default=gen_uuid)
    name = Column(String, nullable=False)
    contact_email = Column(String, nullable=True)
    created_at = Column(DateTime, server_default=func.now())

class Finding(Base):
    __tablename__ = "findings"
    id = Column(String, primary_key=True, default=gen_uuid)
    client_id = Column(String, ForeignKey("clients.id"), nullable=False)
    source = Column(String, nullable=False)
    title = Column(String, nullable=True)
    content = Column(Text, nullable=False)
    #details = Column(JSON, nullable=True)
    dedup_hash = Column(String, nullable=False, index=True)
    score = Column(Float, default=0.0)
    status = Column(String, server_default="new")
    created_at = Column(DateTime, server_default=func.now())

    client = relationship("Client")

# Raw storage of everything collected (for threat intel / hybrid mode)
class RawItem(Base):
    __tablename__ = "raw_items"
    id = Column(String, primary_key=True, default=gen_uuid)
    source = Column(String, nullable=False)
    url = Column(String, nullable=True)
    raw_text = Column(Text, nullable=False)
    raw_metadata = Column(JSON, nullable=True)
    fetched_at = Column(DateTime, server_default=func.now())
