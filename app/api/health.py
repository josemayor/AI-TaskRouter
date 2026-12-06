from fastapi import APIRouter

from app.models import HealthResponse

router = APIRouter(tags=["Health"])


@router.get("/health")
async def health_check() -> HealthResponse:
    return HealthResponse(status="ok")

