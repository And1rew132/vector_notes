from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from ...schemas.note import NoteCreate, NoteRead, NoteSearchResult, NoteUpdate, SearchRequest
from ..deps import get_note_service
from ..services.note_service import NoteService


router = APIRouter(prefix="/notes", tags=["notes"])


@router.post("", response_model=NoteRead, status_code=status.HTTP_201_CREATED)
def create_note(payload: NoteCreate, service: NoteService = Depends(get_note_service)) -> NoteRead:
    note = service.create(payload)
    return NoteRead.from_orm(note)


@router.get("", response_model=list[NoteRead])
def list_notes(limit: int = 50, offset: int = 0, service: NoteService = Depends(get_note_service)) -> list[NoteRead]:
    notes = service.list(offset=offset, limit=limit)
    return [NoteRead.from_orm(note) for note in notes]


@router.get("/{note_id}", response_model=NoteRead)
def get_note(note_id: int, service: NoteService = Depends(get_note_service)) -> NoteRead:
    note = service.get(note_id)
    if not note:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    return NoteRead.from_orm(note)


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note(note_id: int, service: NoteService = Depends(get_note_service)) -> None:
    deleted = service.delete(note_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")


@router.patch("/{note_id}", response_model=NoteRead)
def update_note(note_id: int, payload: NoteUpdate, service: NoteService = Depends(get_note_service)) -> NoteRead:
    note = service.update(note_id, payload)
    if not note:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    return NoteRead.from_orm(note)


@router.post("/search", response_model=list[NoteSearchResult])
def search_notes(request: SearchRequest, service: NoteService = Depends(get_note_service)) -> list[NoteSearchResult]:
    return service.search(request.query, top_k=request.top_k)


@router.get("/{note_id}/similar", response_model=list[NoteSearchResult])
def similar_notes(note_id: int, top_k: int = 5, service: NoteService = Depends(get_note_service)) -> list[NoteSearchResult]:
    return service.similar(note_id, top_k=top_k)
