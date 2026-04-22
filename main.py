# Test amaçlı — main.py veya test_rag.py içinde

from backend.services.document_loader import load_document
from backend.core.utils import clean_pages
from backend.services.text_splitter import split_into_chunks

pages = load_document("backend/data/uploads/HTTP-Notlar-1.pdf")
pages = clean_pages(pages)
chunks = split_into_chunks(pages)

# İlk 3 chunk'ı gör
for c in chunks[:3]:
    print(f"[{c['source']} | Sayfa {c['page']} | Chunk {c['chunk_index']}]")
    print(c['text'][:200])
    print("---")