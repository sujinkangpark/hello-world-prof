"""Abstract base class for AI research providers."""

from __future__ import annotations

import os
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class ProviderResponse:
    """Standardized response from any AI provider."""

    provider: str
    content: str
    query: str
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    citations: list[str] = field(default_factory=list)
    model: str = ""
    error: str | None = None

    def to_source_text(self) -> str:
        """Format this response as a text source for NotebookLM."""
        lines = [
            f"# Research Response from {self.provider}",
            f"**Query:** {self.query}",
            f"**Timestamp:** {self.timestamp}",
        ]
        if self.model:
            lines.append(f"**Model:** {self.model}")
        lines.append("")
        lines.append(self.content)
        if self.citations:
            lines.append("")
            lines.append("## Citations")
            for i, citation in enumerate(self.citations, 1):
                lines.append(f"{i}. {citation}")
        return "\n".join(lines)


class Provider(ABC):
    """Abstract base class that all AI providers must implement."""

    name: str = "base"
    env_key: str = ""

    def __init__(self) -> None:
        self.api_key: str | None = os.environ.get(self.env_key) if self.env_key else None

    @property
    def is_configured(self) -> bool:
        """Check if the provider has a valid API key set."""
        return self.api_key is not None and len(self.api_key) > 0

    @abstractmethod
    async def query(self, question: str) -> ProviderResponse:
        """Send a research question to this provider and return the response."""
        ...

    def status(self) -> dict:
        """Return provider status info."""
        return {
            "name": self.name,
            "configured": self.is_configured,
            "env_var": self.env_key,
        }
