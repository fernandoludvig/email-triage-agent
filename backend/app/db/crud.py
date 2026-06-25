"""Operações de banco para a fila de revisão de e-mails."""

from datetime import datetime, timezone

from sqlalchemy import func

from app.db.database import get_session, init_db
from app.models.email_model import Email


def email_exists(gmail_id: str) -> bool:
    """Indica se um e-mail (pelo gmail_id) já foi processado/registrado."""
    if not gmail_id:
        return False
    init_db()  # garante que a tabela existe (idempotente)
    session = get_session()
    try:
        return (
            session.query(Email.id).filter(Email.gmail_id == gmail_id).first() is not None
        )
    finally:
        session.close()


def save_email(email_data: dict, classification: dict, status: str = "pending") -> dict:
    """Registra um e-mail processado (com sua classificação) no banco.

    `email_data` é o retorno de gmail_service.get_email_detail().
    `classification` é o retorno de classifier.classify_email().
    `status`: "pending" (precisa de ação humana) ou "done" (já tratado).
    Retorna o registro salvo como dict.
    """
    init_db()  # garante que a tabela existe (idempotente)

    session = get_session()
    try:
        email = Email(
            gmail_id=email_data.get("id"),
            remetente=email_data.get("from", ""),
            assunto=email_data.get("subject", ""),
            resumo=classification.get("resumo", ""),
            categoria=classification.get("categoria", ""),
            urgencia=classification.get("urgencia"),
            intencao=classification.get("intencao", ""),
            resposta_sugerida=classification.get("resposta_sugerida"),
            status=status,
        )
        session.add(email)
        session.commit()
        session.refresh(email)
        return email.to_dict()
    finally:
        session.close()


def list_processed(categoria: str | None = None, limit: int = 200) -> list[dict]:
    """Lista os e-mails processados (mais recentes primeiro), com filtro opcional."""
    init_db()
    session = get_session()
    try:
        q = session.query(Email)
        if categoria:
            q = q.filter(Email.categoria == categoria)
        rows = q.order_by(Email.created_at.desc()).limit(limit).all()
        return [e.to_dict() for e in rows]
    finally:
        session.close()


def list_pending() -> list[dict]:
    """Lista os e-mails na fila de revisão (status pending)."""
    init_db()
    session = get_session()
    try:
        rows = (
            session.query(Email)
            .filter(Email.status == "pending")
            .order_by(Email.created_at.desc())
            .all()
        )
        return [e.to_dict() for e in rows]
    finally:
        session.close()


def mark_resolved(email_id: int) -> dict | None:
    """Marca um e-mail da fila como resolvido (status done). Retorna None se não existir."""
    init_db()
    session = get_session()
    try:
        email = session.query(Email).filter(Email.id == email_id).first()
        if not email:
            return None
        email.status = "done"
        session.commit()
        session.refresh(email)
        return email.to_dict()
    finally:
        session.close()


def get_stats() -> dict:
    """Contagens para os cards de métricas do dashboard."""
    init_db()
    session = get_session()
    try:
        def count(*filters):
            q = session.query(func.count(Email.id))
            for f in filters:
                q = q.filter(f)
            return q.scalar() or 0

        return {
            "total": count(),
            "respondidos": count(Email.categoria == "simples"),
            "aguardando_revisao": count(Email.status == "pending"),
            "ignorados": count(Email.categoria == "ignorar"),
        }
    finally:
        session.close()


def count_today() -> int:
    """Quantidade de e-mails processados hoje (UTC)."""
    init_db()
    session = get_session()
    try:
        start = datetime.now(timezone.utc).replace(
            tzinfo=None, hour=0, minute=0, second=0, microsecond=0
        )
        return (
            session.query(func.count(Email.id))
            .filter(Email.created_at >= start)
            .scalar()
            or 0
        )
    finally:
        session.close()
