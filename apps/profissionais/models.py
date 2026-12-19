"""
Models for Healthcare Professionals.
"""

import uuid

from django.db import models


class Profissional(models.Model):
    """
    Healthcare Professional model.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nome_social = models.CharField(max_length=255, verbose_name="Nome Social")
    profissao = models.CharField(max_length=255, verbose_name="Profissão")
    endereco = models.TextField(verbose_name="Endereço")
    contato = models.CharField(max_length=255, verbose_name="Contato")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")

    class Meta:
        db_table = "profissionais_profissional"
        ordering = ["-created_at"]
        verbose_name = "Profissional"
        verbose_name_plural = "Profissionais"
        indexes = [
            models.Index(fields=["-created_at"], name="profissional_created_idx"),
        ]

    def __str__(self):
        return self.nome_social
