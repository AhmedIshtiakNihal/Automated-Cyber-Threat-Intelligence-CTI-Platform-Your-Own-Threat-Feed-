"""Enrichment model."""

from sqlalchemy import Column, DateTime, Float, String
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func

from src.api_server.db import Base


class Enrichment(Base):
    __tablename__ = "enrichments"

    id = Column(UUID(as_uuid=True), primary_key=True)
    ioc_id = Column(UUID(as_uuid=True))
    enricher_name = Column(String)
    data = Column(JSONB)
    confidence = Column(Float)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
