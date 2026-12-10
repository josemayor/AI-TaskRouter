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


@router.get(
    "/capabilities",
    summary="Get supported tasks",
    description="Returns a list of task types that the application can process",
)
async def get_capabilities() -> CapabilitiesResponse:
    """Retrieve the list of supported task types.

    This endpoint informs clients about the task types that the application
    can handle, such as summarization, extraction, and classification.

    Returns:
        CapabilitiesResponse: A response model containing the supported task types.
    """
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
    """Route an instruction to the appropriate task type.

    This endpoint receives a user instruction, classifies it using the LLM
    classifier dependency, and returns the task type along with the classifier's
    reasoning and execution time.

    Args:
        request: The route request containing the user's instruction.
        classifier: The classifier dependency used to categorize the instruction.

    Returns:
        RouteResponse: A response model containing the task type, reasoning,
        and execution time in milliseconds.

    Raises:
        HTTPException: If the LLM provider times out (504), is unavailable (503),
            or returns an error (502).
    """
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


@router.post(
    "/tasks",
    summary="Execute a task",
    description="Execute a task based on the request type",
)
async def execute_task(
    request: TaskRequest,
) -> TaskResponse:
    """Execute a task based on the provided request.

    This endpoint creates a new task with a unique ID and initial status.
    The task type is set to UNKNOWN by default and can be updated by
    the routing mechanism.

    Args:
        request: The task request containing the user's instruction.

    Returns:
        TaskResponse: A response model containing the task ID, task type,
        and initial status (PENDING).
    """
    return TaskResponse(
        task_id=uuid4(),
        task_type=TaskType.UNKNOWN,
        status=TaskStatus.PENDING,
    )
