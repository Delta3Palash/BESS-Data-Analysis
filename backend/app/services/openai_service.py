"""OpenAI API service."""
import time
from typing import Optional
from openai import AsyncOpenAI
from app.config import get_settings

settings = get_settings()


class OpenAIService:
    """OpenAI API operations."""

    def __init__(self):
        self.client: Optional[AsyncOpenAI] = None

    async def connect(self) -> None:
        """Initialize OpenAI client."""
        if settings.OPENAI_API_KEY:
            self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

    async def disconnect(self) -> None:
        """Close OpenAI client."""
        if self.client:
            await self.client.close()

    async def get_embedding(self, text: str) -> Optional[list[float]]:
        """Get embedding vector for text."""
        if not self.client:
            return None
        try:
            response = await self.client.embeddings.create(
                model=settings.OPENAI_EMBEDDING_MODEL,
                input=text,
            )
            return response.data[0].embedding
        except Exception:
            return None

    async def analyze_anomaly(
        self, anomaly_data: dict
    ) -> Optional[str]:
        """Analyze anomaly using GPT."""
        if not self.client:
            return None
        try:
            response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a BESS (Battery Energy Storage System) expert analyzing anomalies.",
                    },
                    {
                        "role": "user",
                        "content": f"Analyze this anomaly: {anomaly_data}",
                    },
                ],
                max_tokens=500,
            )
            return response.choices[0].message.content
        except Exception:
            return None

    async def check_health(self) -> tuple[bool, float, dict]:
        """
        Check OpenAI API health.

        Returns:
            tuple: (is_healthy, latency_ms, details)
        """
        start = time.time()
        try:
            if not self.client:
                await self.connect()

            if not self.client:
                return False, 0, {"error": "API key not configured"}

            # Quick embedding test
            await self.client.embeddings.create(
                model=settings.OPENAI_EMBEDDING_MODEL,
                input="test",
            )
            latency = (time.time() - start) * 1000
            return True, latency, {"model": settings.OPENAI_MODEL}
        except Exception as e:
            latency = (time.time() - start) * 1000
            return False, latency, {"error": str(e)}


# Global OpenAI service instance
openai_service = OpenAIService()


async def get_openai() -> OpenAIService:
    """Dependency for getting OpenAI service."""
    return openai_service
