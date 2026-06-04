"""Endpoint de evaluación: evalúa el artefacto del alumno contra la rúbrica del módulo.

Fase 1: evalúa artefactos de texto (p. ej. la explicación a dirección del Bloque 5).
La evaluación de labs con checks deterministas llega en la Fase 2 (fichero 06).
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from ..content_loader import get_module
from ..ai_client import evaluate_artifact
from ..database import get_db, Submission, User

router = APIRouter(prefix="/api/evaluate", tags=["evaluate"])


class EvalRequest(BaseModel):
    user_email: str
    module_id: str
    artifact: str
    language: str = "es"


@router.post("")
async def evaluate(payload: EvalRequest, db: AsyncSession = Depends(get_db)):
    module = get_module(payload.module_id)
    if module is None:
        raise HTTPException(status_code=404, detail="Módulo no encontrado")

    result = await evaluate_artifact(
        artifact=payload.artifact,
        rubric=module["rubric"],
        language=payload.language,
    )

    # Busca o crea el usuario (alta mínima; auth real llega en fase posterior).
    res = await db.execute(select(User).where(User.email == payload.user_email))
    user = res.scalar_one_or_none()
    if user is None:
        user = User(email=payload.user_email, language=payload.language)
        db.add(user)
        await db.flush()

    submission = Submission(
        user_id=user.id,
        module_id=payload.module_id,
        artifact=payload.artifact,
        score=result["score"],
        feedback=result["feedback"],
    )
    db.add(submission)
    await db.commit()

    return {
        "score": result["score"],
        "feedback": result["feedback"],
        "submission_id": submission.id,
    }
