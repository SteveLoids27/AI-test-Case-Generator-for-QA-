from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=_repo_root() / ".env", extra="ignore")

    llm_provider: str = "groq"
    openai_api_key: str = ""
    groq_api_key: str = ""
    groq_base_url: str = "https://api.groq.com/openai/v1"
    vision_model: str = "meta-llama/llama-4-scout-17b-16e-instruct"
    text_model: str = "meta-llama/llama-4-scout-17b-16e-instruct"
    upload_dir: str = "uploads/"
    export_dir: str = "exports/"
    allowed_origins: str = "http://localhost:3000"

    @property
    def upload_path(self) -> Path:
        p = Path(self.upload_dir)
        if p.is_absolute():
            return p
        return _repo_root() / p

    @property
    def export_path(self) -> Path:
        p = Path(self.export_dir)
        if p.is_absolute():
            return p
        return _repo_root() / p


settings = Settings()
