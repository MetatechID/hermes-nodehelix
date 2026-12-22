"""NodeHelix as a Hermes model provider: pick NodeHelix in ``hermes model`` or pass ``--provider nodehelix``.

NodeHelix (https://nodehelix.io) serves DeepSeek, GLM and Seed chat models behind one OpenAI-compatible
API at https://nodehelix.io/api/v1, on a prepaid balance. What this plugin adds over a custom endpoint:

* The picker offers only chat models that take tools. The API's own model list also has image and video
  models, which Hermes cannot chat with.
* Context window, tool support, reasoning and image input are declared for each model.
* Requests ask for up to 32,768 output tokens, the API's cap. Without a value the API stops at 4,096,
  which can cut off long edits.

The plugin registers one model provider at import and nothing else. It opens no connections, reads no
credentials and touches no files: Hermes reads ``NODEHELIX_API_KEY`` and makes every request.
"""

from __future__ import annotations

from typing import Any, NamedTuple

from providers import register_provider
from providers.base import ProviderProfile

BASE_URL = "https://nodehelix.io/api/v1"
MAX_OUTPUT_TOKENS = 32_768


class ChatModel(NamedTuple):
    context_window: int
    reasoning: bool
    vision: bool


# Order sets the picker order. Values from NodeHelix's model catalogue on 2026-12-22.
MODELS: dict[str, ChatModel] = {
    "deepseek-v4.1-flash": ChatModel(1_024_000, reasoning=True, vision=True),
    "deepseek-v4.1-flash-economy": ChatModel(1_024_000, reasoning=True, vision=True),
    "deepseek-v4-pro": ChatModel(1_024_000, reasoning=True, vision=False),
    "glm-5.4": ChatModel(1_024_000, reasoning=True, vision=True),
    "glm-5.3-flash": ChatModel(1_024_000, reasoning=False, vision=True),
    "glm-5.2": ChatModel(1_024_000, reasoning=True, vision=False),
    "seed-2.1-turbo": ChatModel(256_000, reasoning=False, vision=True),
    "seed-2.0-pro": ChatModel(256_000, reasoning=False, vision=True),
    "seed-2.0-code": ChatModel(262_144, reasoning=False, vision=True),
}


class NodeHelixProfile(ProviderProfile):
    """NodeHelix's OpenAI-compatible endpoint, limited to the chat models listed above."""

    def get_model_context_length(self, model: str) -> int | None:
        listed = MODELS.get(model)
        return listed.context_window if listed else None

    def fetch_models(
        self, *, api_key: str | None = None, base_url: str | None = None, timeout: float = 8.0
    ) -> list[str] | None:
        live = super().fetch_models(api_key=api_key, base_url=base_url, timeout=timeout)
        if live is None:
            return None
        available = set(live)
        return [model for model in MODELS if model in available] or None


def _capabilities(model: ChatModel) -> dict[str, Any]:
    return {
        "context_window": model.context_window,
        "supports_tools": True,
        "supports_reasoning": model.reasoning,
        "supports_vision": model.vision,
    }


nodehelix = NodeHelixProfile(
    name="nodehelix",
    display_name="NodeHelix",
    description="NodeHelix - DeepSeek, GLM and Seed models on a prepaid balance",
    signup_url="https://nodehelix.io/register",
    env_vars=("NODEHELIX_API_KEY", "NODEHELIX_BASE_URL"),
    base_url=BASE_URL,
    hostname="nodehelix.io",
    auth_type="api_key",
    api_mode="chat_completions",
    default_max_tokens=MAX_OUTPUT_TOKENS,
    default_aux_model="deepseek-v4.1-flash-economy",
    fallback_models=tuple(MODELS),
    model_capabilities={model_id: _capabilities(model) for model_id, model in MODELS.items()},
)

register_provider(nodehelix)
