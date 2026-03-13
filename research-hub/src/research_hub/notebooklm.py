"""NotebookLM integration wrapper.

Uses notebooklm-mcp-cli as the underlying library to create notebooks
and add text sources. This module wraps its Python API so the rest of
research-hub doesn't couple directly to the CLI tool.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class NotebookInfo:
    notebook_id: str
    title: str


class NotebookLMClient:
    """Wrapper around notebooklm-mcp-cli for creating notebooks and adding sources."""

    def __init__(self) -> None:
        self._client = None

    def _get_client(self):
        """Lazy-import and initialize the notebooklm-mcp-cli client."""
        if self._client is None:
            try:
                from notebooklm_mcp import NotebookLMClient as _NLMClient
                self._client = _NLMClient()
            except ImportError:
                logger.warning(
                    "notebooklm-mcp-cli not installed. "
                    "Install with: pip install notebooklm-mcp-cli"
                )
                raise
        return self._client

    async def create_notebook(self, title: str) -> NotebookInfo:
        """Create a new NotebookLM notebook and return its info."""
        try:
            client = self._get_client()
            result = await client.create_notebook(title=title)
            return NotebookInfo(
                notebook_id=result.get("notebook_id", result.get("id", "")),
                title=title,
            )
        except ImportError:
            return NotebookInfo(notebook_id="", title=title)
        except Exception as exc:
            logger.error("Failed to create notebook: %s", exc)
            raise

    async def add_source(
        self,
        notebook_id: str,
        content: str,
        title: str | None = None,
    ) -> bool:
        """Add a text source to an existing notebook. Returns True on success."""
        try:
            client = self._get_client()
            await client.add_source(
                notebook_id=notebook_id,
                content=content,
                title=title,
            )
            return True
        except ImportError:
            logger.warning("notebooklm-mcp-cli not available — source not saved")
            return False
        except Exception as exc:
            logger.error("Failed to add source to notebook %s: %s", notebook_id, exc)
            raise
