from typing import TypeVar

from openai import AsyncOpenAI
from pydantic import BaseModel

from app.config import Settings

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

        result = completion.choices[0].message.parsed

        if result is None:
            raise ValueError("The LLM did not return a valid structured response.")

        return result

    async def close(self) -> None:
        await self.client.close()
