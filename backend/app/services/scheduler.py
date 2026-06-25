"""Scheduler de polling: processa e-mails não lidos a cada 5 minutos."""

import logging
import time
from datetime import datetime, timezone

from apscheduler.schedulers.background import BackgroundScheduler

from app.agent.processor import process_email
from app.services import gmail_service

logger = logging.getLogger("email_agent.scheduler")

POLL_INTERVAL_MINUTES = 5
MAX_EMAILS_PER_RUN = 10
# Só processa e-mails recebidos na última 1 hora (evita varrer o histórico antigo).
RECENT_WINDOW_SECONDS = 3600

scheduler = BackgroundScheduler(timezone="UTC")

# Timestamp do último ciclo de polling (para o endpoint /agent/status).
_last_run_at: datetime | None = None


def get_last_run() -> datetime | None:
    return _last_run_at


def is_active() -> bool:
    return scheduler.running


def poll_inbox() -> None:
    """Busca os e-mails não lidos recentes e processa cada um (idempotente)."""
    global _last_run_at
    _last_run_at = datetime.now(timezone.utc)
    after_ts = int(time.time()) - RECENT_WINDOW_SECONDS
    try:
        unread = gmail_service.get_unread_emails(
            max_results=MAX_EMAILS_PER_RUN, query=f"after:{after_ts}"
        )
    except Exception as exc:  # noqa: BLE001
        logger.error("Falha ao buscar e-mails não lidos: %s", exc)
        return

    if not unread:
        logger.info("Polling: nenhum e-mail não lido.")
        return

    logger.info("Polling: %d e-mail(s) não lido(s) para processar.", len(unread))
    for summary in unread:
        try:
            result = process_email(summary["id"])
            action = result["action"]["type"]
            logger.info(
                "Processado %s | categoria=%s | acao=%s",
                summary["id"],
                result.get("categoria"),
                action,
            )
        except Exception as exc:  # noqa: BLE001
            logger.error("Erro ao processar e-mail %s: %s", summary["id"], exc)


def start_scheduler() -> None:
    """Inicia o job de polling (a cada POLL_INTERVAL_MINUTES minutos)."""
    if scheduler.running:
        return
    scheduler.add_job(
        poll_inbox,
        trigger="interval",
        minutes=POLL_INTERVAL_MINUTES,
        id="poll_inbox",
        replace_existing=True,
        max_instances=1,                       # não sobrepõe execuções
        coalesce=True,                         # se atrasar, roda uma vez só
        next_run_time=datetime.now(timezone.utc),  # roda um ciclo já no startup
    )
    scheduler.start()
    logger.info("Scheduler iniciado: polling a cada %d min.", POLL_INTERVAL_MINUTES)


def shutdown_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("Scheduler encerrado.")
