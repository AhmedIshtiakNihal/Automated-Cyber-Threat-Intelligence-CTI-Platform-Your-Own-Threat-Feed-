"""PyMISP wrapper."""

from pymisp import ExpandedPyMISP, MISPEvent, MISPAttribute

from src.config import get_config
from src.utils import setup_logging


class MispApi:
    def __init__(self) -> None:
        cfg = get_config().misp
        self.logger = setup_logging("misp.api")
        self.client = ExpandedPyMISP(cfg.base_url, cfg.api_key, ssl=cfg.verify_ssl)

    def create_event(self, name: str) -> MISPEvent:
        event = MISPEvent()
        event.info = name
        event.distribution = 1
        event.threat_level_id = 2
        event.analysis = 0
        return self.client.add_event(event)

    def add_attribute(self, event_id: str, value: str, category: str = "Network activity", attr_type: str = "ip-dst") -> None:
        attribute = MISPAttribute()
        attribute.category = category
        attribute.type = attr_type
        attribute.value = value
        self.client.add_attribute(event_id, attribute)
