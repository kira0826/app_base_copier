"""Port of HeaderUtil: alert headers the SPA turns into toasts."""

from typing import Literal

from config.project import APP_NAME


def alert_headers(action: Literal["created", "updated", "deleted"], entity_name: str, entity_id: str) -> dict[str, str]:
    return {f"X-{APP_NAME}-alert": f"{APP_NAME}.{entity_name}.{action}", f"X-{APP_NAME}-params": entity_id}


def failure_alert_headers(entity_name: str, error_key: str) -> dict[str, str]:
    return {f"X-{APP_NAME}-error": f"error.{error_key}", f"X-{APP_NAME}-params": entity_name}
