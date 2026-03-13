"""DeepSeek provider — scaffold for future implementation."""

from __future__ import annotations

from research_hub.providers.base import Provider, ProviderResponse


class DeepSeekProvider(Provider):
    name = "deepseek"
    env_key = "DEEPSEEK_API_KEY"

    async def query(self, question: str) -> ProviderResponse:
        # TODO: Implement DeepSeek API integration
        return ProviderResponse(
            provider=self.name,
            content="",
            query=question,
            error="DeepSeek provider not yet implemented",
        )
