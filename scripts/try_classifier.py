import asyncio

from app.config import get_settings
from app.core.classifier import IntentClassifier
from app.services.llm import LLMService


async def main() -> None:
    settings = get_settings()
    llm_service = LLMService(settings)
    classifier = IntentClassifier(llm_service)

    instructions = [
        "Summarize this document.",
        "Extract all customer names.",
        "Classify this support ticket.",
        "Book a flight to London.",
        "Resume este documento.",
    ]

    try:
        for instruction in instructions:
            result = await classifier.classify(instruction)

            print(f"Instruction: {instruction}")
            print(result.model_dump_json(indent=2))
            print()

    finally:
        await llm_service.close()


if __name__ == "__main__":
    asyncio.run(main())
