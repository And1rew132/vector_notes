from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.routes import notes
from .core.config import get_settings
from .core.db import init_db


settings = get_settings()
app = FastAPI(title=settings.app_name)


def _build_cors_allow_list(raw: str) -> list[str]:
    if not raw:
        return ["*"]
    values = [item.strip() for item in raw.split(",") if item.strip()]
    return values or ["*"]


app.add_middleware(
    CORSMiddleware,
    allow_origins=_build_cors_allow_list(settings.allow_origins),
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/health", tags=["system"])
def health_check() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(notes.router, prefix=settings.api_prefix)

