from __future__ import annotations

import math
from typing import Iterable, Tuple

from ..models.note import Note
from ..repositories.note_repository import NoteRepository
from ..schemas.note import NoteCreate, NoteRead, NoteSearchResult, NoteUpdate
from .embedding import EmbeddingService, build_embedding_service


class NoteService:
    def __init__(self, repository: NoteRepository, embedder: EmbeddingService | None = None) -> None:
        self.repository = repository
        self.embedder = embedder or build_embedding_service()

    # CRUD -----------------------------------------------------------------
    def create(self, payload: NoteCreate) -> Note:
        embedding = self._embed_for_payload(payload.title, payload.content, payload.tags)
        note = Note(title=payload.title, content=payload.content, tags=payload.tags, embedding=embedding)
        return self.repository.create(note)

    def get(self, note_id: int) -> Note | None:
        return self.repository.get(note_id)

    def list(self, offset: int = 0, limit: int = 50) -> list[Note]:
        return self.repository.list(offset=offset, limit=limit)

    def delete(self, note_id: int) -> bool:
        return self.repository.delete(note_id)

    def update(self, note_id: int, payload: NoteUpdate) -> Note | None:
        needs_reembed = any(value is not None for value in (payload.title, payload.content, payload.tags))
        note = self.repository.update(note_id, title=payload.title, content=payload.content, tags=payload.tags)
        if note and needs_reembed:
            note.embedding = self._embed_for_payload(note.title, note.content, note.tags)
            note = self.repository.save(note)
        return note

    # Vector search --------------------------------------------------------
    def search(self, query: str, top_k: int = 5) -> list[NoteSearchResult]:
        query_embedding = self._normalize(self.embedder.embed(query))
        scored: list[NoteSearchResult] = []
        for note, embedding in self._notes_with_embeddings():
            score = self._cosine_similarity(query_embedding, embedding)
            if score > 0:
                scored.append(NoteSearchResult(note=self._to_read(note), score=score))
        scored.sort(key=lambda item: item.score, reverse=True)
        return scored[:top_k]

    def similar(self, note_id: int, top_k: int = 5) -> list[NoteSearchResult]:
        target = self.repository.get(note_id)
        if not target or not target.embedding:
            return []
        target_embedding = self._normalize(list(target.embedding))
        scored: list[NoteSearchResult] = []
        for note, embedding in self._notes_with_embeddings():
            if note.id == target.id:
                continue
            score = self._cosine_similarity(target_embedding, embedding)
            if score > 0:
                scored.append(NoteSearchResult(note=self._to_read(note), score=score))
        scored.sort(key=lambda item: item.score, reverse=True)
        return scored[:top_k]

    # Helpers --------------------------------------------------------------
    def _notes_with_embeddings(self) -> Iterable[Tuple[Note, list[float]]]:
        for note in self.repository.iter_all():
            if note.embedding:
                yield note, self._normalize(list(note.embedding))

    def _compose_text(self, title: str, content: str, tags: list[str]) -> str:
        tag_text = " ".join(tags)
        return f"{title}\n{content}\n{tag_text}".strip()

    def _embed_for_payload(self, title: str, content: str, tags: list[str]) -> list[float]:
        combined_text = self._compose_text(title, content, tags)
        return self._normalize(self.embedder.embed(combined_text))

    @staticmethod
    def _normalize(vector: list[float]) -> list[float]:
        if not vector:
            return vector
        norm = math.sqrt(sum(value * value for value in vector))
        if norm == 0:
            return vector
        return [value / norm for value in vector]

    @staticmethod
    def _cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
        if not vec_a or not vec_b or len(vec_a) != len(vec_b):
            return 0.0
        return sum(a * b for a, b in zip(vec_a, vec_b))

    @staticmethod
    def _to_read(note: Note) -> NoteRead:
        return NoteRead.from_orm(note)
