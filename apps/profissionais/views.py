"""
Views for Healthcare Professionals.
"""

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import permissions, status, viewsets
from rest_framework.response import Response

from apps.core.permissions import IsAdminOrAuthenticatedWrite
from apps.profissionais.models import Profissional
from apps.profissionais.serializers import ProfissionalSerializer


@extend_schema_view(
    list=extend_schema(
        summary="List all healthcare professionals",
        description="Returns a paginated list of all registered healthcare professionals.",
        tags=["Profissionais"],
    ),
    create=extend_schema(
        summary="Create a new healthcare professional",
        description="Registers a new healthcare professional with the provided details.",
        tags=["Profissionais"],
    ),
    retrieve=extend_schema(
        summary="Get a healthcare professional by ID",
        description="Returns detailed information about a specific healthcare professional.",
        tags=["Profissionais"],
    ),
    update=extend_schema(
        summary="Update a healthcare professional",
        description="Updates all fields of an existing healthcare professional.",
        tags=["Profissionais"],
    ),
    partial_update=extend_schema(
        summary="Partially update a healthcare professional",
        description="Updates specific fields of an existing healthcare professional.",
        tags=["Profissionais"],
    ),
    destroy=extend_schema(
        summary="Delete a healthcare professional",
        description="Deletes a healthcare professional. Fails if the professional has associated appointments.",
        tags=["Profissionais"],
    ),
)
class ProfissionalViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Profissional model.
    Provides CRUD operations for healthcare professionals.
    """

    queryset = Profissional.objects.all()
    serializer_class = ProfissionalSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminOrAuthenticatedWrite]

    def destroy(self, request, *args, **kwargs):
        """
        Override destroy to handle ProtectedError with proper response.
        Uses select_for_update to prevent TOCTOU race condition.
        """
        from django.db import transaction

        with transaction.atomic():
            instance = self.get_object()
            # Lock the professional row and check for related consultas atomically
            locked_instance = Profissional.objects.select_for_update().get(
                pk=instance.pk
            )
            if locked_instance.consultas.exists():
                return Response(
                    {
                        "error": "Não é possível excluir profissional com consultas associadas."
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )
            locked_instance.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
