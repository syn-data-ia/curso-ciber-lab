"""Capa de base de datos (SQLAlchemy async).

Modelos mínimos para la Fase 1: usuarios, y entregas de artefactos (las respuestas
del alumno que se evalúan). Suficiente para un MVP desplegable; el reporting y la
multi-tenancy (fichero 11) se añaden en fases posteriores.
"""
from __future__ import annotations  # permite list[...]/X | None en Python 3.8

from datetime import datetime
from typing import List
from sqlalchemy import String, DateTime, Text, Float, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from .config import get_settings

settings = get_settings()

# App Platform entrega DATABASE_URL en formato postgresql://; lo normalizamos a async.
_url = settings.database_url
if _url.startswith("postgresql://"):
    _url = _url.replace("postgresql://", "postgresql+asyncpg://", 1)

engine = create_async_engine(_url, echo=False, pool_pre_ping=True)
SessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    display_name: Mapped[str] = mapped_column(String(255), default="")
    language: Mapped[str] = mapped_column(String(8), default="es")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    submissions: Mapped[List["Submission"]] = relationship(back_populates="user")


class Submission(Base):
    """Una entrega del alumno para un módulo: el artefacto que se evalúa.

    En la Fase 1 evaluamos artefactos de texto (p. ej. la explicación a dirección
    del Bloque 5 de A1). La evaluación de labs llega con la Fase 2 (fichero 06).
    """
    __tablename__ = "submissions"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    module_id: Mapped[str] = mapped_column(String(32), index=True)
    artifact: Mapped[str] = mapped_column(Text)            # lo que entrega el alumno
    score: Mapped[float] = mapped_column(Float, default=0.0)
    feedback: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user: Mapped["User"] = relationship(back_populates="submissions")


async def init_db() -> None:
    """Crea las tablas al arrancar. Para producción real se usaría Alembic (migraciones)."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_db() -> AsyncSession:
    async with SessionLocal() as session:
        yield session
