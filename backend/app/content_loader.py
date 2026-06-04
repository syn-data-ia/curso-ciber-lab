"""Carga de contenido de módulos.

Los módulos viven como markdown (igual que los que ya diseñamos: A1, F-IA1...).
En la Fase 1 se sirven desde el sistema de archivos; en producción el contenido
generado por idioma se cachearía en Spaces (fichero 10, capacidad multiidioma).

Este módulo también extrae la rúbrica embebida, que la evaluación necesita.
"""
from __future__ import annotations  # permite list[dict]/dict | None en Python 3.8

from pathlib import Path
from typing import List, Optional, Dict

CONTENT_DIR = Path(__file__).parent.parent / "content"


def list_modules() -> List[Dict]:
    """Devuelve los módulos disponibles (id + título) leyendo los .md de content/."""
    modules = []
    for md in sorted(CONTENT_DIR.glob("*.md")):
        module_id = md.stem  # p. ej. "A1"
        title = _extract_title(md.read_text(encoding="utf-8"))
        modules.append({"id": module_id, "title": title})
    return modules


def get_module(module_id: str) -> Optional[Dict]:
    """Devuelve el contenido completo de un módulo por su id."""
    md_path = CONTENT_DIR / f"{module_id}.md"
    if not md_path.exists():
        return None
    text = md_path.read_text(encoding="utf-8")
    return {
        "id": module_id,
        "title": _extract_title(text),
        "markdown": text,
        "rubric": _extract_rubric(text),
    }


def _extract_title(text: str) -> str:
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return "(sin título)"


def _extract_rubric(text: str) -> str:
    """Extrae la sección de rúbrica para pasarla al evaluador.

    Busca el bloque que empieza por la cabecera de rúbrica. Si no la encuentra,
    devuelve cadena vacía y el evaluador usará criterios genéricos.
    """
    lower = text.lower()
    marker = "rúbrica"
    idx = lower.find(marker)
    if idx == -1:
        return ""
    # Desde la cabecera de rúbrica hasta el siguiente separador fuerte o el final.
    rest = text[idx:]
    end = rest.find("\n---\n")
    return rest[:end] if end != -1 else rest
