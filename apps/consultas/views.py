"""
Views for Medical Appointments.
"""

import uuid

from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import permissions, viewsets
from rest_framework.exceptions import ValidationError

from apps.consultas.models import Consulta
from apps.consultas.serializers import ConsultaSerializer


@extend_schema_view(
    list=extend_schema(
        summary="List all medical appointments",
        description="Returns a paginated list of all medical appointments. Supports filtering by profissional_id query parameter.",
        tags=["Consultas"],
    ),
    create=extend_schema(
        summary="Create a new medical appointment",
        description="Schedules a new medical appointment for a healthcare professional.",
        tags=["Consultas"],
    ),
    retrieve=extend_schema(
        summary="Get a medical appointment by ID",
        description="Returns detailed information about a specific medical appointment.",
        tags=["Consultas"],
    ),
    update=extend_schema(
        summary="Update a medical appointment",
        description="Updates all fields of an existing medical appointment.",
        tags=["Consultas"],
    ),
    partial_update=extend_schema(
        summary="Partially update a medical appointment",
        description="Updates specific fields of an existing medical appointment.",
        tags=["Consultas"],
    ),
    destroy=extend_schema(
        summary="Delete a medical appointment",
        description="Cancels/deletes a medical appointment.",
        tags=["Consultas"],
    ),
)
class ConsultaViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Consulta model.
    Provides CRUD operations for medical appointments.
    Supports filtering by profissional_id via query parameter.
    """

    serializer_class = ConsultaSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["profissional"]

    def get_queryset(self):
        """Optionally filter queryset by profissional_id."""
        queryset = Consulta.objects.select_related("profissional").all()
        profissional_id = self.request.query_params.get("profissional_id", None)
        if profissional_id:
            # Validate UUID format
            try:
                uuid.UUID(profissional_id)
            except ValueError:
                raise ValidationError({"profissional_id": ["Enter a valid UUID."]})
            queryset = queryset.filter(profissional_id=profissional_id)
        return queryset

    def get_object(self):
        """
        Override get_object to check object-level permissions on the related profissional.
        """
        obj = super().get_object()
        # Check object-level permissions on the related professional
        self.check_object_permissions(self.request, obj.profissional)
        return obj
