from unittest.mock import AsyncMock, Mock

import pytest

from app.core.router import TaskRouter
from app.exceptions import UnsupportedTaskError
from app.handlers.base import TaskHandler
from app.models import (
    SummaryResult,
    TaskRequest,
    TaskType,
)


def test_router_supported_tasks() -> None:
    handler = Mock(spec=TaskHandler)

    router = TaskRouter(
        handlers={
            TaskType.SUMMARIZE: handler,
        }
    )

    assert router.supports(TaskType.SUMMARIZE)
    assert not router.supports(TaskType.EXTRACT)

    assert router.get_supported_tasks() == [
        TaskType.SUMMARIZE,
    ]


def test_router_selects_handler() -> None:
    handler = Mock(spec=TaskHandler)

    router = TaskRouter(
        handlers={
            TaskType.SUMMARIZE: handler,
        }
    )

    assert router.get_handler(TaskType.SUMMARIZE) is handler


@pytest.mark.asyncio
async def test_router_executes_handler() -> None:
    handler = Mock(spec=TaskHandler)

    expected = SummaryResult(
        summary="Test summary",
    )

    handler.execute = AsyncMock(
        return_value=expected,
    )

    router = TaskRouter(
        handlers={
            TaskType.SUMMARIZE: handler,
        }
    )

    request = TaskRequest(
        instruction="Summarize this text",
        content="Example document content",
    )

    result = await router.execute(
        TaskType.SUMMARIZE,
        request,
    )

    assert result == expected

    handler.execute.assert_awaited_once_with(request)


@pytest.mark.parametrize(
    "task_type",
    [
        TaskType.EXTRACT,
        TaskType.CLASSIFY,
        TaskType.UNKNOWN,
    ],
)
def test_router_unsupported_task(
    task_type: TaskType,
) -> None:
    router = TaskRouter(
        handlers={
            TaskType.SUMMARIZE: Mock(spec=TaskHandler),
        }
    )

    with pytest.raises(UnsupportedTaskError):
        router.get_handler(task_type)
