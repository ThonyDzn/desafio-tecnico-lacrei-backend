"""
URL configuration for Profissionais app.
"""

from django.urls import path

from apps.profissionais.views import ProfissionalViewSet

urlpatterns = [
    path(
        "",
        ProfissionalViewSet.as_view({"get": "list", "post": "create"}),
        name="profissional-list",
    ),
    path(
        "<uuid:pk>/",
        ProfissionalViewSet.as_view(
            {
                "get": "retrieve",
                "put": "update",
                "patch": "partial_update",
                "delete": "destroy",
            }
        ),
        name="profissional-detail",
    ),
]
