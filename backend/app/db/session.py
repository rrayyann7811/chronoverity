"""Local SQLite session factory."""

from functools import lru_cache
from pathlib import Path

from sqlalchemy import URL, Engine
from sqlmodel import create_engine


@lru_cache
def engine_for(path: Path) -> Engine:
    return create_engine(URL.create("sqlite", database=str(path)))
