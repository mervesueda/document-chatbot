# main.py

import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.services.document_loader import load_document
from backend.core.utils import clean_pages
from backend.services.text_splitter import split_into_chunks
from backend.services.embedding import embed_chunks, embed_query
from backend.services.vector_store import save_chunks, query_similar

# ── 1. Doküman yükle ──────────────────────────────────────
TEST_FILE = "backend/data/uploads/HTTP-Notlar-1.pdf"  # gerçek bir dosya koy
pages = load_document(TEST_FILE)

# ── 2. Temizle ────────────────────────────────────────────
pages = clean_pages(pages)

# ── 3. Chunk'la ───────────────────────────────────────────
chunks = split_into_chunks(pages)
print(f"Toplam chunk: {len(chunks)}")

# ── 4. Embedding ──────────────────────────────────────────
chunks = embed_chunks(chunks)

# ── 5. Vector DB'ye kaydet ────────────────────────────────
save_chunks(chunks)
print("Doküman işlendi ve kaydedildi!")

# ── Test: Soru sor ────────────────────────────────────────
soru = "Bu doküman ne hakkında?"
query_emb = embed_query(soru)
sonuclar = query_similar(query_emb, top_k=3)

print(f"\nSoru: {soru}\n")
for s in sonuclar:
    print(f"[{s['source']} | Sayfa {s['page']} | Skor: {s['score']}]")
    print(s['text'][:300])
    print("---")