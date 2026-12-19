"""
API v1 URL configuration.
"""

import os

from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)
from rest_framework.permissions import IsAdminUser

from apps.core.views import health_check

# In production (DEBUG=False), restrict schema/docs to admin users
DEBUG = os.environ.get("DEBUG", "True").lower() == "true"
if DEBUG:
    schema_permissions = ()
else:
    schema_permissions = (IsAdminUser,)

urlpatterns = [
    path("health/", health_check, name="health-check"),
    path("profissionais/", include("apps.profissionais.urls")),
    path("consultas/", include("apps.consultas.urls")),
    # Schema endpoints (restricted in production)
    path(
        "schema/",
        SpectacularAPIView.as_view(permission_classes=schema_permissions),
        name="schema",
    ),
    path(
        "swagger/",
        SpectacularSwaggerView.as_view(
            url_name="schema", permission_classes=schema_permissions
        ),
        name="swagger-ui",
    ),
    path(
        "redoc/",
        SpectacularRedocView.as_view(
            url_name="schema", permission_classes=schema_permissions
        ),
        name="redoc",
    ),
]
