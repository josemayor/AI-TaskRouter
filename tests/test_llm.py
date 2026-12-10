from collections.abc import Iterator
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import httpx
import pytest
from openai import (
    APIConnectionError,
    APIError,
    APITimeoutError,
)
from pydantic import SecretStr, ValidationError

from app.config import Settings
from app.exceptions import (
    LLMConnectionError,
    LLMError,
    LLMProviderError,
    LLMResponseError,
    LLMTimeoutError,
)
from app.models import IntentClassification, TaskType
from app.services.llm import LLMService


@pytest.fixture
def llm_service() -> Iterator[tuple[LLMService, AsyncMock, AsyncMock]]:
    settings = Settings(
        llm_base_url="http://localhost:1234/v1",
        llm_api_key=SecretStr("test-key"),
        llm_model="test-model",
        llm_timeout=30.0,
        llm_max_retries=0,
    )

    with patch("app.services.llm.AsyncOpenAI") as mock_class:
        mock_client = mock_class.return_value

        mock_parse = AsyncMock()
        mock_close = AsyncMock()

        mock_client.chat.completions.parse = mock_parse
        mock_client.close = mock_close

        service = LLMService(settings)

        yield service, mock_parse, mock_close


@pytest.mark.asyncio
async def test_generate_structured(
    llm_service: tuple[LLMService, AsyncMock, AsyncMock],
) -> None:
    service, mock_parse, _ = llm_service

    expected = IntentClassification(
        task_type=TaskType.SUMMARIZE,
        reasoning="Test classification",
    )

    mock_parse.return_value = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(
                    parsed=expected,
                )
            )
        ]
    )

    result = await service.generate_structured(
        system_prompt="Test system prompt",
        user_prompt="Summarize this document",
        response_model=IntentClassification,
    )

    assert result == expected

    mock_parse.assert_awaited_once_with(
        model="test-model",
        messages=[
            {
                "role": "system",
                "content": "Test system prompt",
            },
            {
                "role": "user",
                "content": "Summarize this document",
            },
        ],
        response_format=IntentClassification,
    )


@pytest.mark.asyncio
async def test_generate_without_choices(
    llm_service: tuple[LLMService, AsyncMock, AsyncMock],
) -> None:
    service, mock_parse, _ = llm_service

    mock_parse.return_value = SimpleNamespace(choices=[])

    with pytest.raises(
        LLMResponseError,
        match="The LLM returned no choices",
    ):
        await service.generate_structured(
            system_prompt="Test",
            user_prompt="Test",
            response_model=IntentClassification,
        )


@pytest.mark.asyncio
async def test_generate_without_parsed_response(
    llm_service: tuple[LLMService, AsyncMock, AsyncMock],
) -> None:
    service, mock_parse, _ = llm_service

    mock_parse.return_value = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(parsed=None))]
    )

    with pytest.raises(
        LLMResponseError,
        match="No valid structured response",
    ):
        await service.generate_structured(
            system_prompt="Test",
            user_prompt="Test",
            response_model=IntentClassification,
        )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("sdk_error", "expected_error"),
    [
        (
            APITimeoutError(request=httpx.Request("POST", "http://localhost/v1")),
            LLMTimeoutError,
        ),
        (
            APIConnectionError(request=httpx.Request("POST", "http://localhost/v1")),
            LLMConnectionError,
        ),
        (
            APIError(
                "Provider error",
                request=httpx.Request("POST", "http://localhost/v1"),
                body=None,
            ),
            LLMProviderError,
        ),
    ],
)
async def test_generate_sdk_error(
    llm_service: tuple[LLMService, AsyncMock, AsyncMock],
    sdk_error: APIError,
    expected_error: type[LLMError],
) -> None:
    service, mock_parse, _ = llm_service

    mock_parse.side_effect = sdk_error

    with pytest.raises(expected_error) as exc_info:
        await service.generate_structured(
            system_prompt="Test",
            user_prompt="Test",
            response_model=IntentClassification,
        )

    assert exc_info.value.__cause__ is sdk_error


@pytest.mark.asyncio
async def test_generate_validation_error(
    llm_service: tuple[LLMService, AsyncMock, AsyncMock],
) -> None:
    service, mock_parse, _ = llm_service

    with pytest.raises(ValidationError) as exc_info:
        IntentClassification.model_validate(
            {
                "task_type": "invalid-task",
                "reasoning": "Invalid classification",
            }
        )

    mock_parse.side_effect = exc_info.value

    with pytest.raises(LLMResponseError):
        await service.generate_structured(
            system_prompt="Test",
            user_prompt="Test",
            response_model=IntentClassification,
        )


@pytest.mark.asyncio
async def test_close(
    llm_service: tuple[LLMService, AsyncMock, AsyncMock],
) -> None:
    service, _, mock_close = llm_service

    await service.close()

    mock_close.assert_awaited_once()
