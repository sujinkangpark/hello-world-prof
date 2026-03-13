"""Configuration management for Research Hub.

Stores user preferences in ~/.research-hub/config.json.
"""

from __future__ import annotations

import json
from pathlib import Path
from dataclasses import dataclass, field, asdict

CONFIG_DIR = Path.home() / ".research-hub"
CONFIG_FILE = CONFIG_DIR / "config.json"

DEFAULT_PROVIDERS = ["perplexity"]


@dataclass
class Config:
    default_providers: list[str] = field(default_factory=lambda: list(DEFAULT_PROVIDERS))
    default_notebook: str | None = None
    auto_save: bool = False
    session_sources_count: int = 0
    current_notebook_id: str | None = None

    def save(self) -> None:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        CONFIG_FILE.write_text(json.dumps(asdict(self), indent=2))

    @classmethod
    def load(cls) -> Config:
        if CONFIG_FILE.exists():
            data = json.loads(CONFIG_FILE.read_text())
            return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})
        return cls()
