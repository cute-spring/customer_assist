from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.ops.admin import router as admin_router
from app.api.runtime.sessions import router as sessions_router
from app.schemas import HealthResponse
from app.settings import settings

app = FastAPI(title=settings.app_name)
app.include_router(sessions_router)
app.include_router(admin_router)

FRONTEND_DIR = Path(__file__).resolve().parents[1] / "frontend"
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


@app.get('/health', response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status='ok', service=settings.app_name)


@app.get("/")
def index() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/admin-ui")
def admin_ui() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "admin.html")
