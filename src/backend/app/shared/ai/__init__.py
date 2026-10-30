"""AI gateway (architecture.md, Section 5). Business modules call the AI provider only through
`get_chat_model()` and compute embeddings only through `get_embedder()`."""

from functools import lru_cache

from app.shared.ai.embedder import FastEmbedEmbedder
from app.shared.ai.fake import FakeChatModel
from app.shared.ai.live import LiveChatModel
from app.shared.ai.protocol import ChatMessage, ChatModel, ChatResult, Embedder, task_header
from app.shared.config import get_settings

__all__ = [
    "ChatMessage",
    "ChatModel",
    "ChatResult",
    "Embedder",
    "get_chat_model",
    "get_embedder",
    "task_header",
]


@lru_cache
def get_chat_model() -> ChatModel:
    settings = get_settings()
    if settings.ai_mode == "fake":
        return FakeChatModel()
    return LiveChatModel(settings)


@lru_cache
def get_embedder() -> Embedder:
    settings = get_settings()
    return FastEmbedEmbedder(settings.embedding_model, settings.fastembed_cache_dir)
