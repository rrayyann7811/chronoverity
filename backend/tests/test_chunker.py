from pathlib import Path

from app.ingestion.chunker import chunk_document
from app.ingestion.loader import load_document
from app.text import split_sentences


def test_chunks() -> None:
    meta, _ = load_document(
        Path(__file__).resolve().parents[2] / "data/corpus/canteen.md"
    )
    text = "\n\n".join(
        f"Sentence {i} has eight words in this paragraph." for i in range(60)
    )
    chunks = chunk_document(meta, text)
    assert len(chunks) >= 3
    for n, chunk in enumerate(chunks, 1):
        assert chunk.chunk_id == f"canteen#{n}"
        assert 120 <= chunk.word_count == len(chunk.text.split()) <= 220
        assert chunk.embed_text == f"{meta.title}. {chunk.text}"
        if n > 1:
            assert (
                split_sentences(chunks[n - 2].text)[-1]
                == split_sentences(chunk.text)[0]
            )
