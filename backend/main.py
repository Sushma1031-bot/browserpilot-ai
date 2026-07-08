"""
BrowserPilot AI - FastAPI Application Entrypoint

Run locally with:
    uvicorn main:app --reload --host 0.0.0.0 --port 8000
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from api.routes import router as api_router
from config import settings
from database.db import init_db

app = FastAPI(
    title="BrowserPilot AI",
    description="Autonomous AI browser agent - plans, browses, extracts, and reports.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    init_db()


app.include_router(api_router, prefix="/api")

# Serve generated screenshots and reports so the frontend can link/download them
app.mount("/files/screenshots", StaticFiles(directory=settings.SCREENSHOTS_DIR), name="screenshots")
app.mount("/files/reports", StaticFiles(directory=settings.REPORTS_DIR), name="reports")


@app.get("/")
def health_check():
    return {"status": "ok", "service": "BrowserPilot AI backend"}
