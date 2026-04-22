# backend/services/document_loader.py

import fitz                      # PyMuPDF → PDF okumak için
import mammoth                   # .doc okumak için
import chardet                   # .txt encoding tespiti için
from docx import Document        # .docx okumak için
from pathlib import Path
from loguru import logger


# ─────────────────────────────────────────
# PDF OKUYUCU
# ─────────────────────────────────────────
def load_pdf(filepath: str) -> list[dict]:
    """
    PDF dosyasını sayfa sayfa okur.
    Her sayfa için {"text": ..., "source": ..., "page": ...} döndürür.
    """
    results = []
    doc = fitz.open(filepath)                        # PDF'i aç

    for page_num in range(len(doc)):                 # Her sayfayı gez
        page = doc[page_num]
        text = page.get_text()                       # Sayfadaki metni al

        if text.strip():                             # Boş sayfalari atla
            results.append({
                "text": text,
                "source": Path(filepath).name,       # "rapor.pdf"
                "page": page_num + 1                 # 0'dan değil 1'den başlat
            })

    doc.close()
    logger.info(f"PDF yüklendi: {Path(filepath).name} → {len(results)} sayfa")
    return results


# ─────────────────────────────────────────
# DOCX OKUYUCU
# ─────────────────────────────────────────
def load_docx(filepath: str) -> list[dict]:
    """
    .docx dosyasını paragraf paragraf okur.
    DOCX'te sayfa kavramı olmadığı için paragraf index'i kullanırız.
    """
    results = []
    doc = Document(filepath)                         # DOCX'i aç
    
    full_text = []
    for para in doc.paragraphs:                      # Her paragrafı gez
        if para.text.strip():                        # Boş paragrafları atla
            full_text.append(para.text)

    # Tüm paragrafları tek bir "sayfa" gibi döndür
    if full_text:
        results.append({
            "text": "\n".join(full_text),
            "source": Path(filepath).name,
            "page": 1
        })

    logger.info(f"DOCX yüklendi: {Path(filepath).name} → {len(full_text)} paragraf")
    return results


# ─────────────────────────────────────────
# DOC OKUYUCU (.doc → eski Word formatı)
# ─────────────────────────────────────────
def load_doc(filepath: str) -> list[dict]:
    """
    Eski .doc formatını mammoth ile okur.
    mammoth önce HTML'e çevirir, biz sadece düz metni alırız.
    """
    results = []

    with open(filepath, "rb") as f:                  # Binary modda aç
        result = mammoth.extract_raw_text(f)         # Düz metni çıkar
        text = result.value

    if text.strip():
        results.append({
            "text": text,
            "source": Path(filepath).name,
            "page": 1
        })

    logger.info(f"DOC yüklendi: {Path(filepath).name}")
    return results


# ─────────────────────────────────────────
# TXT OKUYUCU
# ─────────────────────────────────────────
def load_txt(filepath: str) -> list[dict]:
    """
    .txt dosyasını okur.
    chardet ile encoding'i otomatik tespit eder (UTF-8, latin-1 vb.)
    """
    results = []

    with open(filepath, "rb") as f:                  # Önce binary oku
        raw = f.read()
        encoding = chardet.detect(raw)["encoding"]   # Encoding'i tespit et
        text = raw.decode(encoding or "utf-8")       # Doğru encoding ile çöz

    if text.strip():
        results.append({
            "text": text,
            "source": Path(filepath).name,
            "page": 1
        })

    logger.info(f"TXT yüklendi: {Path(filepath).name} → encoding: {encoding}")
    return results


# ─────────────────────────────────────────
# ANA FONKSİYON — Tek giriş noktası
# ─────────────────────────────────────────
def load_document(filepath: str) -> list[dict]:
    """
    Dosya uzantısına göre doğru okuyucuyu seçer ve çalıştırır.
    Dışarıdan sadece bu fonksiyon çağrılır.

    Kullanım:
        pages = load_document("belgeler/rapor.pdf")
    """
    ext = Path(filepath).suffix.lower()              # ".pdf", ".docx" vb.

    if ext == ".pdf":
        return load_pdf(filepath)
    elif ext == ".docx":
        return load_docx(filepath)
    elif ext == ".doc":
        return load_doc(filepath)
    elif ext == ".txt":
        return load_txt(filepath)
    else:
        raise ValueError(f"Desteklenmeyen format: {ext}")