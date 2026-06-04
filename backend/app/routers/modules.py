"""Endpoints de módulos: listar el catálogo y servir el contenido de uno."""
from fastapi import APIRouter, HTTPException

from ..content_loader import list_modules, get_module

router = APIRouter(prefix="/api/modules", tags=["modules"])


@router.get("")
async def get_modules():
    """Lista los módulos disponibles (catálogo)."""
    return {"modules": list_modules()}


@router.get("/{module_id}")
async def read_module(module_id: str):
    """Devuelve el contenido completo de un módulo."""
    module = get_module(module_id)
    if module is None:
        raise HTTPException(status_code=404, detail="Módulo no encontrado")
    return module
