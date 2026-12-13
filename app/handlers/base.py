from typing import Protocol

from app.models import TaskRequest, TaskResult


class TaskHandler(Protocol):
    async def execute(
        self,
        request: TaskRequest,
    ) -> TaskResult: ...
