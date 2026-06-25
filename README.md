# 📬 Email Triage Agent

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.138-009688?logo=fastapi&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-GPT--4o-1C3C3C?logo=langchain&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-14-000000?logo=next.js&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-3-06B6D4?logo=tailwindcss&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)

> Agente de IA que classifica e-mails com **GPT-4o** e **age automaticamente** — responde, alerta no Telegram ou enfileira para revisão humana.

<!-- 🎬 GIF: grave uma demo do agente em ação (caixa de entrada → classificação → ação → dashboard atualizando)
     e substitua o link abaixo. Sugestão: usar https://www.cockos.com/licecap/ ou Kap. -->
<p align="center">
  <img src="docs/demo.gif" alt="Demo do Email Triage Agent" width="800">
  <br><em>👉 Adicione aqui o GIF de demonstração (docs/demo.gif)</em>
</p>

---

## 🤔 O que é

O **Email Triage Agent** é um assistente autônomo de triagem de e-mails. Ele monitora uma
caixa do Gmail, lê cada e-mail novo, usa um modelo de linguagem (GPT-4o via LangChain) para
**classificar** a mensagem e então **executa a ação certa sozinho** — sem intervenção humana
para os casos triviais.

Na prática, ele responde dúvidas simples automaticamente, dispara alertas no Telegram para
assuntos urgentes, encaminha casos complexos para uma fila de revisão humana e descarta spam.
Tudo isso roda em loop a cada 5 minutos e é visualizado num **dashboard em tempo real**.

O objetivo é eliminar o trabalho repetitivo de triagem de caixa de entrada, garantindo que
**nada urgente passe despercebido** e que o humano só gaste tempo no que realmente exige
julgamento.

---

## 🏗️ Arquitetura

```
                            ┌─────────────────────────────┐
                            │      Scheduler (5 min)       │
                            │   APScheduler · janela 1h    │
                            └──────────────┬──────────────┘
                                           │ busca não lidos
                                           ▼
┌──────────────┐   leitura/envio   ┌─────────────────┐   classifica   ┌───────────────────┐
│   Gmail API  │◄─────────────────►│  Email Service  │───────────────►│ Classifier (LLM)  │
│ (OAuth 2.0)  │  modify + send    │ HTML→texto puro │                │ GPT-4o · LangChain│
└──────────────┘                   └─────────────────┘                └─────────┬─────────┘
                                                                                 │ JSON
                                                                                 ▼
                                                                    ┌────────────────────────┐
                                                                    │        Processor        │
                                                                    │  roteamento + idempot.  │
                                                                    └───────────┬────────────┘
                  ┌───────────────────────┬────────────────────────┬───────────┴────────────┐
                  ▼                       ▼                         ▼                         ▼
            ┌───────────┐          ┌─────────────┐          ┌──────────────┐          ┌──────────────┐
            │  SIMPLES  │          │   URGENTE   │          │   COMPLEXO   │          │   IGNORAR    │
            │ responde  │          │  alerta no  │          │ fila revisão │          │  spam, nada  │
            │ via Gmail │          │  Telegram   │          │   (SQLite)   │          │              │
            └───────────┘          └─────────────┘          └──────┬───────┘          └──────────────┘
                                                                   │
                  ┌────────────────────────────────────────────────┘
                  ▼
        ┌─────────────────┐        REST/JSON        ┌───────────────────────────┐
        │  FastAPI (8000) │◄───────────────────────►│  Dashboard Next.js (3000) │
        │  /stats /review │      polling 30s         │  cards · tabela · fila    │
        │  /agent/status  │                          │  status · dark mode       │
        └─────────────────┘                          └───────────────────────────┘
```

---

## 🧰 Stack

| Camada | Tecnologia |
|--------|-----------|
| Linguagem | [Python 3.13](https://www.python.org/) · [JavaScript](https://developer.mozilla.org/docs/Web/JavaScript) |
| API | [FastAPI](https://fastapi.tiangolo.com/) + [Uvicorn](https://www.uvicorn.org/) |
| IA / LLM | [LangChain](https://www.langchain.com/) + [OpenAI GPT-4o](https://platform.openai.com/docs/models) |
| E-mail | [Gmail API](https://developers.google.com/gmail/api) (Google OAuth 2.0) |
| Alertas | [python-telegram-bot](https://python-telegram-bot.org/) |
| Banco | [SQLAlchemy](https://www.sqlalchemy.org/) + [SQLite](https://www.sqlite.org/) |
| Scheduler | [APScheduler](https://apscheduler.readthedocs.io/) |
| Frontend | [Next.js 14](https://nextjs.org/) (App Router) + [Tailwind CSS](https://tailwindcss.com/) |

---

## ⚙️ Como funciona

A cada ciclo, o agente classifica o e-mail em **uma de quatro categorias** e executa a ação correspondente:

| Categoria | 🎨 | O que é | Ação automática |
|-----------|----|---------|-----------------|
| **Simples** | 🟢 | Dúvida trivial, respondível com mensagem padrão | 📤 **Responde automaticamente** via Gmail com a resposta sugerida pela IA |
| **Urgente** | 🔴 | Incidente, prazo, reclamação séria | 🚨 **Alerta no Telegram** com remetente, assunto, resumo e urgência |
| **Complexo** | 🟡 | Exige análise/decisão humana | 🗂️ **Enfileira para revisão** humana no banco (status `pending`) |
| **Ignorar** | ⚪ | Spam, propaganda, notificação automática | 🚫 **Descarta** — nenhuma ação |

Cada e-mail também recebe um **resumo em uma frase**, um nível de **urgência (1–5)** e uma
**intenção** detectada (ex.: "financeiro", "suporte técnico", "jurídico").

**Idempotência:** todo e-mail processado é registrado pelo `gmail_id`. Antes de agir, o agente
verifica se já o processou — evitando respostas e alertas duplicados. Após processar, o e-mail
é marcado como lido.

---

## 🚀 Fases de desenvolvimento

| Fase | Descrição | Status |
|------|-----------|--------|
| **1** | Autenticação OAuth 2.0 + leitura/envio via Gmail API | ✅ |
| **2** | Classificador LLM (GPT-4o + LangChain) com saída JSON estruturada | ✅ |
| **3** | Roteamento e ações automáticas (responder / alertar / enfileirar / ignorar) | ✅ |
| **4** | Idempotência + marcar como lido + polling automático (5 min) | ✅ |
| **5** | Dashboard React (Next.js + Tailwind) com métricas, fila e dark mode | ✅ |

---

## 🛠️ Setup

### Pré-requisitos
- Python 3.13+
- Node.js 18+
- Uma conta Google com a **Gmail API** habilitada
- Uma chave de API da **OpenAI** (com créditos)
- Um **bot do Telegram**

### 1. Clonar
```bash
git clone https://github.com/fernandoludvig/email-triage-agent.git
cd email-triage-agent
```

### 2. Backend
```bash
cd backend
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Credenciais do Google (Gmail API)
1. No [Google Cloud Console](https://console.cloud.google.com/), crie um projeto e habilite a **Gmail API**
2. Em **APIs e Serviços → Credenciais**, crie um **ID do cliente OAuth 2.0** do tipo *Aplicativo da Web*
3. Adicione o redirect URI: `http://localhost:8000/auth/callback`
4. Na **Tela de consentimento OAuth**, adicione os escopos `gmail.modify` e `gmail.send`
5. Baixe o JSON e salve como `backend/credentials.json`

### 4. Variáveis de ambiente
```bash
cp .env.example .env
```
Preencha o `backend/.env`:
```env
OPENAI_API_KEY=sk-...            # chave da OpenAI (com créditos)
TELEGRAM_BOT_TOKEN=8123:AAH...   # token do @BotFather
TELEGRAM_CHAT_ID=123456789       # seu chat id (via @userinfobot)
```

### 5. Bot do Telegram
1. No Telegram, fale com o **@BotFather** → `/newbot` → copie o **token**
2. Inicie uma conversa com o seu novo bot (mande qualquer mensagem)
3. Pegue seu **chat id** com o **@userinfobot** e coloque no `.env`

### 6. Rodar o backend
```bash
uvicorn app.main:app --port 8000
```
Abra `http://localhost:8000/auth/gmail` no navegador e autorize o acesso (o token é salvo em `token.json`).
O scheduler começa a processar a caixa automaticamente.

### 7. Frontend (dashboard)
```bash
cd ../frontend
npm install
npm run dev
```
Abra **http://localhost:3000**.

> 💡 Para popular o dashboard com dados de exemplo: `cd backend && python seed_data.py`

---

## 📸 Screenshots

<!-- Substitua pelos prints reais (salve em docs/). Sugestão: um do modo claro e um do escuro. -->
<p align="center">
  <img src="docs/dashboard-light.png" alt="Dashboard — modo claro" width="49%">
  <img src="docs/dashboard-dark.png" alt="Dashboard — modo escuro" width="49%">
  <br><em>👉 Adicione aqui os screenshots (docs/dashboard-light.png e docs/dashboard-dark.png)</em>
</p>

---

## 🔭 Próximos passos

- 🐳 **Deploy com Docker** — `docker-compose` com backend, frontend e processo gerenciado (substituir o uvicorn em background)
- 🐘 **Migrar para PostgreSQL** — trocar o SQLite por Postgres para produção (as dependências já estão previstas)
- 🧵 **Threading de respostas** — usar os headers `In-Reply-To`/`References` para que as respostas automáticas fiquem na mesma thread do Gmail
- 🔐 **Persistência de sessão OAuth** — guardar tokens em um cofre/secret manager em vez de arquivos locais
- 📊 **Métricas históricas** — gráficos de volume/categoria ao longo do tempo no dashboard
- ✍️ **Aprovação humana opcional** — modo em que respostas "simples" aguardam um clique antes de enviar

---

## 📄 Licença

MIT — sinta-se livre para usar e adaptar.
