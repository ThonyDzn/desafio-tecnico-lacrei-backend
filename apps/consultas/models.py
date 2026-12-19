"""
Models for Medical Appointments.
"""

import uuid

from django.db import models


class Consulta(models.Model):
    """
    Medical Appointment model.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    data = models.DateField(verbose_name="Data da Consulta")
    profissional = models.ForeignKey(
        "profissionais.Profissional",
        on_delete=models.PROTECT,
        related_name="consultas",
        verbose_name="Profissional",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")

    class Meta:
        db_table = "consultas_consulta"
        ordering = ["-data", "-created_at"]
        verbose_name = "Consulta"
        verbose_name_plural = "Consultas"
        indexes = [
            models.Index(
                fields=["profissional", "-data"], name="consulta_prof_data_idx"
            ),
            models.Index(
                fields=["-data", "-created_at"], name="consulta_data_created_idx"
            ),
        ]

    def __str__(self):
        return f"Consulta {self.id} - {self.profissional.nome_social} - {self.data}"
