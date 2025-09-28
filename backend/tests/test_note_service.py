from sqlmodel import Session, SQLModel, create_engine

from app.repositories.note_repository import NoteRepository
from app.schemas.note import NoteCreate
from app.services.embedding import HashEmbeddingService
from app.services.note_service import NoteService


def test_create_and_search_note() -> None:
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    SQLModel.metadata.create_all(engine)

    with Session(engine) as session:
        repository = NoteRepository(session)
        service = NoteService(repository, embedder=HashEmbeddingService(dimensions=64))

        service.create(NoteCreate(title="First note", content="Learning about vector search", tags=["ideas"]))
        service.create(NoteCreate(title="Second note", content="Grocery list with apples and bananas", tags=["personal"]))

        results = service.search("vector", top_k=5)

        assert len(results) >= 1
        assert results[0].note.title == "First note"
