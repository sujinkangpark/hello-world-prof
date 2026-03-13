"""Anthropic/Claude AI provider."""

from __future__ import annotations

import httpx

from research_hub.providers.base import Provider, ProviderResponse


class AnthropicProvider(Provider):
    name = "anthropic"
    env_key = "ANTHROPIC_API_KEY"

    API_URL = "https://api.anthropic.com/v1/messages"
    DEFAULT_MODEL = "claude-sonnet-4-20250514"

    async def query(self, question: str) -> ProviderResponse:
        if not self.is_configured:
            return ProviderResponse(
                provider=self.name,
                content="",
                query=question,
                error="ANTHROPIC_API_KEY not set",
            )

        payload = {
            "model": self.DEFAULT_MODEL,
            "max_tokens": 4096,
            "system": (
                "You are a research assistant. Provide thorough, well-structured "
                "answers with specific facts and details."
            ),
            "messages": [{"role": "user", "content": question}],
        }

        try:
            async with httpx.AsyncClient(timeout=60) as client:
                resp = await client.post(
                    self.API_URL,
                    json=payload,
                    headers={
                        "x-api-key": self.api_key,
                        "anthropic-version": "2023-06-01",
                        "Content-Type": "application/json",
                    },
                )
                resp.raise_for_status()
                data = resp.json()

            content = data["content"][0]["text"]
            model = data.get("model", self.DEFAULT_MODEL)

            return ProviderResponse(
                provider=self.name,
                content=content,
                query=question,
                model=model,
            )
        except httpx.HTTPStatusError as exc:
            return ProviderResponse(
                provider=self.name,
                content="",
                query=question,
                error=f"HTTP {exc.response.status_code}: {exc.response.text}",
            )
        except Exception as exc:
            return ProviderResponse(
                provider=self.name,
                content="",
                query=question,
                error=str(exc),
            )
