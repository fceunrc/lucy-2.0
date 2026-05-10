# By Carlos Dagorret (c) - 2026
"""Dashboard models."""

from __future__ import annotations

import re

from django.core.exceptions import ValidationError
from django.db import models


class SystemConfig(models.Model):
    """Configuration for username/account-id generation per service.

    Examples:
        Teams:
            prefix='a', variable='dni', suffix='@eco.unrc.edu.ar'
            -> a20123123@eco.unrc.edu.ar
        Moodle:
            prefix='a', variable='dni', suffix=''
            -> a20123123
    """

    SERVICE_TEAMS = "teams"
    SERVICE_MOODLE = "moodle"
    SERVICE_CHOICES = [
        (SERVICE_TEAMS, "Teams"),
        (SERVICE_MOODLE, "Moodle"),
    ]

    VARIABLE_DNI = "dni"
    VARIABLE_NOMBRE = "nombre"
    VARIABLE_EMAIL_PERSONAL = "email_personal"
    VARIABLE_CHOICES = [
        (VARIABLE_DNI, "dni"),
        (VARIABLE_NOMBRE, "nombre"),
        (VARIABLE_EMAIL_PERSONAL, "email_personal"),
    ]

    service = models.CharField(
        max_length=16,
        choices=SERVICE_CHOICES,
        help_text="Servicio al que aplica esta configuración.",
    )
    prefix = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="Prefijo opcional. Solo letras y números.",
    )
    variable = models.CharField(
        max_length=32,
        choices=VARIABLE_CHOICES,
        help_text="Atributo de Person que se usará para generar account_id.",
    )
    suffix = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Sufijo opcional. Solo letras, números, @ y .",
    )
    domain = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Para Teams (usado en suffix). Para Moodle no aplica.",
    )

    class Meta:
        unique_together = [("service",)]
        verbose_name_plural = "System configurations"

    def __str__(self) -> str:
        return (
            f"{self.get_service_display()}: "
            f"{self.prefix or ''}[{self.variable}]{self.suffix or ''}"
        )

    def clean(self) -> None:
        """Validate prefix, variable, suffix and domain format constraints."""
        super().clean()
        self.validate_format()

    def validate_format(self) -> None:
        """Validate all configurable string patterns."""
        if self.prefix:
            if len(self.prefix) > 50 or not re.fullmatch(r"[a-zA-Z0-9]+", self.prefix):
                raise ValidationError(
                    {"prefix": "Prefijo solo puede contener letras y números"}
                )

        if not self.variable:
            raise ValidationError({"variable": "Variable es obligatoria"})

        valid_variables = {choice for choice, _ in self.VARIABLE_CHOICES}
        if self.variable not in valid_variables:
            raise ValidationError({"variable": "Variable inválida"})

        if self.suffix:
            if len(self.suffix) > 255 or not re.fullmatch(r"[a-zA-Z0-9@.]+", self.suffix):
                raise ValidationError(
                    {"suffix": "Sufijo solo puede contener letras, números, @ y ."}
                )

        if self.domain:
            if len(self.domain) > 255 or not re.fullmatch(r"[a-zA-Z0-9.]+", self.domain):
                raise ValidationError({"domain": "Dominio inválido"})

    def generate_account_id(self, person) -> str:
        """Generate account_id from person using prefix, variable and suffix.

        Args:
            person: object with dni, nombre and email_personal attributes.
        """
        if self.variable == self.VARIABLE_DNI:
            var_value = person.dni
        elif self.variable == self.VARIABLE_NOMBRE:
            var_value = person.nombre.lower().replace(" ", ".")
        else:
            var_value = person.email_personal.lower()

        return f"{self.prefix or ''}{var_value}{self.suffix or ''}"
