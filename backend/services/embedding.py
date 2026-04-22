# backend/services/embedding.py

from sentence_transformers import SentenceTransformer
from backend.core.config import settings
from loguru import logger


# Model bir kez yüklenir, her çağrıda tekrar yüklenmez
_model = None

def get_embedding_model() -> SentenceTransformer:
    """Singleton pattern — model sadece bir kez yüklenir."""
    global _model
    if _model is None:
        logger.info(f"Embedding modeli yükleniyor: {settings.embedding_model}")
        _model = SentenceTransformer(settings.embedding_model)
        logger.info("Model yüklendi.")
    return _model


def embed_chunks(chunks: list[dict]) -> list[dict]:
    """
    Her chunk'a embedding ekler.

    Input:  [{"text": "...", "source": "...", "page": 1, "chunk_index": 0}]
    Output: [{"text": "...", "source": "...", "page": 1, "chunk_index": 0, "embedding": [...]}]
    """
    model = get_embedding_model()

    texts = [chunk["text"] for chunk in chunks]

    logger.info(f"{len(texts)} chunk için embedding oluşturuluyor...")
    embeddings = model.encode(texts, show_progress_bar=True)

    for i, chunk in enumerate(chunks):
        chunk["embedding"] = embeddings[i].tolist()  # numpy → list

    logger.info("Embedding tamamlandı.")
    return chunks


def embed_query(query: str) -> list[float]:
    """
    Kullanıcı sorusunu embedding'e çevirir.
    Retrieval sırasında kullanılır.
    """
    model = get_embedding_model()
    embedding = model.encode(query)
    return embedding.tolist()