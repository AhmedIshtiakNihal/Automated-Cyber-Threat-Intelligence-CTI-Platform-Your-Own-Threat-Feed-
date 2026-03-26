"""STIX 2.1 builder for OpenCTI indicators."""

from typing import Dict

import stix2

from src.opencti_connector.mappings import IOC_TO_PATTERN


def build_indicator(ioc: Dict[str, str]) -> stix2.Indicator:
    pattern_template = IOC_TO_PATTERN.get(ioc["ioc_type"], "[x-cti:value = '{value}']")
    pattern = pattern_template.format(value=ioc["ioc_value"])

    return stix2.Indicator(
        name=f"{ioc['ioc_type']}:{ioc['ioc_value']}",
        pattern=pattern,
        pattern_type="stix",
        description=ioc.get("description", ""),
        confidence=int(float(ioc.get("threat_score", 0)) * 10),
    )
