from typing import Protocol

from pydantic import BaseModel

from app.models import TaskRequest


class TaskHandler(Protocol):
    async def execute(
        self,
        request: TaskRequest,
    ) -> BaseModel: ...
