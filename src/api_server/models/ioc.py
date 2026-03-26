"""IOC model."""

from sqlalchemy import Column, DateTime, Float, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func

from src.api_server.db import Base


class Ioc(Base):
    __tablename__ = "iocs"

    id = Column(UUID(as_uuid=True), primary_key=True)
    ioc_value = Column(String)
    ioc_type = Column(String)
    ioc_hash = Column(String)
    first_seen = Column(DateTime)
    last_seen = Column(DateTime)
    occurrences_count = Column(Float)
    threat_score = Column(Float)
    status = Column(String)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
