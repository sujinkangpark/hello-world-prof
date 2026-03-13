"""Research Hub MCP server entry point.

Exposes tools for fan-out research queries across AI providers
and saving results to NotebookLM notebooks.
"""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timezone

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

from research_hub.config import Config
from research_hub.notebooklm import NotebookLMClient
from research_hub.providers import PROVIDERS, Provider, ProviderResponse

logger = logging.getLogger(__name__)

app = Server("research-hub")

# Global state — initialized on startup
_config: Config = Config.load()
_notebook: NotebookLMClient = NotebookLMClient()
_providers: dict[str, Provider] = {name: cls() for name, cls in PROVIDERS.items()}


def _get_provider(name: str) -> Provider:
    provider = _providers.get(name)
    if provider is None:
        raise ValueError(
            f"Unknown provider '{name}'. Available: {', '.join(PROVIDERS)}"
        )
    return provider


async def _ensure_notebook(title: str | None = None) -> str:
    """Return the current notebook ID, creating one if needed."""
    if _config.current_notebook_id:
        return _config.current_notebook_id

    notebook_title = title or f"Research Hub — {datetime.now(timezone.utc).strftime('%Y-%m-%d')}"
    info = await _notebook.create_notebook(notebook_title)
    _config.current_notebook_id = info.notebook_id
    _config.default_notebook = info.notebook_id
    _config.save()
    return info.notebook_id


async def _save_response_to_notebook(response: ProviderResponse) -> bool:
    """Save a single provider response as a source in the current notebook."""
    notebook_id = await _ensure_notebook()
    source_text = response.to_source_text()
    title = f"{response.provider} — {response.query[:60]}"
    success = await _notebook.add_source(notebook_id, source_text, title=title)
    if success:
        _config.session_sources_count += 1
        _config.save()
    return success


# ---------------------------------------------------------------------------
# MCP Tool definitions
# ---------------------------------------------------------------------------

@app.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="research_fanout",
            description=(
                "Send a research question to multiple AI providers in parallel, "
                "collect their responses, and save them as sources in a NotebookLM notebook."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "question": {
                        "type": "string",
                        "description": "The research question to ask all providers.",
                    },
                    "providers": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": (
                            "List of provider names to query. "
                            f"Available: {', '.join(PROVIDERS)}. "
                            "Omit to use default providers."
                        ),
                    },
                    "notebook_title": {
                        "type": "string",
                        "description": "Optional title for the NotebookLM notebook (used if creating a new one).",
                    },
                },
                "required": ["question"],
            },
        ),
        Tool(
            name="research_save",
            description=(
                "Save a piece of text content (e.g. an AI response you found useful) "
                "as a source in the current NotebookLM notebook."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "content": {
                        "type": "string",
                        "description": "The text content to save.",
                    },
                    "provider": {
                        "type": "string",
                        "description": "Which AI provider this content came from.",
                    },
                    "question": {
                        "type": "string",
                        "description": "The original question or context for this content.",
                    },
                },
                "required": ["content"],
            },
        ),
        Tool(
            name="research_configure",
            description="Set default providers, default notebook, and auto-save preferences.",
            inputSchema={
                "type": "object",
                "properties": {
                    "default_providers": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": f"Default providers for fan-out. Available: {', '.join(PROVIDERS)}.",
                    },
                    "default_notebook": {
                        "type": "string",
                        "description": "Notebook ID to use as the default target.",
                    },
                    "auto_save": {
                        "type": "boolean",
                        "description": "Enable/disable auto-save mode.",
                    },
                },
            },
        ),
        Tool(
            name="notebook_status",
            description="Show current notebook info and how many sources have been saved this session.",
            inputSchema={"type": "object", "properties": {}},
        ),
        Tool(
            name="provider_list",
            description="List all available AI providers and whether they are configured with API keys.",
            inputSchema={"type": "object", "properties": {}},
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    match name:
        case "research_fanout":
            return await _handle_fanout(arguments)
        case "research_save":
            return await _handle_save(arguments)
        case "research_configure":
            return await _handle_configure(arguments)
        case "notebook_status":
            return await _handle_notebook_status()
        case "provider_list":
            return _handle_provider_list()
        case _:
            return [TextContent(type="text", text=f"Unknown tool: {name}")]


async def _handle_fanout(args: dict) -> list[TextContent]:
    question: str = args["question"]
    provider_names: list[str] = args.get("providers") or _config.default_providers
    notebook_title: str | None = args.get("notebook_title")

    # Validate providers
    for pname in provider_names:
        if pname not in PROVIDERS:
            return [TextContent(
                type="text",
                text=f"Unknown provider '{pname}'. Available: {', '.join(PROVIDERS)}",
            )]

    providers = [_get_provider(p) for p in provider_names]

    # Check that at least one provider is configured
    configured = [p for p in providers if p.is_configured]
    if not configured:
        unconfigured = [p.name for p in providers if not p.is_configured]
        env_hints = [f"  {p.name}: set {p.env_key}" for p in providers if not p.is_configured]
        return [TextContent(
            type="text",
            text=(
                f"No configured providers among: {', '.join(unconfigured)}\n"
                "Set the required environment variables:\n" + "\n".join(env_hints)
            ),
        )]

    # Fan-out: query all providers in parallel
    results: list[ProviderResponse] = await asyncio.gather(
        *(p.query(question) for p in providers)
    )

    # Ensure notebook exists
    if notebook_title:
        await _ensure_notebook(title=notebook_title)
    else:
        await _ensure_notebook()

    # Save successful results to NotebookLM
    saved_count = 0
    output_parts: list[str] = [f"## Research Fan-out: {question}\n"]

    for resp in results:
        output_parts.append(f"### {resp.provider}")
        if resp.error:
            output_parts.append(f"**Error:** {resp.error}\n")
            continue

        output_parts.append(resp.content)
        if resp.citations:
            output_parts.append("\n**Citations:**")
            for i, c in enumerate(resp.citations, 1):
                output_parts.append(f"  {i}. {c}")

        success = await _save_response_to_notebook(resp)
        if success:
            saved_count += 1
            output_parts.append(f"\n_Saved to NotebookLM_")
        else:
            output_parts.append(f"\n_Failed to save to NotebookLM_")
        output_parts.append("")

    output_parts.append(
        f"---\n**Summary:** Queried {len(results)} provider(s), "
        f"saved {saved_count} source(s) to NotebookLM."
    )

    return [TextContent(type="text", text="\n".join(output_parts))]


async def _handle_save(args: dict) -> list[TextContent]:
    content: str = args["content"]
    provider_name: str = args.get("provider", "unknown")
    question: str = args.get("question", "manual save")

    response = ProviderResponse(
        provider=provider_name,
        content=content,
        query=question,
    )

    success = await _save_response_to_notebook(response)

    if success:
        return [TextContent(
            type="text",
            text=(
                f"Saved to NotebookLM notebook.\n"
                f"Provider: {provider_name} | Sources this session: {_config.session_sources_count}"
            ),
        )]
    return [TextContent(type="text", text="Failed to save to NotebookLM.")]


async def _handle_configure(args: dict) -> list[TextContent]:
    changes: list[str] = []

    if "default_providers" in args:
        # Validate provider names
        for p in args["default_providers"]:
            if p not in PROVIDERS:
                return [TextContent(
                    type="text",
                    text=f"Unknown provider '{p}'. Available: {', '.join(PROVIDERS)}",
                )]
        _config.default_providers = args["default_providers"]
        changes.append(f"Default providers: {', '.join(_config.default_providers)}")

    if "default_notebook" in args:
        _config.default_notebook = args["default_notebook"]
        _config.current_notebook_id = args["default_notebook"]
        changes.append(f"Default notebook: {_config.default_notebook}")

    if "auto_save" in args:
        _config.auto_save = args["auto_save"]
        changes.append(f"Auto-save: {'enabled' if _config.auto_save else 'disabled'}")

    if changes:
        _config.save()
        return [TextContent(type="text", text="Configuration updated:\n" + "\n".join(f"- {c}" for c in changes))]

    return [TextContent(type="text", text="No configuration changes provided.")]


async def _handle_notebook_status() -> list[TextContent]:
    notebook_id = _config.current_notebook_id or "(none — will be created on first save)"
    return [TextContent(
        type="text",
        text=(
            f"**Notebook ID:** {notebook_id}\n"
            f"**Default notebook:** {_config.default_notebook or '(not set)'}\n"
            f"**Sources saved this session:** {_config.session_sources_count}\n"
            f"**Auto-save:** {'enabled' if _config.auto_save else 'disabled'}\n"
            f"**Default providers:** {', '.join(_config.default_providers)}"
        ),
    )]


def _handle_provider_list() -> list[TextContent]:
    lines = ["| Provider | Configured | Env Variable |", "|---|---|---|"]
    for name, provider in _providers.items():
        status = "Yes" if provider.is_configured else "No"
        lines.append(f"| {name} | {status} | `{provider.env_key}` |")
    return [TextContent(type="text", text="\n".join(lines))]


def main():
    """Run the MCP server over stdio."""
    import asyncio

    async def _run():
        async with stdio_server() as (read_stream, write_stream):
            await app.run(read_stream, write_stream, app.create_initialization_options())

    asyncio.run(_run())


if __name__ == "__main__":
    main()
