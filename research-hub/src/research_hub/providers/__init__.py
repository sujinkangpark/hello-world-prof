"""AI provider modules for Research Hub."""

from research_hub.providers.base import Provider, ProviderResponse
from research_hub.providers.perplexity import PerplexityProvider
from research_hub.providers.anthropic import AnthropicProvider
from research_hub.providers.openai import OpenAIProvider
from research_hub.providers.deepseek import DeepSeekProvider
from research_hub.providers.gemini import GeminiProvider

PROVIDERS: dict[str, type[Provider]] = {
    "perplexity": PerplexityProvider,
    "anthropic": AnthropicProvider,
    "openai": OpenAIProvider,
    "deepseek": DeepSeekProvider,
    "gemini": GeminiProvider,
}

__all__ = [
    "Provider",
    "ProviderResponse",
    "PROVIDERS",
    "PerplexityProvider",
    "AnthropicProvider",
    "OpenAIProvider",
    "DeepSeekProvider",
    "GeminiProvider",
]
