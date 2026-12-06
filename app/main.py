from fastapi import FastAPI

from app.api import health, tasks

app = FastAPI(
    title="AI Task Router",
    version="0.1.0",
    description=(
        "An intelligent API for classifying "
        "and routing natural language tasks."
    ),
)

app.include_router(health.router)
app.include_router(tasks.router)

