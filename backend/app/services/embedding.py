from __future__ import annotations

import hashlib
import math
import re
from abc import ABC, abstractmethod
from typing import Sequence

from ..core.config import get_settings


class EmbeddingService(ABC):
    @abstractmethod
    def embed(self, text: str) -> list[float]:
        """Generate an embedding vector for a single text."""

    def embed_many(self, texts: Sequence[str]) -> list[list[float]]:
        return [self.embed(text) for text in texts]


class HashEmbeddingService(EmbeddingService):
    """Deterministic hashing-based embedding.

    Provides a lightweight fallback when no ML-based embedding service is configured.
    """

    def __init__(self, dimensions: int = 384) -> None:
        self.dimensions = dimensions

    def embed(self, text: str) -> list[float]:
        tokens = self._tokenize(text)
        vector = [0.0] * self.dimensions
        for token in tokens:
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            slot = int.from_bytes(digest[:4], "big") % self.dimensions
            vector[slot] += 1.0
        return self._normalize(vector)

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        return re.findall(r"[\w']+", text.lower())

    @staticmethod
    def _normalize(vector: list[float]) -> list[float]:
        norm = math.sqrt(sum(value * value for value in vector))
        if norm == 0:
            return vector
        return [value / norm for value in vector]


class OpenAIEmbeddingService(EmbeddingService):
    def __init__(self, api_key: str, model: str = "text-embedding-3-small") -> None:
        try:
            from openai import OpenAI  # type: ignore import-not-found
        except ImportError as exc:  # pragma: no cover - optional dependency
            raise RuntimeError(
                "openai package is not installed. Install it or switch EMBEDDING_BACKEND."
            ) from exc

        self.client = OpenAI(api_key=api_key)
        self.model = model

    def embed(self, text: str) -> list[float]:
        response = self.client.embeddings.create(model=self.model, input=text)
        return list(response.data[0].embedding)

    def embed_many(self, texts: Sequence[str]) -> list[list[float]]:
        response = self.client.embeddings.create(model=self.model, input=list(texts))
        return [list(item.embedding) for item in response.data]


class TransformerEmbeddingService(EmbeddingService):
    def __init__(self, model_name: str) -> None:
        try:
            from sentence_transformers import SentenceTransformer  # type: ignore import-not-found
        except ImportError as exc:  # pragma: no cover - optional dependency
            raise RuntimeError(
                "sentence-transformers is not installed. Install it or switch EMBEDDING_BACKEND."
            ) from exc

        self.model = SentenceTransformer(model_name)

    def embed(self, text: str) -> list[float]:
        return list(self.model.encode(text))

    def embed_many(self, texts: Sequence[str]) -> list[list[float]]:
        return [list(vector) for vector in self.model.encode(list(texts))]


def build_embedding_service() -> EmbeddingService:
    settings = get_settings()

    backend = settings.embedding_backend.lower()
    if backend == "openai" and settings.openai_api_key:
        return OpenAIEmbeddingService(settings.openai_api_key)

    if backend == "transformer" and settings.transformer_model:
        return TransformerEmbeddingService(settings.transformer_model)

    # Fallback: hashing embedder
    return HashEmbeddingService(settings.hash_dimensions)
