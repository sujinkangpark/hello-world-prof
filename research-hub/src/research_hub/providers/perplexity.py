"""Perplexity AI provider — optimized for research with citations."""

from __future__ import annotations

import httpx

from research_hub.providers.base import Provider, ProviderResponse


class PerplexityProvider(Provider):
    name = "perplexity"
    env_key = "PERPLEXITY_API_KEY"

    API_URL = "https://api.perplexity.ai/chat/completions"
    DEFAULT_MODEL = "sonar"

    async def query(self, question: str) -> ProviderResponse:
        if not self.is_configured:
            return ProviderResponse(
                provider=self.name,
                content="",
                query=question,
                error="PERPLEXITY_API_KEY not set",
            )

        payload = {
            "model": self.DEFAULT_MODEL,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are a research assistant. Provide thorough, well-sourced "
                        "answers. Include specific facts and cite your sources."
                    ),
                },
                {"role": "user", "content": question},
            ],
        }

        try:
            async with httpx.AsyncClient(timeout=60) as client:
                resp = await client.post(
                    self.API_URL,
                    json=payload,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                )
                resp.raise_for_status()
                data = resp.json()

            content = data["choices"][0]["message"]["content"]
            citations = data.get("citations", [])
            model = data.get("model", self.DEFAULT_MODEL)

            return ProviderResponse(
                provider=self.name,
                content=content,
                query=question,
                citations=citations,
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
