from __future__ import annotations

from fastapi import Depends
from sqlmodel import Session

from ..core.db import get_session
from ..repositories.note_repository import NoteRepository
from ..services.note_service import NoteService


def get_note_repository(session: Session = Depends(get_session)) -> NoteRepository:
    return NoteRepository(session)


def get_note_service(repository: NoteRepository = Depends(get_note_repository)) -> NoteService:
    return NoteService(repository)
