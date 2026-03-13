"""OpenAI/ChatGPT provider — scaffold for future implementation."""

from __future__ import annotations

from research_hub.providers.base import Provider, ProviderResponse


class OpenAIProvider(Provider):
    name = "openai"
    env_key = "OPENAI_API_KEY"

    async def query(self, question: str) -> ProviderResponse:
        # TODO: Implement OpenAI API integration
        return ProviderResponse(
            provider=self.name,
            content="",
            query=question,
            error="OpenAI provider not yet implemented",
        )
