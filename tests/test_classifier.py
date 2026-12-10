from unittest.mock import AsyncMock, Mock

import pytest

from app.core.classifier import SYSTEM_PROMPT, IntentClassifier
from app.exceptions import LLMTimeoutError
from app.models import IntentClassification, TaskType
from app.services.llm import LLMService


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("instruction", "expected_type"),
    [
        ("Summarize this document", TaskType.SUMMARIZE),
        ("Extract customer names", TaskType.EXTRACT),
        ("Classify this ticket", TaskType.CLASSIFY),
        ("Book a flight", TaskType.UNKNOWN),
    ],
)
async def test_classify(
    instruction: str,
    expected_type: TaskType,
) -> None:
    mock_llm = Mock(spec=LLMService)

    mock_llm.generate_structured = AsyncMock(
        return_value=IntentClassification(
            task_type=expected_type,
            reasoning="Test classification",
        )
    )

    classifier = IntentClassifier(mock_llm)

    result = await classifier.classify(instruction)

    assert result.task_type == expected_type
    assert result.reasoning == "Test classification"

    mock_llm.generate_structured.assert_awaited_once_with(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=instruction,
        response_model=IntentClassification,
    )


@pytest.mark.asyncio
async def test_classify_propagates_llm_error() -> None:
    mock_llm = Mock(spec=LLMService)

    mock_llm.generate_structured = AsyncMock(
        side_effect=LLMTimeoutError("Request timed out")
    )

    classifier = IntentClassifier(mock_llm)

    with pytest.raises(LLMTimeoutError):
        await classifier.classify("Summarize this document")
