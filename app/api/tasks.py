from time import perf_counter

from fastapi import APIRouter, HTTPException

from app.dependencies import (
    ClassifierDep,
    ExecutionServiceDep,
    TaskRouterDep,
)
from app.exceptions import (
    LLMConnectionError,
    LLMError,
    LLMTimeoutError,
    UnsupportedTaskError,
)
from app.models import (
    CapabilitiesResponse,
    RouteRequest,
    RouteResponse,
    TaskRequest,
    TaskResponse,
)

router = APIRouter(tags=["Tasks"])


@router.get("/capabilities")
async def get_capabilities(
    task_router: TaskRouterDep,
) -> CapabilitiesResponse:
    return CapabilitiesResponse(supported_tasks=task_router.get_supported_tasks())


@router.post("/route")
async def route_task(
    request: RouteRequest,
    classifier: ClassifierDep,
) -> RouteResponse:
    start_time = perf_counter()

    try:
        classification = await classifier.classify(request.instruction)

    except LLMError as exc:
        raise llm_http_exception(exc) from exc

    execution_time_ms = (perf_counter() - start_time) * 1000

    return RouteResponse(
        task_type=classification.task_type,
        reasoning=classification.reasoning,
        execution_time_ms=round(execution_time_ms, 2),
    )


@router.post("/tasks")
async def execute_task(
    request: TaskRequest,
    execution_service: ExecutionServiceDep,
) -> TaskResponse:
    try:
        return await execution_service.execute(request)

    except UnsupportedTaskError as exc:
        raise HTTPException(
            status_code=422,
            detail="The requested task is not supported.",
        ) from exc

    except LLMError as exc:
        raise llm_http_exception(exc) from exc


def llm_http_exception(
    error: LLMError,
) -> HTTPException:
    if isinstance(error, LLMTimeoutError):
        return HTTPException(
            status_code=504,
            detail="The LLM provider timed out.",
        )

    if isinstance(error, LLMConnectionError):
        return HTTPException(
            status_code=503,
            detail="The LLM provider is unavailable.",
        )

    return HTTPException(
        status_code=502,
        detail="The LLM provider returned an error.",
    )
