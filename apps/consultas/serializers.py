"""
Serializers for Medical Appointments.
"""

from rest_framework import serializers

from apps.consultas.models import Consulta
from apps.profissionais.models import Profissional


class ConsultaSerializer(serializers.ModelSerializer):
    """
    Serializer for Consulta model.
    """

    profissional = serializers.PrimaryKeyRelatedField(
        queryset=Profissional.objects.all()
    )

    class Meta:
        model = Consulta
        fields = ["id", "data", "profissional", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]

    def to_representation(self, instance):
        """Convert profissional UUID to string in response."""
        representation = super().to_representation(instance)
        representation["profissional"] = str(instance.profissional.id)
        return representation

    def validate_data(self, value):
        """Validate data field."""
        if not value:
            raise serializers.ValidationError("Data da consulta é obrigatória.")
        return value
