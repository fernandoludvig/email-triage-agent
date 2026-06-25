"""Popula o banco com e-mails fictícios variados para demonstração do dashboard.

Insere 3 simples, 2 urgente e 2 complexo, com remetentes/assuntos/resumos
críveis em português. Idempotente: remove os seeds anteriores (gmail_id 'seed_*')
antes de inserir. Rode a partir de backend/:

    ./venv/bin/python seed_data.py
"""

import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.db.database import get_session, init_db  # noqa: E402
from app.models.email_model import Email  # noqa: E402

SEEDS = [
    # --- simples (status done, com resposta sugerida) ---
    {
        "remetente": "Maria Oliveira <maria.oliveira@gmail.com>",
        "assunto": "Dúvida sobre horário de funcionamento",
        "resumo": "Cliente pergunta o horário de atendimento e se a loja abre aos sábados.",
        "categoria": "simples",
        "urgencia": 2,
        "intencao": "informação",
        "resposta_sugerida": (
            "Olá, Maria! Nosso atendimento funciona de segunda a sexta, das 9h às 18h, "
            "e aos sábados das 9h às 13h. Qualquer outra dúvida, estamos à disposição!"
        ),
        "status": "done",
        "ago_min": 12,
    },
    {
        "remetente": "João Pereira <joao.pereira@hotmail.com>",
        "assunto": "Como emitir a segunda via do boleto?",
        "resumo": "Cliente solicita instruções para emitir a segunda via do boleto do mês.",
        "categoria": "simples",
        "urgencia": 2,
        "intencao": "financeiro",
        "resposta_sugerida": (
            "Olá, João! Para emitir a segunda via, acesse a Área do Cliente no nosso site, "
            "clique em 'Faturas' e em seguida em 'Segunda via do boleto'. Se precisar, é só responder este e-mail."
        ),
        "status": "done",
        "ago_min": 47,
    },
    {
        "remetente": "Carla Mendes <carla.mendes@outlook.com>",
        "assunto": "Confirmação de recebimento do meu pedido",
        "resumo": "Cliente quer confirmar se o pedido #48213 foi recebido e está em processamento.",
        "categoria": "simples",
        "urgencia": 1,
        "intencao": "suporte",
        "resposta_sugerida": (
            "Olá, Carla! Confirmamos o recebimento do seu pedido #48213. Ele já está em "
            "processamento e você receberá o código de rastreio assim que for despachado. Obrigado!"
        ),
        "status": "done",
        "ago_min": 95,
    },
    # --- urgente (status pending) ---
    {
        "remetente": "Monitoramento NOC <noc@suaempresa.com.br>",
        "assunto": "URGENTE: API de pagamentos retornando erro 500",
        "resumo": "Equipe de infraestrutura reporta que a API de pagamentos está em erro 500, afetando o checkout em produção.",
        "categoria": "urgente",
        "urgencia": 5,
        "intencao": "incidente técnico",
        "resposta_sugerida": None,
        "status": "pending",
        "ago_min": 8,
    },
    {
        "remetente": "Ana Costa <ana.costa@cliente.com.br>",
        "assunto": "Cobrança duplicada no meu cartão — preciso de retorno hoje",
        "resumo": "Cliente relata cobrança duplicada de R$ 349,90 no cartão e exige retorno ainda hoje.",
        "categoria": "urgente",
        "urgencia": 4,
        "intencao": "financeiro",
        "resposta_sugerida": None,
        "status": "pending",
        "ago_min": 33,
    },
    # --- complexo (status pending) ---
    {
        "remetente": "Roberto Almeida <roberto@techpartners.com.br>",
        "assunto": "Proposta de integração via API e modelo de revenue share",
        "resumo": "Empresa propõe integração via API com modelo de revenue share, exigindo análise técnica e comercial.",
        "categoria": "complexo",
        "urgencia": 3,
        "intencao": "parceria comercial",
        "resposta_sugerida": None,
        "status": "pending",
        "ago_min": 70,
    },
    {
        "remetente": "Fernanda Lima <fernanda.lima@advocacia.adv.br>",
        "assunto": "Revisão de cláusulas contratuais e prazos de SLA",
        "resumo": "Advogada solicita revisão de cláusulas contratuais e definição dos prazos de SLA antes da assinatura.",
        "categoria": "complexo",
        "urgencia": 3,
        "intencao": "jurídico",
        "resposta_sugerida": None,
        "status": "pending",
        "ago_min": 130,
    },
]


def main() -> int:
    init_db()
    session = get_session()
    try:
        removed = (
            session.query(Email)
            .filter(Email.gmail_id.like("seed_%"))
            .delete(synchronize_session=False)
        )
        session.commit()

        now = datetime.now(timezone.utc).replace(tzinfo=None)
        for i, seed in enumerate(SEEDS):
            ago_min = seed.pop("ago_min")
            session.add(
                Email(
                    gmail_id=f"seed_{i}",
                    created_at=now - timedelta(minutes=ago_min),
                    **seed,
                )
            )
        session.commit()

        print(f"Removidos {removed} seed(s) anterior(es).")
        print(f"Inseridos {len(SEEDS)} e-mails fictícios (3 simples, 2 urgente, 2 complexo).")
        return 0
    finally:
        session.close()


if __name__ == "__main__":
    raise SystemExit(main())
