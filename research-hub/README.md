# research-hub

An MCP server that consolidates AI research into NotebookLM. Send a research question to multiple AI providers in parallel, collect their responses, and save everything as sources in a NotebookLM notebook.

## Modes of operation

1. **Fan-out mode** — Ask a research question, get answers from multiple AI providers simultaneously, and save them all to NotebookLM.
2. **Auto-save mode** — Chat with a single AI provider and flag any response as "save-worthy" to add it to your notebook.

## Supported providers

| Provider | Status | Env Variable |
|---|---|---|
| Perplexity | Implemented | `PERPLEXITY_API_KEY` |
| Anthropic/Claude | Implemented | `ANTHROPIC_API_KEY` |
| OpenAI | Scaffold | `OPENAI_API_KEY` |
| DeepSeek | Scaffold | `DEEPSEEK_API_KEY` |
| Google Gemini | Scaffold | `GEMINI_API_KEY` |

## Setup

```bash
pip install -e .
```

Set environment variables for the providers you want to use:

```bash
export PERPLEXITY_API_KEY="pplx-..."
export ANTHROPIC_API_KEY="sk-ant-..."
```

## MCP Tools

| Tool | Description |
|---|---|
| `research_fanout` | Send a question to multiple providers in parallel and save results to NotebookLM |
| `research_save` | Save a specific piece of content to the current NotebookLM notebook |
| `research_configure` | Set default providers, notebook, and auto-save preferences |
| `notebook_status` | Show current notebook info and session stats |
| `provider_list` | List available providers and their configuration status |

## Usage with Claude Desktop

Add to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "research-hub": {
      "command": "research-hub",
      "env": {
        "PERPLEXITY_API_KEY": "your-key",
        "ANTHROPIC_API_KEY": "your-key"
      }
    }
  }
}
```

## Configuration

Config is stored in `~/.research-hub/config.json` and can be set via the `research_configure` tool.

## Project structure

```
research-hub/
  src/research_hub/
    server.py            # MCP server entry point
    config.py            # Configuration management
    notebooklm.py        # NotebookLM integration wrapper
    providers/
      base.py            # Abstract provider interface
      perplexity.py      # Perplexity (implemented)
      anthropic.py       # Claude (implemented)
      openai.py          # Scaffold
      deepseek.py        # Scaffold
      gemini.py          # Scaffold
  pyproject.toml
  README.md
```
