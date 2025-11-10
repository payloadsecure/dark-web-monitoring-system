from fastapi import FastAPI
from .api.v1 import router as api_router
from .db import engine, Base
import os

app = FastAPI(title="Dark Web Monitoring System")

@app.get("/health")
async def health():
    return {"status": "ok"}

app.include_router(api_router, prefix="/api/v1")
