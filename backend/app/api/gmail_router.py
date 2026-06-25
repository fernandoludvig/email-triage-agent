"""Endpoints FastAPI para autenticação e leitura de e-mails via Gmail API."""

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse, RedirectResponse

from app.services import gmail_service

router = APIRouter(tags=["gmail"])


@router.get("/auth/gmail")
def auth_gmail():
    """Inicia o fluxo OAuth e redireciona o usuário para a tela do Google."""
    auth_url, _state = gmail_service.get_authorization_url()
    return RedirectResponse(auth_url)


@router.get("/auth/callback")
def auth_callback(request: Request):
    """Recebe o callback do Google, troca o code por tokens e salva token.json."""
    try:
        gmail_service.save_credentials_from_callback(str(request.url))
    except Exception as exc:  # noqa: BLE001 - devolve a causa para facilitar o debug
        raise HTTPException(status_code=400, detail=f"Falha na autenticação: {exc}")
    return JSONResponse(
        {
            "status": "ok",
            "message": "Autenticação concluída com sucesso. Token salvo em token.json.",
        }
    )


@router.get("/emails/unread")
def emails_unread(limit: int = 10):
    """Retorna a lista de e-mails não lidos da caixa de entrada."""
    try:
        emails = gmail_service.get_unread_emails(max_results=limit)
    except RuntimeError as exc:
        raise HTTPException(status_code=401, detail=str(exc))
    return {"count": len(emails), "emails": emails}
