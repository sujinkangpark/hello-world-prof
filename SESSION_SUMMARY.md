# Session Summary — Research Hub MCP Server

**Date:** May 5, 2026
**Repos:**
- `sujinkangpark/hello-world-prof` — original starter project
- `sujinkangpark/research-hub` — new MCP server project (created this session)

---

## What I Am Trying to Accomplish

Build an MCP (Model Context Protocol) server called **research-hub** that consolidates AI research into Google's NotebookLM. The server has two modes:

1. **Fan-out mode** — Send a research question to multiple AI providers (Perplexity, Claude, OpenAI, etc.) in parallel, collect all responses, and save them as sources in a NotebookLM notebook.
2. **Auto-save mode** — Chat with a single AI provider normally, but flag any response as "save-worthy" to store it in NotebookLM.

The goal is to make research across multiple AI tools organized and searchable in one place.

---

## What Was Built

### hello-world-prof (updated)
- Added a test for `main()` to improve test coverage (now 3 tests total)
- Removed the `research-hub/` subfolder after migrating it to its own repo

### research-hub (new repo, 13 files)
- **Provider system** — Abstract base class (`Provider`) with a common interface so adding new AI providers is plug-and-play
- **Perplexity provider** — Fully implemented with citation support
- **Anthropic/Claude provider** — Fully implemented
- **OpenAI, DeepSeek, Gemini** — Scaffolded (interface ready, API calls not yet implemented)
- **MCP server** — 5 tools exposed: `research_fanout`, `research_save`, `research_configure`, `notebook_status`, `provider_list`
- **NotebookLM wrapper** — Integration layer using `notebooklm-mcp-cli` as a dependency
- **Config management** — Stores user preferences in `~/.research-hub/config.json`

---

## System Perspective

### Architecture
```
MCP Client (Claude Desktop, etc.)
    │
    ▼
research-hub MCP Server (server.py)
    │
    ├── Provider Layer (base.py + individual providers)
    │     ├── Perplexity  ── httpx ──▶ Perplexity API
    │     ├── Anthropic   ── httpx ──▶ Anthropic API
    │     ├── OpenAI      (scaffold)
    │     ├── DeepSeek    (scaffold)
    │     └── Gemini      (scaffold)
    │
    ├── NotebookLM Layer (notebooklm.py)
    │     └── notebooklm-mcp-cli ──▶ Google NotebookLM
    │
    └── Config Layer (config.py)
          └── ~/.research-hub/config.json
```

### Key Technical Decisions
- **Python with `mcp` SDK** for the server framework
- **`httpx`** for async HTTP calls to AI providers
- **`asyncio.gather`** for parallel fan-out queries
- **API keys via environment variables** (PERPLEXITY_API_KEY, ANTHROPIC_API_KEY, etc.)
- **Lazy-loading** of `notebooklm-mcp-cli` so the server doesn't crash if the package isn't installed

---

## Difficulties Encountered

### 1. GitHub Repo Organization
**Problem:** The research-hub project was initially created as a subfolder inside `hello-world-prof`, making it look like a sub-project rather than an independent project.
**Resolution:** Created a separate GitHub repo (`sujinkangpark/research-hub`) and migrated the code. Cleaned up `hello-world-prof` by removing the subfolder.

### 2. Pushing to a New GitHub Repo from Claude Code
**Problem:** The Claude Code environment can only push to pre-authorized repos. Could not push directly to the new `research-hub` repo.
**Resolution:** Provided manual commands for the user to run on their local machine.

### 3. Git Authentication on Mac
**Problem:** Multiple auth failures when trying to push from local machine:
- SSH failed (`Permission denied (publickey)`) — no SSH key configured
- HTTPS failed (403) — macOS Keychain had cached old/no credentials
**Resolution:** Created a GitHub Personal Access Token, cleared the macOS keychain credential cache (`git credential-osxkeychain erase`), then pushed with token-based HTTPS auth.

### 4. Shell Comments in Terminal
**Problem:** Lines starting with `#` (comments in the instructions) caused `zsh: command not found` errors when pasted into the terminal.
**Resolution:** These were harmless — just informational comments that zsh tried to execute. The actual commands worked fine.

---

## Lessons Learned

1. **Start with separate repos from the beginning.** GitHub is one repo = one root folder. Unrelated projects should each have their own repo, not be nested as subfolders.

2. **Git authentication takes setup.** Pushing to GitHub requires either SSH keys or a Personal Access Token. The macOS Keychain can cache old credentials and block new ones — clearing it with `git credential-osxkeychain erase` fixes this.

3. **Test before expanding.** Before implementing more AI providers, validate the core pipeline (provider → response → NotebookLM save) with the ones already built. Bugs are easier to find with fewer moving parts.

4. **The hardest part is the integration you don't control.** The NotebookLM wrapper (`notebooklm.py`) was written based on assumptions about the `notebooklm-mcp-cli` API. This is the most likely point of failure and needs to be validated against the real package.

5. **Virtual environments keep projects isolated.** Using `python3 -m venv venv` prevents dependency conflicts between projects. Deactivating when done is good hygiene but not critical.

6. **Claude Code runs on a remote server, not your local machine.** Files created here need to be pushed to GitHub and then cloned locally to access them on your own computer.

---

## Next Steps

1. **Verify NotebookLM integration** — Install `notebooklm-mcp-cli`, check the actual import path and API, adjust `notebooklm.py` if needed
2. **Live test with Perplexity** — Set `PERPLEXITY_API_KEY`, run `research_fanout`, confirm real responses with citations
3. **Live test with Anthropic** — Set `ANTHROPIC_API_KEY`, run fan-out with both providers in parallel
4. **Implement remaining providers** — OpenAI, DeepSeek, Gemini
5. **Write unit tests for research-hub** — Mocked provider responses to validate the pipeline without API keys
