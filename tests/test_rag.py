from backend.services.document_loader import load_document

pages = load_document('backend/data/uploads/HTTP-Notlar-1.pdf')

print(f'Toplam sayfa: {len(pages)}')
if pages:
    print(f'Onizleme: {pages[0]["text"][:200]}')
else:
    print("HATA: Dosya boş veya okunamadı")
