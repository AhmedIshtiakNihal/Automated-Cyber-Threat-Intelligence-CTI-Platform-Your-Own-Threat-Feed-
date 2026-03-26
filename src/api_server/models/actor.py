"""Threat actor model."""

from sqlalchemy import Column, DateTime, String
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.sql import func

from src.api_server.db import Base


class ThreatActor(Base):
    __tablename__ = "threat_actors"

    id = Column(UUID(as_uuid=True), primary_key=True)
    name = Column(String)
    aliases = Column(ARRAY(String))
    country_origin = Column(String)
    first_seen = Column(DateTime)
    description = Column(String)
    ttps = Column(ARRAY(String))
    known_malware = Column(ARRAY(String))
    known_infrastructure = Column(ARRAY(String))
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
