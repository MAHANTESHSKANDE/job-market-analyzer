from importlib import import_module
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from app.config import settings
app = FastAPI(
    title="Job Market Analyzer",
    description="AI-Powered Career Intelligence Platform",
    version="2.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in settings.ALLOWED_ORIGINS.split(",")
        if origin.strip()
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)
REQUIRED_MODULES = [
    "jobs",
    "analytics",
    "health",
    "resume",
    "career",
    "intelligence",
    "discovery"
]
ADDITIONAL_MODULES = [
    "interview",
    "safety",
    "auth",
    "applications",
    "realtime"
]
for module_name in REQUIRED_MODULES:
    module = import_module(f"app.api.{module_name}")
    app.include_router(module.router)
api_directory = Path(__file__).parent / "api"
for module_name in ADDITIONAL_MODULES:
    module_path = api_directory / f"{module_name}.py"
    if (
        module_path.exists()
        and module_path.read_text(
            encoding="utf-8-sig"
        ).strip()
    ):
        module = import_module(f"app.api.{module_name}")
        app.include_router(module.router)
@app.get("/", tags=["Root"])
def root():
    return {
        "message": "Job Market Analyzer API is running",
        "status": "success",
        "version": "2.0.0",
        "documentation": "/docs"
    }
@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return Response(status_code=204)
