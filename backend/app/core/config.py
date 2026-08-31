import os
import sys
from functools import lru_cache
from pathlib import Path
from pydantic import ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict

# Locate backend directory
BACKEND_DIR = Path(__file__).resolve().parent.parent.parent

# Resolve PROJECT_ROOT dynamically:
# If 'ml' directory is a child of BACKEND_DIR, we are inside the Docker layout (copied to /app).
# Otherwise, we are in local development and 'ml' is a sibling to 'backend'.
if (BACKEND_DIR / "ml").exists():
    PROJECT_ROOT = BACKEND_DIR
else:
    PROJECT_ROOT = BACKEND_DIR.parent


class Settings(BaseSettings):
    app_name: str = 'ParkSense AI'
    environment: str = 'development'
    api_v1_prefix: str = '/api/v1'

    # Required settings (no defaults, forces validation and fails fast if missing)
    database_url: str
    jwt_secret_key: str
    access_token_expire_minutes: int

    # Optional settings with sensible defaults
    jwt_algorithm: str = 'HS256'

    # ML Model configuration paths (dynamically set based on PROJECT_ROOT)
    model_path: str = str(PROJECT_ROOT / 'ml' / 'saved_models' / 'best_model.pkl')
    preprocessor_path: str = str(PROJECT_ROOT / 'ml' / 'preprocessing' / 'preprocessor.pkl')
    metadata_path: str = str(PROJECT_ROOT / 'ml' / 'saved_models' / 'model_metadata.json')

    # External APIs & Real-time Integration
    google_maps_api_key: str | None = None
    openweathermap_api_key: str | None = None
    weather_cache_ttl: int = 300
    traffic_cache_ttl: int = 300

    # Pydantic Settings Configuration
    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """Load settings and perform fast-fail validation on required keys."""
    try:
        return Settings()
    except ValidationError as e:
        print("\n=== CONFIGURATION ERROR ===", file=sys.stderr)
        print("Required configuration variables are missing or invalid:\n", file=sys.stderr)
        for error in e.errors():
            field = ".".join(str(loc) for loc in error["loc"])
            print(f"  - {field}: {error['msg']}", file=sys.stderr)
        print("\nPlease check your system environment variables or the backend/.env file.", file=sys.stderr)
        print("===========================\n", file=sys.stderr)
        raise RuntimeError(
            "Application configuration validation failed. Please define all required settings."
        ) from e


settings = get_settings()