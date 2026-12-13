from typing import Annotated, cast

from fastapi import Depends, Request

from app.core.classifier import IntentClassifier
from app.core.execution import TaskExecutionService
from app.core.router import TaskRouter


def get_classifier(
    request: Request,
) -> IntentClassifier:
    return cast(
        IntentClassifier,
        request.app.state.classifier,
    )


def get_task_router(
    request: Request,
) -> TaskRouter:
    return cast(
        TaskRouter,
        request.app.state.task_router,
    )


def get_execution_service(
    request: Request,
) -> TaskExecutionService:
    return cast(
        TaskExecutionService,
        request.app.state.execution_service,
    )


ClassifierDep = Annotated[
    IntentClassifier,
    Depends(get_classifier),
]

TaskRouterDep = Annotated[
    TaskRouter,
    Depends(get_task_router),
]

ExecutionServiceDep = Annotated[
    TaskExecutionService,
    Depends(get_execution_service),
]
