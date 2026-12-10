from fastapi import APIRouter

from app.models import HealthResponse

router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    summary="Health check endpoint",
    description="Returns the health status of the application",
)
async def health_check() -> HealthResponse:
    """Health check endpoint that returns the application status.

    This endpoint is typically used by load balancers and monitoring systems
    to verify that the application is running and healthy.

    Returns:
        HealthResponse: A response model containing the status field.
    """
    return HealthResponse(status="ok")
