"""Load backend/.env once for all entry points (uvicorn, scripts, alembic, pytest)."""

from __future__ import annotations

from pathlib import Path

from dotenv import load_dotenv

_loaded = False


def load_env() -> None:
    global _loaded
    if _loaded:
        return
    backend_root = Path(__file__).resolve().parents[2]
    load_dotenv(backend_root / ".env")
    _loaded = True
