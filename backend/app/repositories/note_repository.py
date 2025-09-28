from __future__ import annotations

from datetime import datetime
from typing import Iterable, Optional

from sqlmodel import Session, select

from ..models.note import Note


class NoteRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def save(self, note: Note) -> Note:
        self.session.add(note)
        self.session.commit()
        self.session.refresh(note)
        return note

    def create(self, note: Note) -> Note:
        return self.save(note)

    def get(self, note_id: int) -> Optional[Note]:
        return self.session.get(Note, note_id)

    def list(self, offset: int = 0, limit: int = 50) -> list[Note]:
        statement = select(Note).order_by(Note.created_at.desc()).offset(offset).limit(limit)
        return list(self.session.exec(statement))

    def delete(self, note_id: int) -> bool:
        note = self.get(note_id)
        if not note:
            return False
        self.session.delete(note)
        self.session.commit()
        return True

    def update(
        self,
        note_id: int,
        *,
        title: Optional[str] = None,
        content: Optional[str] = None,
        tags: Optional[list[str]] = None,
    ) -> Optional[Note]:
        note = self.get(note_id)
        if not note:
            return None
        if title is not None:
            note.title = title
        if content is not None:
            note.content = content
        if tags is not None:
            note.tags = tags
        note.updated_at = datetime.utcnow()
        return self.save(note)

    def iter_all(self) -> Iterable[Note]:
        statement = select(Note)
        for note in self.session.exec(statement):
            yield note
