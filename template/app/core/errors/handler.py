"""RFC 7807 problem+json responses with the same fields as JHipster's ExceptionTranslator."""

import logging
from http import HTTPStatus
from typing import Any

from django.conf import settings
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler

from app.core.errors.alerts import failure_alert_headers
from app.core.errors.exceptions import BadRequestAlertError, BusinessError

logger = logging.getLogger("app.core.errors")

PROBLEM_BASE_URL = "https://www.jhipster.tech/problem"
DEFAULT_TYPE = f"{PROBLEM_BASE_URL}/problem-with-message"
CONSTRAINT_VIOLATION_TYPE = f"{PROBLEM_BASE_URL}/constraint-violation"
ERR_VALIDATION = "error.validation"
CONTENT_TYPE = "application/problem+json"

FIELD_MESSAGES = {
    "required": "NotNull",
    "null": "NotNull",
    "blank": "NotBlank",
    "max_length": "Size",
    "min_length": "Size",
    "max_value": "Max",
    "min_value": "Min",
    "invalid": "Pattern",
}


def _title(status_code: int) -> str:
    try:
        return HTTPStatus(status_code).phrase
    except ValueError:
        return "Error"


def _object_name(view: Any) -> str:
    name = getattr(view, "object_name", None)
    if name:
        return str(name)
    queryset = getattr(view, "queryset", None)
    if queryset is not None:
        return str(queryset.model._meta.model_name)
    return "object"


def _message(code: Any) -> str:
    return FIELD_MESSAGES.get(str(code), str(code))


def _field_errors(codes: Any, object_name: str, prefix: str = "") -> list[dict[str, str]]:
    errors: list[dict[str, str]] = []
    if isinstance(codes, dict):
        for field, value in codes.items():
            errors += _field_errors(value, object_name, f"{prefix}{field}" if not prefix else f"{prefix}.{field}")
    elif isinstance(codes, list):
        for value in codes:
            if isinstance(value, (dict, list)):
                errors += _field_errors(value, object_name, prefix)
            else:
                errors.append({"objectName": object_name, "field": prefix, "message": _message(value)})
    else:
        errors.append({"objectName": object_name, "field": prefix, "message": _message(codes)})
    return errors


def problem_exception_handler(exc: Exception, context: dict[str, Any]) -> Response | None:
    request = context.get("request")
    path = request.path if request is not None else "about:blank"
    response = exception_handler(exc, context)

    if response is None:
        logger.exception("Unhandled error on %s", path)
        detail = "Internal server error" if settings.DJANGO_ENV != "dev" else str(exc)
        body: dict[str, Any] = {
            "type": DEFAULT_TYPE,
            "title": _title(500),
            "status": 500,
            "detail": detail,
            "path": path,
            "message": "error.http.500",
        }
        return Response(body, status=500, content_type=CONTENT_TYPE)

    status_code = response.status_code
    body = {"type": DEFAULT_TYPE, "title": _title(status_code), "status": status_code, "path": path}
    headers: dict[str, str] = {}

    if isinstance(exc, ValidationError):
        body.update(
            type=CONSTRAINT_VIOLATION_TYPE,
            title="Method argument not valid",
            detail="Validation failed",
            message=ERR_VALIDATION,
            fieldErrors=_field_errors(exc.get_codes(), _object_name(context.get("view"))),
        )
    elif isinstance(exc, BadRequestAlertError):
        body.update(detail=exc.message, message=f"error.{exc.error_key}", params=exc.entity_name)
        headers = failure_alert_headers(exc.entity_name, exc.error_key)
    elif isinstance(exc, BusinessError):
        body.update(detail=exc.message, message=f"error.http.{status_code}")
    else:
        raw = response.data.get("detail") if isinstance(response.data, dict) else None
        body.update(detail=str(raw) if raw is not None else _title(status_code), message=f"error.http.{status_code}")

    problem = Response(body, status=status_code, content_type=CONTENT_TYPE)
    for name, value in response.items():
        if name.lower() != "content-type":
            problem[name] = value
    for name, value in headers.items():
        problem[name] = value
    return problem
