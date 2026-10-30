"""Local embedding model (ADR-004): fastembed with `EMBEDDING_MODEL`, 384 dimensions.

The model is downloaded into `FASTEMBED_CACHE_DIR` on first use (about 220 MB), loaded once per
process and reused. Embeddings are never sent to the AI provider.
"""

import threading
from typing import Any

from fastembed import TextEmbedding

from app.shared.ai.protocol import EMBEDDING_DIMENSIONS


class FastEmbedEmbedder:
    def __init__(self, model_name: str, cache_dir: str) -> None:
        self._model_name = model_name
        self._cache_dir = cache_dir
        self._model: Any = None
        self._lock = threading.Lock()

    def _load(self) -> Any:
        with self._lock:
            if self._model is None:
                self._model = TextEmbedding(model_name=self._model_name, cache_dir=self._cache_dir)
            return self._model

    def embed(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        vectors = [vector.tolist() for vector in self._load().embed(texts)]
        if any(len(vector) != EMBEDDING_DIMENSIONS for vector in vectors):
            raise ValueError(
                f"{self._model_name} does not return {EMBEDDING_DIMENSIONS} dimensions"
            )
        return vectors
