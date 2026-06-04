"""Punto de entrada del BACKEND (API pura).

Arquitectura full-stack: este servicio FastAPI expone solo la API (/api/*).
El frontend Next.js sirve la interfaz y delega aquí toda la lógica (contenido,
tutor IA, evaluación, base de datos). No sirve estáticos.
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import init_db
from .routers import modules, tutor, evaluate


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(title="Ciberseguridad API", version="0.1", lifespan=lifespan)

# CORS: en local permite que el frontend (otro puerto/origen) llame directo si hace falta.
# En producción, el frontend hace de proxy y same-origin, así que esto es una red de seguridad.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(modules.router)
app.include_router(tutor.router)
app.include_router(evaluate.router)


@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "backend"}
