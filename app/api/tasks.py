from time import perf_counter
from uuid import uuid4

from fastapi import APIRouter, HTTPException

from app.dependencies import ClassifierDep
from app.exceptions import (
    LLMConnectionError,
    LLMError,
    LLMTimeoutError,
)
from app.models import (
    CapabilitiesResponse,
    RouteRequest,
    RouteResponse,
    TaskRequest,
    TaskResponse,
    TaskStatus,
    TaskType,
)

router = APIRouter(tags=["Tasks"])


@router.get("/capabilities")
async def get_capabilities() -> CapabilitiesResponse:
    return CapabilitiesResponse(
        supported_tasks=[
            TaskType.SUMMARIZE,
            TaskType.EXTRACT,
            TaskType.CLASSIFY,
        ]
    )


@router.post("/route")
async def route_task(
    request: RouteRequest,
    classifier: ClassifierDep,
) -> RouteResponse:
    start_time = perf_counter()

    try:
        classification = await classifier.classify(request.instruction)

    except LLMTimeoutError as exc:
        raise HTTPException(
            status_code=504,
            detail="The LLM provider timed out.",
        ) from exc

    except LLMConnectionError as exc:
        raise HTTPException(
            status_code=503,
            detail="The LLM provider is unavailable.",
        ) from exc

    except LLMError as exc:
        raise HTTPException(
            status_code=502,
            detail="The LLM provider returned an error.",
        ) from exc

    execution_time_ms = (perf_counter() - start_time) * 1000

    return RouteResponse(
        task_type=classification.task_type,
        reasoning=classification.reasoning,
        execution_time_ms=round(execution_time_ms, 2),
    )


@router.post("/tasks")
async def execute_task(
    request: TaskRequest,
) -> TaskResponse:
    return TaskResponse(
        task_id=uuid4(),
        task_type=TaskType.UNKNOWN,
        status=TaskStatus.PENDING,
    )
