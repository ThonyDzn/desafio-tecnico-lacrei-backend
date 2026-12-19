"""
Health check and core views.
"""

from django.db import connections
from django.db.utils import OperationalError
from drf_spectacular.utils import extend_schema
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


@extend_schema(exclude=True)
@api_view(["GET"])
@permission_classes([AllowAny])
def health_check(request):
    """
    Health check endpoint for Docker/load balancer.
    Returns 200 if database is accessible.
    """
    try:
        connections["default"].ensure_connection()
        db_status = "healthy"
    except OperationalError:
        db_status = "unhealthy"

    return Response(
        {
            "status": "healthy" if db_status == "healthy" else "degraded",
            "database": db_status,
        }
    )
