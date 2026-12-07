"""Configuration for raw data ingestion and profiling."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class IngestSettings(BaseSettings):
    """Settings loaded from environment variables or .env file."""

    raw_data_dir: Path = Path("data/raw")
    duckdb_path: Path = Path("warehouse/olist.duckdb")
    raw_schema: str = "raw"
    profile_output_path: Path = Path("docs/data_profile.md")

    model_config = SettingsConfigDict(
        env_prefix="OLIST_",
        env_file=".env",
        extra="ignore",
    )

    def resolve(self, path: Path) -> Path:
        """Resolve a relative path against the project root."""
        return path if path.is_absolute() else PROJECT_ROOT / path

