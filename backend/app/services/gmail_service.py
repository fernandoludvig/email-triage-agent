"""Serviço de integração com a Gmail API.

Centraliza a autenticação OAuth 2.0 e as operações de leitura/envio de e-mails.
O fluxo OAuth usado é o de aplicação *web* (credentials.json do tipo "web"),
com redirect para http://localhost:8000/auth/callback.
"""

import base64
import os
import re
from email.mime.text import MIMEText
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build

# Permite o fluxo OAuth sobre http://localhost (sem TLS) em ambiente de dev.
os.environ.setdefault("OAUTHLIB_INSECURE_TRANSPORT", "1")
# Evita erro de "Scope has changed" quando o Google devolve escopos extras (ex.: openid).
os.environ.setdefault("OAUTHLIB_RELAX_TOKEN_SCOPE", "1")

# backend/ -> raiz onde ficam credentials.json e token.json
BASE_DIR = Path(__file__).resolve().parents[2]
CREDENTIALS_FILE = BASE_DIR / "credentials.json"
TOKEN_FILE = BASE_DIR / "token.json"

SCOPES = [
    # modify cobre leitura + marcar como lido (substitui o antigo gmail.readonly)
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/gmail.send",
]

REDIRECT_URI = "http://localhost:8000/auth/callback"

# Guarda o code_verifier (PKCE) entre o início do fluxo (/auth/gmail) e o
# callback (/auth/callback), indexado pelo `state`. Em produção isso iria para
# uma sessão/cache; para dev single-user um dict em memória basta.
_pending_verifiers: dict[str, str] = {}


# --------------------------------------------------------------------------- #
# Autenticação OAuth 2.0
# --------------------------------------------------------------------------- #
def _build_flow(state: str | None = None) -> Flow:
    """Cria um Flow OAuth a partir do credentials.json."""
    return Flow.from_client_secrets_file(
        str(CREDENTIALS_FILE),
        scopes=SCOPES,
        redirect_uri=REDIRECT_URI,
        state=state,
    )


def get_authorization_url() -> tuple[str, str]:
    """Retorna (url_de_autorizacao, state) para iniciar o fluxo OAuth."""
    flow = _build_flow()
    auth_url, state = flow.authorization_url(
        access_type="offline",       # garante refresh_token
        include_granted_scopes="true",
        prompt="consent",            # força a tela de consentimento (e o refresh_token)
    )
    # Memoriza o code_verifier (PKCE) para usá-lo na troca do token.
    _pending_verifiers[state] = flow.code_verifier
    return auth_url, state


def save_credentials_from_callback(authorization_response: str, state: str | None = None) -> Credentials:
    """Troca o `code` do callback por tokens e salva em token.json.

    `authorization_response` é a URL completa que o Google chamou no redirect
    (ex.: http://localhost:8000/auth/callback?code=...&state=...).
    """
    if state is None:
        query = parse_qs(urlparse(authorization_response).query)
        state = query.get("state", [None])[0]

    flow = _build_flow(state=state)
    # Recupera o code_verifier (PKCE) gerado no início do fluxo.
    flow.code_verifier = _pending_verifiers.pop(state, None)
    flow.fetch_token(authorization_response=authorization_response)
    creds = flow.credentials
    _save_token(creds)
    return creds


def _save_token(creds: Credentials) -> None:
    TOKEN_FILE.write_text(creds.to_json())


def load_credentials() -> Credentials | None:
    """Carrega credenciais de token.json, atualizando-as se expiradas."""
    creds: Credentials | None = None
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
        _save_token(creds)
    return creds


def get_gmail_service():
    """Retorna um cliente autenticado da Gmail API.

    Lança RuntimeError caso ainda não exista um token válido — nesse caso é
    preciso passar pelo fluxo OAuth em /auth/gmail.
    """
    creds = load_credentials()
    if not creds or not creds.valid:
        raise RuntimeError(
            "Gmail não autenticado. Acesse http://localhost:8000/auth/gmail para autorizar."
        )
    return build("gmail", "v1", credentials=creds, cache_discovery=False)


# --------------------------------------------------------------------------- #
# Operações de e-mail
# --------------------------------------------------------------------------- #
def _header(headers: list[dict], name: str) -> str:
    return next(
        (h["value"] for h in headers if h["name"].lower() == name.lower()),
        "",
    )


def _decode_b64(data: str) -> str:
    return base64.urlsafe_b64decode(data.encode("utf-8")).decode("utf-8", errors="replace")


class _HTMLToText(HTMLParser):
    """Extrai texto legível de HTML, descartando script/style e marcando quebras de bloco."""

    _SKIP = {"script", "style", "head", "title"}
    _BLOCK = {"p", "div", "br", "tr", "li", "h1", "h2", "h3", "h4", "h5", "h6", "table", "ul", "ol"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._chunks: list[str] = []
        self._skip_depth = 0

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag in self._SKIP:
            self._skip_depth += 1
        elif tag in self._BLOCK:
            self._chunks.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in self._SKIP:
            self._skip_depth = max(0, self._skip_depth - 1)
        elif tag in self._BLOCK:
            self._chunks.append("\n")

    def handle_data(self, data: str) -> None:
        if self._skip_depth == 0:
            self._chunks.append(data)

    def get_text(self) -> str:
        return "".join(self._chunks)


def _html_to_text(raw: str) -> str:
    """Converte HTML em texto puro, removendo tags e colapsando espaços/quebras."""
    parser = _HTMLToText()
    parser.feed(raw)
    text = parser.get_text()
    text = re.sub(r"[ \t]+", " ", text)            # colapsa espaços/tabs
    lines = [line.strip() for line in text.splitlines()]
    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text)         # no máximo uma linha em branco
    return text.strip()


def _extract_body(payload: dict) -> str:
    """Extrai o corpo do e-mail como texto puro (text/plain de preferência; HTML é convertido)."""
    # E-mail simples (sem partes)
    body_data = payload.get("body", {}).get("data")
    if body_data and not payload.get("parts"):
        text = _decode_b64(body_data)
        if payload.get("mimeType") == "text/html":
            return _html_to_text(text)
        return text

    plain, html = "", ""

    def walk(parts: list[dict]) -> None:
        nonlocal plain, html
        for part in parts:
            mime = part.get("mimeType", "")
            data = part.get("body", {}).get("data")
            if part.get("parts"):
                walk(part["parts"])
            elif mime == "text/plain" and data and not plain:
                plain = _decode_b64(data)
            elif mime == "text/html" and data and not html:
                html = _decode_b64(data)

    walk(payload.get("parts", []))
    if plain:
        return plain
    return _html_to_text(html) if html else ""


def get_email_detail(message_id: str, service=None) -> dict:
    """Retorna remetente, assunto e corpo de um e-mail específico."""
    service = service or get_gmail_service()
    msg = (
        service.users()
        .messages()
        .get(userId="me", id=message_id, format="full")
        .execute()
    )
    headers = msg.get("payload", {}).get("headers", [])
    return {
        "id": message_id,
        "thread_id": msg.get("threadId"),
        "from": _header(headers, "From"),
        "subject": _header(headers, "Subject"),
        "date": _header(headers, "Date"),
        "snippet": msg.get("snippet", ""),
        "body": _extract_body(msg.get("payload", {})),
    }


def _get_summary(service, message_id: str) -> dict:
    """Resumo leve de um e-mail (sem corpo): remetente, assunto, data e snippet."""
    msg = (
        service.users()
        .messages()
        .get(
            userId="me",
            id=message_id,
            format="metadata",
            metadataHeaders=["From", "Subject", "Date"],
        )
        .execute()
    )
    headers = msg.get("payload", {}).get("headers", [])
    return {
        "id": message_id,
        "thread_id": msg.get("threadId"),
        "from": _header(headers, "From"),
        "subject": _header(headers, "Subject"),
        "date": _header(headers, "Date"),
        "snippet": msg.get("snippet", ""),
    }


def get_unread_emails(max_results: int = 10, query: str | None = None) -> list[dict]:
    """Busca os últimos `max_results` e-mails não lidos (apenas resumo, sem o corpo).

    `query` opcional é uma busca no estilo Gmail (ex: "after:1719320400") usada
    para filtrar, por exemplo, só os e-mails recentes.
    """
    service = get_gmail_service()
    params = {"userId": "me", "labelIds": ["INBOX", "UNREAD"], "maxResults": max_results}
    if query:
        params["q"] = query
    resp = service.users().messages().list(**params).execute()
    messages = resp.get("messages", [])
    return [_get_summary(service, m["id"]) for m in messages]


def mark_as_read(message_id: str, service=None) -> dict:
    """Marca um e-mail como lido (remove o label UNREAD). Requer escopo gmail.modify."""
    service = service or get_gmail_service()
    return (
        service.users()
        .messages()
        .modify(userId="me", id=message_id, body={"removeLabelIds": ["UNREAD"]})
        .execute()
    )


def send_email(to: str, subject: str, body: str) -> dict:
    """Envia um e-mail de texto simples e retorna a resposta da API."""
    service = get_gmail_service()
    message = MIMEText(body)
    message["to"] = to
    message["subject"] = subject
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
    return (
        service.users()
        .messages()
        .send(userId="me", body={"raw": raw})
        .execute()
    )
