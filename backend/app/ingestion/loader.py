"""Read and validate the Markdown corpus (AGENTS.md §6.1)."""

from datetime import date
from pathlib import Path
from typing import Annotated, Literal, Self

import frontmatter
from frontmatter.default_handlers import YAMLHandler
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from yaml import SafeLoader, YAMLError

AUTHORITY = {
    "regulator": 1.0,
    "official_policy": 0.9,
    "official_circular": 0.85,
    "department_notice": 0.7,
    "news": 0.5,
    "blog": 0.3,
    "forum": 0.2,
}
Slug = Annotated[str, Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")]
Name = Annotated[str, Field(min_length=1)]


class _Loader(SafeLoader):
    """Leave YAML dates to Pydantic so invalid calendar dates retain field names."""


_Loader.add_constructor("tag:yaml.org,2002:timestamp", SafeLoader.construct_scalar)


class _Handler(YAMLHandler):
    def load(self, fm: str, **kwargs: object) -> object:
        return super().load(fm, Loader=_Loader)


class DocumentMeta(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", str_strip_whitespace=True)
    doc_id: Slug
    title: Name
    topic: Slug
    version: int | None = Field(strict=True, ge=1)
    issuer: Name
    source_type: Literal[
        "regulator",
        "official_policy",
        "official_circular",
        "department_notice",
        "news",
        "blog",
        "forum",
    ]
    authority: float | None = Field(default=None, strict=True, ge=0, le=1)
    published_date: date
    valid_from: date | None
    valid_to: date | None
    supersedes: Slug | None = None

    @field_validator("published_date", "valid_from", "valid_to", mode="before")
    @classmethod
    def parse_date(cls, value: object) -> object:
        return date.fromisoformat(value) if isinstance(value, str) else value

    @model_validator(mode="after")
    def check_dates(self) -> Self:
        if self.valid_from and self.valid_to and self.valid_from > self.valid_to:
            raise ValueError("valid_to precedes valid_from")
        return self


def load_document(path: Path) -> tuple[DocumentMeta, str]:
    try:
        post = frontmatter.loads(path.read_text(encoding="utf-8"), handler=_Handler())
        meta = DocumentMeta.model_validate(post.metadata)
        if not post.content:
            raise ValueError("content is empty")
        return meta, post.content
    except (ValueError, TypeError, YAMLError) as exc:
        raise ValueError(f"{path}: front matter or content: {exc}") from exc


def load_corpus(directory: Path) -> list[tuple[DocumentMeta, str]]:
    docs = {}
    for path in sorted(directory.glob("*.md")):
        if path.name.startswith("_") or path.stem.lower() == "readme":
            continue
        meta, body = load_document(path)
        if meta.doc_id in docs:
            raise ValueError(f"{path}: duplicate doc_id {meta.doc_id}")
        docs[meta.doc_id] = (meta, body)
    return list(docs.values())
