
import logging
import math

from google import genai
from google.genai import errors, types

from ai_sales_agent.core.exceptions.errors import LLMUnavailableError

logger = logging.getLogger(__name__)


class GeminiEmbeddingProvider:

    MODEL = "gemini-embedding-001"
    DIMENSIONS = 768

    def __init__(self, api_key: str) -> None:
        self.client = genai.Client(api_key=api_key)

    @staticmethod
    def normalize(values) -> list[float]:
        norm = math.sqrt(sum(value * value for value in values))

        if norm == 0:
            raise LLMUnavailableError("Zero embedding")

        return [float(value / norm) for value in values]

    async def embed_many(
        self,
        texts: list[str],
        task_type: str,
    ) -> list[list[float]]:

        if not texts:
            return []

        try:
            response = await self.client.aio.models.embed_content(
                model=self.MODEL,
                contents=texts,
                config=types.EmbedContentConfig(
                    task_type=task_type,
                    output_dimensionality=self.DIMENSIONS,
                ),
            )

            if not response.embeddings:
                raise LLMUnavailableError(
                    "Gemini returned no embeddings"
                )

            if len(response.embeddings) != len(texts):
                raise LLMUnavailableError(
                    "Embedding count mismatch"
                )

            result = []

            for item in response.embeddings:
                values = item.values

                if not values or len(values) != self.DIMENSIONS:
                    raise LLMUnavailableError(
                        "Invalid embedding dimensions"
                    )

                result.append(self.normalize(values))

            return result

        except errors.APIError as exc:
            logger.exception("Gemini embedding request failed")
            raise LLMUnavailableError(str(exc)) from exc

    async def embed(
        self,
        text: str,
        task_type: str,
    ) -> list[float]:

        results = await self.embed_many(
            [text],
            task_type,
        )
        return results[0]
