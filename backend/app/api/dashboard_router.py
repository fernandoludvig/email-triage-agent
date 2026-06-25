"""Endpoints do dashboard: métricas, listagem, fila de revisão e status do agente."""

from fastapi import APIRouter, HTTPException

from app.db import crud
from app.services import scheduler as scheduler_service

router = APIRouter(tags=["dashboard"])


@router.get("/stats")
def stats():
    """Contagens para os cards de métricas."""
    return crud.get_stats()


@router.get("/emails")
def list_emails(categoria: str | None = None):
    """Lista os e-mails processados, com filtro opcional por categoria."""
    return {"emails": crud.list_processed(categoria=categoria)}


@router.get("/review")
def review_queue():
    """Lista os e-mails aguardando revisão humana (status pending)."""
    return {"emails": crud.list_pending()}


@router.patch("/review/{email_id}")
def resolve_review(email_id: int):
    """Marca um e-mail da fila como resolvido (status done)."""
    updated = crud.mark_resolved(email_id)
    if not updated:
        raise HTTPException(status_code=404, detail="E-mail não encontrado")
    return updated


@router.get("/agent/status")
def agent_status():
    """Status do agente: ativo, último processamento e total processado hoje."""
    last = scheduler_service.get_last_run()
    return {
        "active": scheduler_service.is_active(),
        "last_run": last.isoformat() if last else None,
        "emails_processed_today": crud.count_today(),
    }
