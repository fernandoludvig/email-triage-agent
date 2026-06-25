"""Endpoints FastAPI para o agente de classificação de e-mails."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.agent.classifier import classify_email
from app.agent.processor import process_email
from app.services import gmail_service

router = APIRouter(tags=["agent"])


class ClassifyRequest(BaseModel):
    email_id: str


class ProcessRequest(BaseModel):
    email_id: str


@router.post("/agent/classify")
def agent_classify(payload: ClassifyRequest):
    """Busca o e-mail pelo ID, classifica via LLM e retorna a triagem."""
    try:
        detail = gmail_service.get_email_detail(payload.email_id)
    except RuntimeError as exc:
        raise HTTPException(status_code=401, detail=str(exc))
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=404, detail=f"E-mail não encontrado: {exc}")

    classification = classify_email(
        sender=detail["from"],
        subject=detail["subject"],
        body=detail["body"],
    )
    return {
        "email_id": payload.email_id,
        "from": detail["from"],
        "subject": detail["subject"],
        "classification": classification,
    }


@router.post("/agent/process")
def agent_process(payload: ProcessRequest):
    """Busca o e-mail, classifica e age conforme a categoria (responde/alerta/salva)."""
    try:
        return process_email(payload.email_id)
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
