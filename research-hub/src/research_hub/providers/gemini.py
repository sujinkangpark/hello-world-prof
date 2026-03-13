"""Google Gemini provider — scaffold for future implementation."""

from __future__ import annotations

from research_hub.providers.base import Provider, ProviderResponse


class GeminiProvider(Provider):
    name = "gemini"
    env_key = "GEMINI_API_KEY"

    async def query(self, question: str) -> ProviderResponse:
        # TODO: Implement Gemini API integration
        return ProviderResponse(
            provider=self.name,
            content="",
            query=question,
            error="Gemini provider not yet implemented",
        )
