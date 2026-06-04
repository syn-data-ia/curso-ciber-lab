"""Cliente de IA: tutor contextual y evaluación de artefactos de texto.

Encapsula las llamadas a la API de IA. Las llamadas SIEMPRE salen del backend,
nunca del navegador, para no exponer la clave (buena práctica de seguridad y,
de hecho, justo lo que enseña el módulo A1 sobre no exponer credenciales).

Si no hay clave configurada (entorno de desarrollo), devuelve respuestas simuladas
para que la app sea ejecutable sin coste de inferencia.
"""
import json
import httpx

from .config import get_settings

settings = get_settings()


async def _call_ai(system: str, user: str, max_tokens: int = 1024) -> str:
    if not settings.ai_api_key:
        # Modo desarrollo sin clave: respuesta simulada determinista.
        return "[modo desarrollo sin clave de IA] " + user[:120]

    headers = {
        "Content-Type": "application/json",
        "x-api-key": settings.ai_api_key,
        "anthropic-version": "2023-06-01",
    }
    payload = {
        "model": settings.ai_model,
        "max_tokens": max_tokens,
        "system": system,
        "messages": [{"role": "user", "content": user}],
    }
    async with httpx.AsyncClient(timeout=60) as client:
        resp = await client.post(settings.ai_api_url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
        # Concatena los bloques de texto de la respuesta.
        return "".join(
            block.get("text", "")
            for block in data.get("content", [])
            if block.get("type") == "text"
        )


# Reglas comunes del tutor: da pistas graduadas, NUNCA la solución directa
# (coherente con el diseño del tutor IA del documento maestro).
TUTOR_SYSTEM = (
    "Eres un tutor de ciberseguridad. Ayudas al alumno a razonar con pistas "
    "graduadas. NUNCA das la solución completa de un lab; guías para que la "
    "encuentre. Respondes en el idioma del alumno, de forma breve y clara."
)


async def tutor_reply(question: str, module_context: str, language: str = "es") -> str:
    user = (
        f"Idioma del alumno: {language}\n"
        f"Contexto del módulo:\n{module_context[:4000]}\n\n"
        f"Pregunta del alumno: {question}"
    )
    return await _call_ai(TUTOR_SYSTEM, user)


EVAL_SYSTEM = (
    "Eres un evaluador de ciberseguridad. Evalúas el artefacto del alumno contra "
    "la rúbrica dada. Devuelves SOLO un objeto JSON con las claves: "
    '"score" (0-100), "feedback" (texto específico y accionable, no genérico). '
    "Sin preámbulos ni markdown, solo el JSON."
)


async def evaluate_artifact(
    artifact: str, rubric: str, language: str = "es"
) -> dict:
    user = (
        f"Idioma: {language}\n"
        f"Rúbrica:\n{rubric[:4000]}\n\n"
        f"Artefacto entregado por el alumno:\n{artifact[:4000]}\n\n"
        "Evalúa y responde solo con el JSON."
    )
    raw = await _call_ai(EVAL_SYSTEM, user)
    # Parseo robusto: limpia posibles vallas de código.
    cleaned = raw.replace("```json", "").replace("```", "").strip()
    try:
        result = json.loads(cleaned)
        return {
            "score": float(result.get("score", 0)),
            "feedback": str(result.get("feedback", "")),
        }
    except (json.JSONDecodeError, ValueError):
        # Si la IA no devolvió JSON válido (o estamos en modo desarrollo).
        return {"score": 0.0, "feedback": raw}
