"""Agente de classificação de e-mails com LangChain + GPT-4o.

Recebe remetente, assunto e corpo de um e-mail e devolve uma classificação
estruturada (categoria, intenção, urgência, resumo e resposta sugerida).
"""

import json

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from app.config import settings

MODEL_NAME = "gpt-4o"

SYSTEM_PROMPT = """\
Você é um assistente de triagem de e-mails de uma empresa. Sua tarefa é analisar
um e-mail e classificá-lo de forma objetiva.

Responda SEMPRE com um único objeto JSON válido, sem texto antes ou depois, sem
blocos de código (```), exatamente com as seguintes chaves:

- "categoria": uma destas quatro strings, em minúsculas:
    - "simples"  -> e-mail legítimo e trivial que pode ser respondido com uma mensagem curta e padronizada
    - "urgente"  -> exige atenção/ação rápida (prazos, incidentes, reclamações sérias)
    - "complexo" -> exige análise, decisão ou envolvimento humano antes de responder
    - "ignorar"  -> spam, propaganda, newsletters e notificações automáticas que NÃO
                    exigem resposta nem ação humana
- "intencao": string curta e descritiva do objetivo do e-mail
    (ex: "suporte técnico", "financeiro", "agendamento", "spam", "vendas").
- "urgencia": número inteiro de 1 a 5, onde 1 = nenhuma urgência e 5 = máxima urgência.
- "resumo": uma única frase, em português, resumindo o e-mail.
- "resposta_sugerida": SOMENTE quando "categoria" for "simples", escreva um texto de
    resposta educado e pronto para enviar (em português). Para "urgente", "complexo"
    ou "ignorar", o valor DEVE ser null.

Regras:
- A saída deve ser JSON válido e parseável.
- Não invente informações que não estão no e-mail.
- Se o e-mail for claramente spam, propaganda, newsletter ou notificação automática
  sem necessidade de resposta, use categoria "ignorar", intencao "spam" (ou similar)
  e urgencia 1. NUNCA classifique esse tipo de e-mail como "simples".
"""

HUMAN_PROMPT = """\
Analise o e-mail a seguir e devolva a classificação em JSON.

Remetente: {sender}
Assunto: {subject}
Corpo:
\"\"\"
{body}
\"\"\"
"""

_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", SYSTEM_PROMPT),
        ("human", HUMAN_PROMPT),
    ]
)

# Instância preguiçosa do LLM (evita exigir a API key no import do módulo).
_llm: ChatOpenAI | None = None


def _get_llm() -> ChatOpenAI:
    global _llm
    if _llm is None:
        _llm = ChatOpenAI(
            model=MODEL_NAME,
            temperature=0,
            api_key=settings.openai_api_key,
            model_kwargs={"response_format": {"type": "json_object"}},
        )
    return _llm


_VALID_CATEGORIES = {"simples", "urgente", "complexo", "ignorar"}


def _normalize(data: dict) -> dict:
    """Garante o formato esperado mesmo diante de pequenas variações do modelo."""
    categoria = str(data.get("categoria", "")).strip().lower()
    if categoria not in _VALID_CATEGORIES:
        categoria = "complexo"  # fallback seguro: encaminha para humano

    try:
        urgencia = int(data.get("urgencia", 3))
    except (TypeError, ValueError):
        urgencia = 3
    urgencia = max(1, min(5, urgencia))

    resposta = data.get("resposta_sugerida")
    if categoria != "simples":
        resposta = None

    return {
        "categoria": categoria,
        "intencao": str(data.get("intencao", "")).strip() or "indefinida",
        "urgencia": urgencia,
        "resumo": str(data.get("resumo", "")).strip(),
        "resposta_sugerida": resposta,
    }


def classify_email(sender: str, subject: str, body: str) -> dict:
    """Classifica um e-mail e retorna um dict com a estrutura de triagem."""
    chain = _prompt | _get_llm()
    response = chain.invoke(
        {
            "sender": sender or "",
            "subject": subject or "(sem assunto)",
            "body": (body or "").strip()[:6000],  # limita tokens enviados ao modelo
        }
    )
    data = json.loads(response.content)
    return _normalize(data)
