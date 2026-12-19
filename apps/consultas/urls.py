"""
URL configuration for Consultas app.
"""

from django.urls import path

from apps.consultas.views import ConsultaViewSet

urlpatterns = [
    path(
        "",
        ConsultaViewSet.as_view({"get": "list", "post": "create"}),
        name="consulta-list",
    ),
    path(
        "<uuid:pk>/",
        ConsultaViewSet.as_view(
            {
                "get": "retrieve",
                "put": "update",
                "patch": "partial_update",
                "delete": "destroy",
            }
        ),
        name="consulta-detail",
    ),
]
