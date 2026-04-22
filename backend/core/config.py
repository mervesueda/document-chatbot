# backend/core/config.py

from pydantic_settings import BaseSettings
from pydantic import Field
from pathlib import Path


class Settings(BaseSettings):
    """
    Tüm uygulama ayarları burada tanımlıdır.
    Değerler otomatik olarak .env dosyasından okunur.
    """

    # --- Groq API ---
    groq_api_key: str = Field(..., env="GROQ_API_KEY")

    # --- Uygulama ---
    app_env: str = Field("development", env="APP_ENV")
    app_host: str = Field("0.0.0.0", env="APP_HOST")
    app_port: int = Field(8000, env="APP_PORT")

    # --- Dosya Yükleme ---
    upload_dir: str = Field("backend/data/uploads", env="UPLOAD_DIR")
    max_file_size_mb: int = Field(50, env="MAX_FILE_SIZE_MB")
    allowed_extensions: str = Field("pdf,docx,doc,txt", env="ALLOWED_EXTENSIONS")

    # --- ChromaDB ---
    chroma_persist_dir: str = Field("backend/data/vectordb", env="CHROMA_PERSIST_DIR")
    chroma_collection_name: str = Field("documents", env="CHROMA_COLLECTION_NAME")

    # --- Chunking ---
    chunk_size: int = Field(700, env="CHUNK_SIZE")
    chunk_overlap: int = Field(100, env="CHUNK_OVERLAP")

    # --- Embedding ---
    embedding_model: str = Field("all-MiniLM-L6-v2", env="EMBEDDING_MODEL")

    # --- Groq Model ---
    groq_model_name: str = Field("llama3-8b-8192", env="GROQ_MODEL_NAME")

    # ----------------------------------------------------------------
    # Yardımcı property'ler
    # ----------------------------------------------------------------

    @property
    def allowed_extensions_list(self) -> list[str]:
        """'pdf,docx,doc,txt' → ['pdf', 'docx', 'doc', 'txt']"""
        return [ext.strip() for ext in self.allowed_extensions.split(",")]

    @property
    def max_file_size_bytes(self) -> int:
        """MB → Byte dönüşümü"""
        return self.max_file_size_mb * 1024 * 1024

    @property
    def upload_path(self) -> Path:
        """Upload klasörünü Path objesi olarak döndürür, yoksa oluşturur"""
        path = Path(self.upload_dir)
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def chroma_path(self) -> Path:
        """ChromaDB klasörünü Path objesi olarak döndürür, yoksa oluşturur"""
        path = Path(self.chroma_persist_dir)
        path.mkdir(parents=True, exist_ok=True)
        return path

    class Config:
        env_file = ".env"          # Root'taki .env dosyasını oku
        env_file_encoding = "utf-8"
        case_sensitive = False     # GROQ_API_KEY = groq_api_key eşleşir


# ----------------------------------------------------------------
# Singleton: tüm proje bu nesneyi import eder
# from backend.core.config import settings
# ----------------------------------------------------------------
settings = Settings()