from uuid import uuid4

from fastapi import APIRouter

from app.models import (
    CapabilitiesResponse,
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


@router.post("/tasks")
async def execute_task(
    request: TaskRequest,
) -> TaskResponse:
    return TaskResponse(
        task_id=uuid4(),
        task_type=TaskType.UNKNOWN,
        status=TaskStatus.PENDING,
    )

