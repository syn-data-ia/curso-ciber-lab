"""Endpoint del tutor IA: responde dudas del alumno en contexto de un módulo."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..content_loader import get_module
from ..ai_client import tutor_reply

router = APIRouter(prefix="/api/tutor", tags=["tutor"])


class TutorQuestion(BaseModel):
    module_id: str
    question: str
    language: str = "es"


@router.post("")
async def ask_tutor(payload: TutorQuestion):
    module = get_module(payload.module_id)
    if module is None:
        raise HTTPException(status_code=404, detail="Módulo no encontrado")
    answer = await tutor_reply(
        question=payload.question,
        module_context=module["markdown"],
        language=payload.language,
    )
    return {"answer": answer}
