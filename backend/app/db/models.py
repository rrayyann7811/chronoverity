"""SQLite representation of §6.1 documents and chunks."""

from datetime import date

from sqlmodel import Field, SQLModel


class Document(SQLModel, table=True):
    doc_id: str = Field(primary_key=True)
    title: str
    topic: str = Field(index=True)
    version: int | None
    issuer: str
    source_type: str
    authority: float
    published_date: date
    valid_from: date | None
    valid_to: date | None
    supersedes: str | None
    superseded_by: str | None
    content: str


class Chunk(SQLModel, table=True):
    chunk_id: str = Field(primary_key=True)
    doc_id: str = Field(foreign_key="document.doc_id", index=True)
    n: int
    text: str
    embed_text: str
    word_count: int
