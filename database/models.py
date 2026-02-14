from datetime import datetime
from sqlalchemy import String, Text, Float, Integer, DateTime, ForeignKey, JSON, Column
from sqlalchemy.orm import relationship

from database.session import Base


class Client(Base):
    __tablename__ = "clients"
    client_id = Column(String(255), primary_key=True)
    name = Column(String(255), nullable=True)
    status = Column(String(50), default="active")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    metadata_col = Column(JSON, nullable=True)


class Conversation(Base):
    __tablename__ = "conversations"
    conversation_id = Column(String(255), primary_key=True)
    client_id = Column(String(255), ForeignKey("clients.client_id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    metadata_col = Column(JSON, nullable=True)


class LLMRequest(Base):
    __tablename__ = "llm_requests"
    request_id = Column(String(255), primary_key=True)
    client_id = Column(String(255), ForeignKey("clients.client_id"), nullable=False)
    conversation_id = Column(String(255), ForeignKey("conversations.conversation_id"), nullable=True)
    messages = Column(JSON, nullable=False)
    model_requested = Column(String(255), nullable=True)
    strategy_used = Column(String(255), nullable=True)
    complexity_score = Column(String(50), nullable=True)
    provider = Column(String(255), nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    metadata_col = Column(JSON, nullable=True)
    response = relationship("LLMResponse", back_populates="request", uselist=False)


class LLMResponse(Base):
    __tablename__ = "llm_responses"
    response_id = Column(String(255), primary_key=True)
    request_id = Column(String(255), ForeignKey("llm_requests.request_id"), nullable=False)
    content = Column(Text, nullable=True)
    model_used = Column(String(255), nullable=True)
    input_tokens = Column(Integer, default=0)
    output_tokens = Column(Integer, default=0)
    cost = Column(Float, default=0.0)
    latency_ms = Column(Integer, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    request = relationship("LLMRequest", back_populates="response")
