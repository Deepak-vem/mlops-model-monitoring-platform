"""Service layer: multi-feature drift + data-quality reporting."""
from __future__ import annotations
from dataclasses import asdict
from typing import Any
from .core import monitor
from .logging_config import get_logger

logger = get_logger(__name__)

class ValidationError(ValueError):
    """Raised when a request payload fails validation."""

def _validate_series(values: Any, field: str, allow_none: bool) -> list:
    if not isinstance(values, list) or not values:
        raise ValidationError(f"{field} must be a non-empty array")
    for value in values:
        if value is None and allow_none:
            continue
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValidationError(f"{field} must contain only numbers" + (" or null" if allow_none else ""))
    return values

def monitor_dataset(features: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(features, dict) or not features:
        raise ValidationError("features must be a non-empty object")
    reports, alerts = {}, []
    for name, spec in features.items():
        if not isinstance(spec, dict):
            raise ValidationError(f"features.{name} must be an object")
        reference = _validate_series(spec.get("reference"), f"features.{name}.reference", False)
        current = _validate_series(spec.get("current"), f"features.{name}.current", True)
        if all(v is None for v in current):
            raise ValidationError(f"features.{name}.current must contain at least one number")
        report = monitor([float(v) for v in reference], current)
        reports[name] = asdict(report)
        alerts.extend(f"{name}:{alert}" for alert in report.alerts)
    status = "healthy" if not alerts else "attention"
    logger.info("monitoring_complete", extra={"features": len(reports), "alerts": len(alerts)})
    return {"status": status, "features": reports, "alerts": alerts}

def run_payload(payload: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise ValidationError("payload must be a JSON object")
    return monitor_dataset(payload.get("features", {}))
