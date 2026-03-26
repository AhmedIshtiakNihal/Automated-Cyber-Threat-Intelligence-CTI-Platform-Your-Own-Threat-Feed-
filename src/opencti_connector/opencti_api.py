"""OpenCTI GraphQL API wrapper."""

from typing import Dict
import requests

from src.config import get_config
from src.utils import setup_logging


class OpenCTIApi:
    def __init__(self) -> None:
        self.config = get_config().opencti
        self.logger = setup_logging("opencti.api")

    def create_indicator(self, indicator: Dict) -> bool:
        query = """
        mutation IndicatorAdd($input: IndicatorAddInput!) {
          indicatorAdd(input: $input) { id }
        }
        """

        payload = {
            "query": query,
            "variables": {
                "input": {
                    "name": indicator["name"],
                    "pattern": indicator["pattern"],
                    "pattern_type": "stix",
                    "description": indicator.get("description", ""),
                    "confidence": indicator.get("confidence", 50),
                }
            },
        }

        response = requests.post(
            self.config.graphql_endpoint,
            headers=self.config.api_headers,
            json=payload,
            timeout=30,
        )

        if response.status_code != 200:
            self.logger.error("OpenCTI error: %s", response.text)
            return False

        return True
