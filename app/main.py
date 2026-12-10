from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import health, tasks
from app.config import get_settings
from app.core.classifier import IntentClassifier
from app.services.llm import LLMService


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    settings = get_settings()
    llm_service = LLMService(settings)

    try:
        app.state.classifier = IntentClassifier(llm_service)
        yield
    finally:
        await llm_service.close()


app = FastAPI(
    title="AI Task Router",
    version="0.2.2",
    description=(
        "An intelligent API for classifying and routing natural language tasks."
    ),
    lifespan=lifespan,
)


app.include_router(health.router)
app.include_router(tasks.router)
