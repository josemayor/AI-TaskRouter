from time import perf_counter
from uuid import uuid4

from app.core.classifier import IntentClassifier
from app.core.router import TaskRouter
from app.models import (
    TaskRequest,
    TaskResponse,
    TaskStatus,
)


class TaskExecutionService:
    def __init__(
        self,
        classifier: IntentClassifier,
        router: TaskRouter,
    ) -> None:
        self.classifier = classifier
        self.router = router

    async def execute(
        self,
        request: TaskRequest,
    ) -> TaskResponse:
        task_id = uuid4()
        start_time = perf_counter()

        classification = await self.classifier.classify(request.instruction)

        handler = self.router.get_handler(classification.task_type)

        result = await self.router.execute(
            task_type=classification.task_type,
            request=request,
        )

        execution_time_ms = (perf_counter() - start_time) * 1000

        return TaskResponse(
            task_id=task_id,
            task_type=classification.task_type,
            status=TaskStatus.COMPLETED,
            handler=type(handler).__name__,
            result=result,
            execution_time_ms=round(execution_time_ms, 2),
        )
