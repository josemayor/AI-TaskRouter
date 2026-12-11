from collections.abc import Mapping

from pydantic import BaseModel

from app.exceptions import UnsupportedTaskError
from app.handlers.base import TaskHandler
from app.models import TaskRequest, TaskType


class TaskRouter:
    def __init__(
        self,
        handlers: Mapping[TaskType, TaskHandler],
    ) -> None:
        self._handlers = dict(handlers)

    def supports(self, task_type: TaskType) -> bool:
        return task_type in self._handlers

    def get_supported_tasks(self) -> list[TaskType]:
        return list(self._handlers)

    def get_handler(
        self,
        task_type: TaskType,
    ) -> TaskHandler:
        handler = self._handlers.get(task_type)

        if handler is None:
            raise UnsupportedTaskError(
                f"No handler available for task: {task_type.value}"
            )

        return handler

    async def execute(
        self,
        task_type: TaskType,
        request: TaskRequest,
    ) -> BaseModel:
        handler = self.get_handler(task_type)

        return await handler.execute(request)
