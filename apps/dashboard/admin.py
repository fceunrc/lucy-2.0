# By Carlos Dagorret (c) - 2026
"""Admin for dashboard configuration models."""

from __future__ import annotations

import re

from django import forms
from django.contrib import admin
from django.core.exceptions import ValidationError

from .models import SystemConfig


class SystemConfigAdminForm(forms.ModelForm):
    class Meta:
        model = SystemConfig
        fields = "__all__"

    def clean_prefix(self):
        prefix = self.cleaned_data.get("prefix")
        if prefix and not re.fullmatch(r"[a-zA-Z0-9]+", prefix):
            raise ValidationError("Prefijo solo puede contener letras y números")
        return prefix

    def clean_suffix(self):
        suffix = self.cleaned_data.get("suffix")
        if suffix and not re.fullmatch(r"[a-zA-Z0-9@.]+", suffix):
            raise ValidationError("Sufijo solo puede contener letras, números, @ y .")
        return suffix

    def clean_domain(self):
        domain = self.cleaned_data.get("domain")
        if domain and not re.fullmatch(r"[a-zA-Z0-9.]+", domain):
            raise ValidationError("Dominio inválido")
        return domain


@admin.register(SystemConfig)
class SystemConfigAdmin(admin.ModelAdmin):
    form = SystemConfigAdminForm
    list_display = ("service", "prefix", "variable", "suffix", "domain")
    list_editable = ("prefix", "variable", "suffix", "domain")

    def get_readonly_fields(self, request, obj=None):
        readonly = list(super().get_readonly_fields(request, obj))
        if obj is not None:
            readonly.append("service")
        return readonly
