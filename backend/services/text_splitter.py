# backend/services/text_splitter.py

from backend.core.config import settings
from loguru import logger


def split_into_chunks(pages: list[dict]) -> list[dict]:
    """
    Temizlenmiş sayfa listesini chunk'lara böler.
    """
    chunks = []
    chunk_size = settings.chunk_size
    overlap = settings.chunk_overlap

    for page in pages:
        text = page["text"]
        source = page["source"]
        page_num = page["page"]

        page_chunks = _chunk_text(text, chunk_size, overlap)

        for i, chunk_text in enumerate(page_chunks):
            chunks.append({
                "text": chunk_text,
                "source": source,
                "page": page_num,
                "chunk_index": i
            })

    logger.info(f"Chunking tamamlandı: toplam {len(chunks)} chunk üretildi")
    return chunks


def _chunk_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    """
    Tek bir metni overlap'li chunk'lara böler.
    """
    if not text:
        return []

    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:
        end = start + chunk_size

        if end >= text_length:
            chunk = text[start:].strip()
            if chunk:
                chunks.append(chunk)
            break

        boundary = text.rfind(" ", start, end)
        if boundary == -1:
            boundary = end

        chunk = text[start:boundary].strip()
        if chunk:
            chunks.append(chunk)

        start = boundary - overlap

    return chunks