"""Script de teste da Fase 3 (roteamento).

Pega os 3 primeiros e-mails não lidos, processa cada um (classifica + age
conforme a categoria) e imprime a ação tomada.

⚠️  Por padrão executa AÇÕES REAIS:
   - e-mails "simples"  -> ENVIA uma resposta automática de verdade ao remetente
   - e-mails "urgente"  -> ENVIA um alerta real no Telegram
   - e-mails "complexo" -> grava no banco SQLite local

Use --dry-run para apenas SIMULAR (mostra a ação planejada sem enviar/gravar nada):

    ./venv/bin/python test_routing.py --dry-run    # seguro, não envia nada
    ./venv/bin/python test_routing.py              # AÇÕES REAIS
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.agent.processor import process_email  # noqa: E402
from app.services import gmail_service  # noqa: E402

ACTION_LABEL = {
    "auto_reply": "📤 Resposta automática enviada",
    "telegram_alert": "🚨 Alerta enviado no Telegram",
    "saved_for_review": "🗂️  Salvo na fila de revisão humana",
    "ignored": "🚫 Ignorado (spam/propaganda — nenhuma ação)",
}

PLANNED_LABEL = {
    "auto_reply": "📤 [DRY-RUN] responderia automaticamente",
    "telegram_alert": "🚨 [DRY-RUN] enviaria alerta no Telegram",
    "saved_for_review": "🗂️  [DRY-RUN] salvaria na fila de revisão",
    "ignored": "🚫 [DRY-RUN] ignoraria (spam/propaganda)",
}


def main() -> int:
    dry_run = "--dry-run" in sys.argv

    unread = gmail_service.get_unread_emails(max_results=3)
    if not unread:
        print("Nenhum e-mail não lido encontrado para processar.")
        return 0

    modo = "DRY-RUN (nada será enviado/gravado)" if dry_run else "AÇÕES REAIS"
    print(f"Processando os {len(unread)} primeiros e-mails não lidos — modo: {modo}\n")

    for i, summary in enumerate(unread, start=1):
        print("=" * 64)
        print(f"[{i}] {summary['subject']}  —  {summary['from']}")
        try:
            result = process_email(summary["id"], dry_run=dry_run)
        except Exception as exc:  # noqa: BLE001
            print(f"    ❌ Erro ao processar: {exc}")
            print()
            continue

        cls = result["classification"]
        action = result["action"]
        labels = PLANNED_LABEL if dry_run else ACTION_LABEL
        label = labels.get(action["type"], action["type"])
        print(f"    Categoria: {cls['categoria']}  |  Urgência: {cls['urgencia']}/5  |  Intenção: {cls['intencao']}")
        print(f"    Resumo:    {cls['resumo']}")
        print(f"    Ação:      {label}")
        for key, value in action.items():
            if key != "type":
                print(f"               - {key}: {value}")
        print()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
