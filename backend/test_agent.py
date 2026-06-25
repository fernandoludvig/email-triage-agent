"""Script de teste da Fase 2.

Pega o primeiro e-mail não lido, classifica via LLM e imprime o resultado
formatado no terminal. Rode a partir da pasta backend/:

    ./venv/bin/python test_agent.py
"""

import sys
from pathlib import Path

# Garante que o pacote `app` seja importável ao rodar o script diretamente.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.agent.classifier import classify_email  # noqa: E402
from app.services import gmail_service  # noqa: E402


def main() -> int:
    unread = gmail_service.get_unread_emails(max_results=1)
    if not unread:
        print("Nenhum e-mail não lido encontrado para classificar.")
        return 0

    summary = unread[0]
    print(f"Classificando o primeiro e-mail não lido (id={summary['id']})...\n")

    detail = gmail_service.get_email_detail(summary["id"])
    result = classify_email(
        sender=detail["from"],
        subject=detail["subject"],
        body=detail["body"],
    )

    print("=" * 60)
    print(f"De:       {detail['from']}")
    print(f"Assunto:  {detail['subject']}")
    print("=" * 60)
    print(f"Categoria:  {result['categoria']}")
    print(f"Intenção:   {result['intencao']}")
    print(f"Urgência:   {result['urgencia']}/5")
    print(f"Resumo:     {result['resumo']}")
    print("-" * 60)
    if result["resposta_sugerida"]:
        print("Resposta sugerida:\n")
        print(result["resposta_sugerida"])
    else:
        print("Resposta sugerida: (nenhuma — requer tratamento humano)")
    print("=" * 60)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
