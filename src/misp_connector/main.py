"""MISP connector main."""

from sqlalchemy import text

from src.api_server.db import get_engine
from src.misp_connector.misp_api import MispApi
from src.utils import setup_logging


def main() -> None:
    logger = setup_logging("misp.connector")
    api = MispApi()

    with get_engine().connect() as conn:
        actors = conn.execute(text("SELECT id, name FROM threat_actors ORDER BY name")).mappings().all()

    for actor in actors:
        event = api.create_event(actor["name"])
        event_id = event.get("Event", {}).get("id") if isinstance(event, dict) else event.id

        if not event_id:
            logger.error("Failed to create event for %s", actor["name"])
            continue

        with get_engine().connect() as conn:
            indicators = conn.execute(
                text(
                    """
                    SELECT ioc_value, ioc_type
                    FROM iocs i
                    JOIN ioc_threat_actor_links l ON i.id = l.ioc_id
                    WHERE l.actor_id = :actor_id
                    """
                ),
                {"actor_id": actor["id"]},
            ).mappings().all()

        for ioc in indicators:
            attr_type = "ip-dst" if ioc["ioc_type"] in {"ip", "ipv4", "ipv6"} else "domain"
            api.add_attribute(event_id, ioc["ioc_value"], attr_type=attr_type)

        logger.info("Created MISP event for %s", actor["name"])


if __name__ == "__main__":
    main()
