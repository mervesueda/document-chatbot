# backend/services/vector_store.py

import chromadb
from chromadb.config import Settings as ChromaSettings
from backend.core.config import settings
from loguru import logger


# ChromaDB client — singleton
_client = None
_collection = None


def get_collection():
    """ChromaDB collection'ını döndürür, yoksa oluşturur."""
    global _client, _collection

    if _collection is None:
        _client = chromadb.PersistentClient(
            path=str(settings.chroma_path)
        )
        _collection = _client.get_or_create_collection(
            name=settings.chroma_collection_name,
            metadata={"hnsw:space": "cosine"}  # Cosine similarity kullan
        )
        logger.info(f"ChromaDB collection hazır: '{settings.chroma_collection_name}'")

    return _collection


def save_chunks(chunks: list[dict]) -> None:
    """
    Embedding'li chunk'ları ChromaDB'ye kaydeder.

    Her chunk için:
    - id: benzersiz tanımlayıcı
    - embedding: vektör
    - document: ham metin
    - metadata: source, page, chunk_index
    """
    collection = get_collection()

    ids = []
    embeddings = []
    documents = []
    metadatas = []

    for i, chunk in enumerate(chunks):
        # Benzersiz ID: kaynak dosya + sayfa + chunk sırası
        chunk_id = f"{chunk['source']}_p{chunk['page']}_c{chunk['chunk_index']}"

        ids.append(chunk_id)
        embeddings.append(chunk["embedding"])
        documents.append(chunk["text"])
        metadatas.append({
            "source": chunk["source"],
            "page": chunk["page"],
            "chunk_index": chunk["chunk_index"]
        })

    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=documents,
        metadatas=metadatas
    )

    logger.info(f"{len(chunks)} chunk ChromaDB'ye kaydedildi.")


def query_similar(query_embedding: list[float], top_k: int = 5) -> list[dict]:
    """
    Soruya en benzer chunk'ları getirir.

    Returns:
        [{"text": "...", "source": "...", "page": 1, "score": 0.92}, ...]
    """
    collection = get_collection()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=["documents", "metadatas", "distances"]
    )

    hits = []
    for i in range(len(results["documents"][0])):
        hits.append({
            "text": results["documents"][0][i],
            "source": results["metadatas"][0][i]["source"],
            "page": results["metadatas"][0][i]["page"],
            "score": round(1 - results["distances"][0][i], 4)  # distance → similarity
        })

    return hits


def clear_collection() -> None:
    """Tüm collection'ı sıfırlar. Test için kullanışlı."""
    collection = get_collection()
    collection.delete(where={"source": {"$ne": ""}})
    logger.warning("Collection temizlendi.")