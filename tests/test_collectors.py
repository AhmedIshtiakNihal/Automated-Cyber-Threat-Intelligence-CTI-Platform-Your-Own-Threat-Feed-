"""Unit tests for collectors."""

from src.collection_service.collectors.base import BaseCollector


class DummyCollector(BaseCollector):
    source_name = "dummy"

    def fetch(self):
        return [{"value": "example.com", "type": "domain"}]

    def parse(self, raw_data):
        return [self.normalize_ioc("example.com", "domain")]


def test_normalize_ioc_hash():
    collector = DummyCollector()
    iocs = collector.run()
    assert iocs[0]["ioc_hash"]
    assert len(iocs[0]["ioc_hash"]) == 64
