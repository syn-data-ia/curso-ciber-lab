"""Configuración de la aplicación.

Lee todo de variables de entorno para encajar con App Platform de DigitalOcean,
donde los secretos (DB, clave de IA) se inyectan como env vars y nunca van en el código.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Base de datos (App Platform inyecta DATABASE_URL al vincular el cluster de PostgreSQL)
    database_url: str = "sqlite+aiosqlite:///./local.db"  # fallback local para desarrollo

    # API de IA (tutor y evaluación). En producción se inyecta como secreto.
    ai_api_key: str = ""
    ai_api_url: str = "https://api.anthropic.com/v1/messages"
    ai_model: str = "claude-sonnet-4-20250514"

    # Idioma por defecto del contenido (encaja con la capacidad multiidioma, fichero 10)
    default_language: str = "es"

    # Entorno
    environment: str = "development"

    class Config:
        env_file = ".env"


@lru_cache
def get_settings() -> Settings:
    return Settings()
