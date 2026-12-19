import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from . import ai_service
from .models import DiagnosisRequest, DiagnosisResponse, HealthResponse

app = FastAPI(
    title="AI Maintenance Assistant for Electrical Equipment",
    description="Turns a technician's plain-language fault description (and optional photo) "
    "into a structured diagnosis: causes, steps, safety warnings, tools, parts, and confidence.",
    version="1.0.0",
)

_FRONTEND_ORIGIN = os.getenv(
    "FRONTEND_ORIGIN",
    "https://ai-electrical-assistant.vercel.app",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[_FRONTEND_ORIGIN, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(status="ok", ai_backend=ai_service.active_backend_name())


@app.post("/api/diagnose", response_model=DiagnosisResponse)
async def diagnose(req: DiagnosisRequest) -> DiagnosisResponse:
    if not req.description or len(req.description.strip()) < 3:
        raise HTTPException(status_code=400, detail="Please provide a fault description.")
    return await ai_service.diagnose(req)


@app.get("/")
async def root():
    return {
        "message": "AI Maintenance Assistant API is running.",
        "docs": "/docs",
        "diagnose_endpoint": "/api/diagnose",
    }
