"""OpenCTI connector main."""

import json
from sqlalchemy import text

from src.api_server.db import get_engine
from src.opencti_connector.opencti_api import OpenCTIApi
from src.opencti_connector.stix_builder import build_indicator
from src.utils import setup_logging


def main() -> None:
    logger = setup_logging("opencti.connector")
    api = OpenCTIApi()

    with get_engine().connect() as conn:
        rows = conn.execute(
            text("SELECT id, ioc_value, ioc_type, threat_score FROM iocs WHERE threat_score > 0")
        ).mappings().all()

    for ioc in rows:
        indicator = build_indicator(ioc)
        indicator_dict = json.loads(indicator.serialize())
        ok = api.create_indicator(indicator_dict)
        if ok:
            logger.info("Pushed IOC %s", ioc["ioc_value"])


if __name__ == "__main__":
    main()
