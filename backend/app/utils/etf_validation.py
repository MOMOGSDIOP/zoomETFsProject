from collections.abc import Mapping
from typing import Any


def validate_etf(etf: Mapping[str, Any]) -> bool:
    required_fields = ["isin", "name", "fees", "performance_1y"]
    return all(field in etf for field in required_fields)
