from typing import TypeVar

from openai import (
    APIConnectionError,
    APIError,
    APITimeoutError,
    AsyncOpenAI,
    ContentFilterFinishReasonError,
    LengthFinishReasonError,
)
from pydantic import BaseModel, ValidationError

from app.config import Settings
from app.exceptions import (
    LLMConnectionError,
    LLMProviderError,
    LLMResponseError,
    LLMTimeoutError,
)

# Permite construir un método genérico para trabajar con cualquier modelo Pydantic
T = TypeVar("T", bound=BaseModel)


# Este componente será responsable exclusivamente de comunicarse con el proveedor LLM
# No debe conocer nada sobre clasificación, resúmenes o routing


class LLMService:
    def __init__(self, settings: Settings) -> None:
        self.model = settings.llm_model

        self.client = AsyncOpenAI(
            base_url=settings.llm_base_url,
            api_key=settings.llm_api_key.get_secret_value(),
            timeout=settings.llm_timeout,
            max_retries=settings.llm_max_retries,
        )

    async def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_model: type[T],
    ) -> T:
        try:
            completion = await self.client.chat.completions.parse(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt,
                    },
                    {
                        "role": "user",
                        "content": user_prompt,
                    },
                ],
                response_format=response_model,
            )

        except APITimeoutError as exc:
            raise LLMTimeoutError("The LLM request timed out.") from exc

        except APIConnectionError as exc:
            raise LLMConnectionError("Could not connect to the LLM provider.") from exc

        except (
            ValidationError,
            LengthFinishReasonError,
            ContentFilterFinishReasonError,
        ) as exc:
            raise LLMResponseError("The LLM returned an invalid response.") from exc

        except APIError as exc:
            raise LLMProviderError("The LLM provider returned an error.") from exc

        if not completion.choices:
            raise LLMResponseError("The LLM returned no choices.")

        result = completion.choices[0].message.parsed

        if result is None:
            raise LLMResponseError("No valid structured response was returned.")

        return result

    async def close(self) -> None:
        await self.client.close()
