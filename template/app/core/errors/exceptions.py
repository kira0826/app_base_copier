"""Exceptions with the same meaning as JHipster's BadRequestAlertException and BusinessException."""

from rest_framework import status
from rest_framework.exceptions import APIException


class BadRequestAlertError(APIException):
    status_code = status.HTTP_400_BAD_REQUEST

    def __init__(self, message: str, entity_name: str, error_key: str) -> None:
        super().__init__(detail=message)
        self.message = message
        self.entity_name = entity_name
        self.error_key = error_key


class BusinessError(APIException):
    status_code = status.HTTP_400_BAD_REQUEST

    def __init__(self, message: str) -> None:
        super().__init__(detail=message)
        self.message = message
