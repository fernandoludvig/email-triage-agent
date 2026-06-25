"""Script de teste da Fase 1.

Autentica na Gmail API e imprime os últimos 5 e-mails não lidos no terminal.
Rode a partir da pasta backend/:

    ./venv/bin/python test_gmail.py

Na primeira execução (sem token.json), o script abre o navegador para você
autorizar o acesso e pede que você cole a URL de redirect de volta no terminal.
"""

import sys
import webbrowser
from pathlib import Path

# Garante que o pacote `app` seja importável ao rodar o script diretamente.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.services import gmail_service  # noqa: E402


def ensure_authenticated() -> None:
    """Garante que existe um token válido; caso contrário, roda o fluxo OAuth manual."""
    creds = gmail_service.load_credentials()
    if creds and creds.valid:
        print("Token válido encontrado em token.json.\n")
        return

    auth_url, state = gmail_service.get_authorization_url()
    print("Nenhum token válido. Abrindo o navegador para autorizar o acesso...\n")
    print("Se o navegador não abrir, copie e cole esta URL manualmente:\n")
    print(auth_url, "\n")
    try:
        webbrowser.open(auth_url)
    except Exception:
        pass

    print("Depois de autorizar, o navegador será redirecionado para uma URL que começa com:")
    print("  http://localhost:8000/auth/callback?code=...")
    print("(a página pode não carregar se o servidor não estiver rodando — tudo bem).")
    print("Copie a URL COMPLETA da barra de endereço.\n")
    redirected = input("Cole aqui a URL completa do redirect: ").strip()
    gmail_service.save_credentials_from_callback(redirected, state=state)
    print("\nToken salvo com sucesso em token.json!\n")


def main() -> int:
    ensure_authenticated()

    emails = gmail_service.get_unread_emails(max_results=5)
    if not emails:
        print("Nenhum e-mail não lido encontrado na caixa de entrada.")
        return 0

    print(f"=== Últimos {len(emails)} e-mails não lidos ===\n")
    for i, email in enumerate(emails, start=1):
        print(f"{i}. De:      {email['from']}")
        print(f"   Assunto: {email['subject']}")
        print(f"   Data:    {email['date']}")
        snippet = email["snippet"].strip().replace("\n", " ")
        print(f"   Trecho:  {snippet[:140]}")
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
