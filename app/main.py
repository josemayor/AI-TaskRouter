from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import health, tasks
from app.config import get_settings
from app.core.classifier import IntentClassifier
from app.core.execution import TaskExecutionService
from app.core.router import TaskRouter
from app.handlers.classify import ClassifyHandler
from app.handlers.extract import ExtractHandler
from app.handlers.summarize import SummarizeHandler
from app.models import TaskType
from app.services.llm import LLMService


@asynccontextmanager
async def lifespan(
    app: FastAPI,
) -> AsyncGenerator[None, None]:
    settings = get_settings()
    llm_service = LLMService(settings)

    try:
        classifier = IntentClassifier(llm_service)

        task_router = TaskRouter(
            handlers={
                TaskType.SUMMARIZE: SummarizeHandler(llm_service),
                TaskType.EXTRACT: ExtractHandler(llm_service),
                TaskType.CLASSIFY: ClassifyHandler(llm_service),
            }
        )

        execution_service = TaskExecutionService(
            classifier=classifier,
            router=task_router,
        )

        app.state.classifier = classifier
        app.state.task_router = task_router
        app.state.execution_service = execution_service

        yield

    finally:
        await llm_service.close()


app = FastAPI(
    title="AI Task Router",
    version="0.3.1",
    description=(
        "An intelligent API for classifying and routing natural language tasks."
    ),
    lifespan=lifespan,
)

app.include_router(health.router)
app.include_router(tasks.router)
