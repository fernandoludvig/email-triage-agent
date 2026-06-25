"""Serviço de alertas via Telegram (para e-mails urgentes)."""

import asyncio

from telegram import Bot
from telegram.constants import ParseMode

from app.config import settings

# Caracteres que precisam ser escapados no MarkdownV2 do Telegram.
_MD_SPECIAL = r"_*[]()~`>#+-=|{}.!"


def _escape_md(text: str) -> str:
    """Escapa caracteres especiais para o MarkdownV2 do Telegram."""
    out = []
    for ch in str(text):
        if ch in _MD_SPECIAL:
            out.append("\\")
        out.append(ch)
    return "".join(out)


def _build_message(resumo: str, remetente: str, assunto: str, urgencia: int) -> str:
    return (
        f"🚨 *E\\-mail urgente* \\(urgência {urgencia}/5\\)\n\n"
        f"*Remetente:* {_escape_md(remetente)}\n"
        f"*Assunto:* {_escape_md(assunto)}\n"
        f"*Resumo:* {_escape_md(resumo)}"
    )


async def _send_async(text: str) -> int:
    bot = Bot(token=settings.telegram_bot_token)
    async with bot:
        message = await bot.send_message(
            chat_id=settings.telegram_chat_id,
            text=text,
            parse_mode=ParseMode.MARKDOWN_V2,
        )
    return message.message_id


def send_alert(resumo: str, remetente: str, assunto: str, urgencia: int) -> dict:
    """Envia um alerta de e-mail urgente para o chat do Telegram configurado.

    Retorna {"message_id": ...}. Lança RuntimeError se as credenciais não
    estiverem configuradas no .env.
    """
    if not settings.telegram_bot_token or not settings.telegram_chat_id:
        raise RuntimeError(
            "Telegram não configurado. Defina TELEGRAM_BOT_TOKEN e TELEGRAM_CHAT_ID no .env."
        )

    text = _build_message(resumo, remetente, assunto, urgencia)
    message_id = asyncio.run(_send_async(text))
    return {"message_id": message_id}
