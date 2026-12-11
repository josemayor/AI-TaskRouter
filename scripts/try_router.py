import asyncio
from time import perf_counter

from app.config import get_settings
from app.core.classifier import IntentClassifier
from app.core.router import TaskRouter
from app.exceptions import LLMError, TaskRoutingError
from app.handlers.summarize import SummarizeHandler
from app.models import TaskRequest, TaskType
from app.services.llm import LLMService


async def main() -> None:
    settings = get_settings()
    llm_service = LLMService(settings)

    try:
        classifier = IntentClassifier(llm_service)

        router = TaskRouter(
            handlers={
                TaskType.SUMMARIZE: SummarizeHandler(llm_service),
            }
        )

        request = TaskRequest(
            instruction="Summarize this text in two sentences.",
            content=(
                "The company reported a 15% increase in revenue "
                "during the last quarter. Operating costs decreased "
                "by 8%. The company plans to invest in artificial "
                "intelligence and expand into new international "
                "markets during the next year."
            ),
        )

        start_time = perf_counter()

        classification = await classifier.classify(request.instruction)

        print("Detected intent:")
        print(classification.model_dump_json(indent=2))

        result = await router.execute(
            task_type=classification.task_type,
            request=request,
        )

        print("\nTask result:")
        print(result.model_dump_json(indent=2))

        elapsed_ms = (perf_counter() - start_time) * 1000

        print(f"\nExecution time: {elapsed_ms:.2f} ms")

    except (LLMError, TaskRoutingError) as exc:
        print(f"Error: {exc}")

    finally:
        await llm_service.close()


if __name__ == "__main__":
    asyncio.run(main())
