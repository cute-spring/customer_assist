from fastapi import FastAPI

from app.api.sessions import router as sessions_router
from app.schemas import HealthResponse
from app.settings import settings

app = FastAPI(title=settings.app_name)
app.include_router(sessions_router)


@app.get('/health', response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status='ok', service=settings.app_name)
