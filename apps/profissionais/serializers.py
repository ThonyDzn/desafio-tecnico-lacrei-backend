"""
Serializers for Healthcare Professionals.
"""

from rest_framework import serializers

from apps.profissionais.models import Profissional


class ProfissionalSerializer(serializers.ModelSerializer):
    """
    Serializer for Profissional model.
    """

    class Meta:
        model = Profissional
        fields = [
            "id",
            "nome_social",
            "profissao",
            "endereco",
            "contato",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_nome_social(self, value):
        """Validate and clean nome_social."""
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Nome social é obrigatório.")
        return value

    def validate_profissao(self, value):
        """Validate and clean profissao."""
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Profissão é obrigatória.")
        return value

    def validate_endereco(self, value):
        """Validate and clean endereco."""
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Endereço é obrigatório.")
        return value

    def validate_contato(self, value):
        """Validate and clean contato."""
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Contato é obrigatório.")
        return value
