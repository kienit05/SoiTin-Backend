from functools import lru_cache
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Cấu hình đọc từ biến môi trường hoặc file .env."""

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[2] / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "SoiTin"
    app_version: str = "0.1.0"
    app_env: str = "development"
    app_mode: str = "scaffold"

    cors_origins: str = (
        "http://127.0.0.1:3000,http://localhost:3000,"
        "http://127.0.0.1:5500,http://localhost:5500"
    )

    max_input_length: int = 2000
    max_claim_length: int = 500

    # Các cấu hình cho giai đoạn tiếp theo (G3–G7)
    database_url: str | None = None
    embedding_model: str = "intfloat/multilingual-e5-small"
    embedding_dim: int = 384
    top_k_fts: int = 20
    top_k_vector: int = 20
    rrf_k: int = 60

    @field_validator("max_input_length", "max_claim_length", "embedding_dim", "rrf_k")
    @classmethod
    def must_be_positive(cls, value: int) -> int:
        if value <= 0:
            raise ValueError("Giá trị cấu hình phải lớn hơn 0.")
        return value

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    """Trả về instance cấu hình dùng chung (có cache)."""
    return Settings()
