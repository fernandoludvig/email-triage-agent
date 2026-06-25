"""Modelo da tabela `emails` — fila de revisão humana."""

from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Integer, String, Text

from app.db.database import Base


class Email(Base):
    __tablename__ = "emails"

    id = Column(Integer, primary_key=True, autoincrement=True)
    gmail_id = Column(String, index=True)          # id da mensagem no Gmail
    remetente = Column(String, nullable=False)
    assunto = Column(String)
    resumo = Column(Text)
    categoria = Column(String, nullable=False)
    urgencia = Column(Integer)
    intencao = Column(String)
    resposta_sugerida = Column(Text, nullable=True)
    status = Column(String, nullable=False, default="pending")  # pending | done
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "gmail_id": self.gmail_id,
            "remetente": self.remetente,
            "assunto": self.assunto,
            "resumo": self.resumo,
            "categoria": self.categoria,
            "urgencia": self.urgencia,
            "intencao": self.intencao,
            "resposta_sugerida": self.resposta_sugerida,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
