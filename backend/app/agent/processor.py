"""Roteamento de e-mails: classifica e age conforme a categoria.

- simples  -> responde automaticamente via Gmail (com a resposta_sugerida)
- urgente  -> envia alerta no Telegram
- complexo -> fila de revisão humana
- ignorar  -> spam/propaganda, nenhuma ação

Idempotência: TODO e-mail processado é registrado no banco pelo gmail_id. Antes de
agir, checa-se se o gmail_id já existe — se sim, o e-mail é pulado (evita auto-reply
e alertas duplicados). Após processar, o e-mail é marcado como lido no Gmail.
"""

from email.utils import parseaddr

from app.agent.classifier import classify_email
from app.db import crud
from app.services import gmail_service, telegram_service

# Ações cujo e-mail ainda precisa de atenção humana -> status "pending" no banco.
_PENDING_ACTIONS = {"saved_for_review", "telegram_alert"}


def process_email(email_id: str, dry_run: bool = False) -> dict:
    """Processa um e-mail: busca, classifica e executa a ação correspondente.

    Se `dry_run=True`, apenas planeja a ação (sem enviar e-mail/Telegram, sem
    gravar no banco e sem marcar como lido) — útil para inspecionar com segurança.
    """
    detail = gmail_service.get_email_detail(email_id)
    gmail_id = detail["id"]

    # Idempotência: se já processamos esse e-mail, pula (e tira do "não lido").
    if not dry_run and crud.email_exists(gmail_id):
        gmail_service.mark_as_read(gmail_id)
        return {
            "email_id": email_id,
            "from": detail["from"],
            "subject": detail["subject"],
            "categoria": None,
            "dry_run": dry_run,
            "classification": None,
            "action": {"type": "skipped", "reason": "já processado anteriormente"},
        }

    classification = classify_email(
        sender=detail["from"],
        subject=detail["subject"],
        body=detail["body"],
    )
    categoria = classification["categoria"]

    if categoria == "simples":
        action = _handle_simples(detail, classification, dry_run)
    elif categoria == "urgente":
        action = _handle_urgente(detail, classification, dry_run)
    elif categoria == "ignorar":
        action = _handle_ignorar(detail, classification, dry_run)
    else:  # complexo (e qualquer fallback)
        action = _handle_complexo(detail, classification, dry_run)

    if not dry_run:
        # Registra o e-mail processado (todas as categorias) para idempotência.
        status = "pending" if action["type"] in _PENDING_ACTIONS else "done"
        saved = crud.save_email(detail, classification, status=status)
        action["db_id"] = saved["id"]
        action["status"] = status
        # Marca como lido para sair da fila de não lidos.
        gmail_service.mark_as_read(gmail_id)

    return {
        "email_id": email_id,
        "from": detail["from"],
        "subject": detail["subject"],
        "categoria": categoria,
        "dry_run": dry_run,
        "classification": classification,
        "action": action,
    }


def _handle_simples(detail: dict, classification: dict, dry_run: bool) -> dict:
    """Responde automaticamente o remetente com a resposta sugerida."""
    reply = (classification.get("resposta_sugerida") or "").strip()
    if not reply:
        # Sem resposta sugerida: não envia e-mail vazio; cai para revisão humana.
        return _handle_complexo(
            detail, classification, dry_run, reason="categoria simples sem resposta_sugerida"
        )

    _name, to_addr = parseaddr(detail["from"])
    subject = detail["subject"] or "(sem assunto)"
    if not subject.lower().startswith("re:"):
        subject = f"Re: {subject}"

    if dry_run:
        return {
            "type": "auto_reply",
            "planned": True,
            "to": to_addr,
            "subject": subject,
            "reply_preview": reply[:160],
        }

    result = gmail_service.send_email(to=to_addr, subject=subject, body=reply)
    return {
        "type": "auto_reply",
        "to": to_addr,
        "subject": subject,
        "gmail_message_id": result.get("id"),
    }


def _handle_urgente(detail: dict, classification: dict, dry_run: bool) -> dict:
    """Dispara um alerta no Telegram."""
    if dry_run:
        return {
            "type": "telegram_alert",
            "planned": True,
            "urgencia": classification["urgencia"],
        }

    result = telegram_service.send_alert(
        resumo=classification["resumo"],
        remetente=detail["from"],
        assunto=detail["subject"],
        urgencia=classification["urgencia"],
    )
    return {
        "type": "telegram_alert",
        "telegram_message_id": result.get("message_id"),
    }


def _handle_ignorar(detail: dict, classification: dict, dry_run: bool) -> dict:
    """Spam/propaganda: nenhuma ação (não responde, não alerta)."""
    return {
        "type": "ignored",
        "intencao": classification.get("intencao"),
    }


def _handle_complexo(
    detail: dict, classification: dict, dry_run: bool, reason: str | None = None
) -> dict:
    """Encaminha para a fila de revisão humana (a gravação ocorre em process_email)."""
    action = {"type": "saved_for_review"}
    if reason:
        action["reason"] = reason
    return action
