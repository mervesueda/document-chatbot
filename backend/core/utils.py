# backend/core/utils.py

import re
from loguru import logger


def clean_text(text: str) -> str:
    """
    Ham metni temizler.
    document_loader'dan gelen text buradan geçer.
    """

    # 1. Windows satır sonlarını normalize et (\r\n → \n)
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # 2. 3+ newline'ı 2'ye indir (paragraf aralarını koru)
    text = re.sub(r"\n{3,}", "\n\n", text)

    # 3. Satır içi fazla boşlukları tek boşluğa indir
    text = re.sub(r"[ \t]+", " ", text)

    # 4. Her satırın başındaki ve sonundaki boşlukları sil
    lines = [line.strip() for line in text.split("\n")]

    # 5. Tamamen boş satırları filtrele (ama paragraf arası boşlukları koru)
    cleaned_lines = []
    prev_empty = False
    for line in lines:
        if line == "":
            if not prev_empty:
                cleaned_lines.append("")
            prev_empty = True
        else:
            cleaned_lines.append(line)
            prev_empty = False

    text = "\n".join(cleaned_lines).strip()

    return text


def clean_pages(pages: list[dict]) -> list[dict]:
    """
    load_document()'dan gelen sayfa listesini temizler.
    Her dict'in "text" alanını clean_text()'ten geçirir.

    Kullanım:
        pages = load_document("rapor.pdf")
        pages = clean_pages(pages)
    """
    cleaned = []
    for page in pages:
        cleaned_text = clean_text(page["text"])
        if cleaned_text:  # Temizlendikten sonra boş kaldıysa atla
            cleaned.append({
                **page,           # source ve page bilgisini koru
                "text": cleaned_text
            })

    logger.info(f"Temizleme tamamlandı: {len(pages)} → {len(cleaned)} sayfa")
    return cleaned