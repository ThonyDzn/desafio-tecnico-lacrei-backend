"""
Custom exception handler for consistent error responses.
"""

import logging
import re

from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import status
from rest_framework.exceptions import ValidationError as DRFValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)

# Patterns for sensitive data that should not be logged
SENSITIVE_PATTERNS = [
    (
        re.compile(r"(password|token|secret|key|auth)[\s:=]+[\w\-]+", re.IGNORECASE),
        "***REDACTED***",
    ),
    (re.compile(r"Bearer\s+[\w\-]+", re.IGNORECASE), "Bearer ***REDACTED***"),
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"), "***EMAIL***"),
]


def _sanitize_message(message: str) -> str:
    """
    Sanitize exception message to remove sensitive data before logging.
    """
    sanitized = message
    for pattern, replacement in SENSITIVE_PATTERNS:
        sanitized = pattern.sub(replacement, sanitized)
    return sanitized


def custom_exception_handler(exc, context):
    """
    Custom exception handler that provides consistent error format.
    """
    # Handle Django ValidationError before DRF's handler
    if isinstance(exc, DjangoValidationError):
        if hasattr(exc, "message_dict"):
            # Form validation errors
            errors = exc.message_dict
        elif hasattr(exc, "messages"):
            # List of messages
            errors = {"non_field_errors": exc.messages}
        else:
            # Single message
            errors = {"detail": [str(exc)]}
        return Response(
            {"errors": errors, "message": "Validation error", "status_code": 400},
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Handle DRF ValidationError (from serializers)
    if isinstance(exc, DRFValidationError):
        return Response(
            {"errors": exc.detail, "message": "Validation error", "status_code": 400},
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Call REST framework's default exception handler
    response = exception_handler(exc, context)

    if response is not None:
        # Log the error with context
        view = context.get("view", None)
        request = context.get("request", None)

        # Sanitize exception message to prevent sensitive data leakage
        exc_message = _sanitize_message(str(exc))

        logger.error(
            f"API Error: {exc.__class__.__name__} - {exc_message}",
            extra={
                "view": view.__class__.__name__ if view else "Unknown",
                "method": request.method if request else "Unknown",
                "path": request.path if request else "Unknown",
                "status_code": response.status_code,
            },
        )

        # Standardize error response format
        if isinstance(response.data, dict):
            # For validation errors, keep the field-specific format
            if any(isinstance(v, list) for v in response.data.values()):
                response.data = {"errors": response.data, "message": "Validation error"}
            else:
                response.data = {
                    "error": response.data.get("detail", str(exc)),
                    "message": "An error occurred",
                }
        elif isinstance(response.data, list):
            response.data = {"errors": response.data, "message": "Validation error"}
        else:
            response.data = {
                "error": str(response.data),
                "message": "An error occurred",
            }

        # Add status code to response for client handling
        response.data["status_code"] = response.status_code

    return response
