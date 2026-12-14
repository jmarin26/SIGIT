from django import forms
from django.utils import timezone

from .models import Incidencia, Categoria
from django.contrib.auth import get_user_model

from .models import InformeIntervencion

class IncidenciaForm(forms.ModelForm):

    class Meta:
        model = Incidencia

        fields = [
            "asunto",
            "descripcion",
            "sede",
            "categoria",
            "prioridad",
            "fecha_vencimiento",
        ]

        labels = {
            "asunto": "Asunto",
            "descripcion": "Descripción",
            "sede": "Sede",
            "categoria": "Categoría",
            "prioridad": "Prioridad",
            "fecha_vencimiento": "Fecha de vencimiento",
        }

        widgets = {
            "descripcion": forms.Textarea(attrs={"rows": 5}),
            "fecha_vencimiento": forms.DateTimeInput(
                attrs={"type": "datetime-local"}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["categoria"].queryset = (
            Categoria.objects.filter(activo=True)
        )

        for campo in self.fields.values():
            campo.widget.attrs["class"] = "campo-filtro"

    def clean_fecha_vencimiento(self):
        fecha = self.cleaned_data.get("fecha_vencimiento")

        if fecha and fecha < timezone.now():
            raise forms.ValidationError(
                "La fecha de vencimiento no puede ser anterior a la actual."
            )

        return fecha

class GestionIncidenciaForm(forms.ModelForm):

    class Meta:
        model = Incidencia

        fields = [
            "asunto",
            "descripcion",
            "sede",
            "categoria",
            "prioridad",
            "tecnico",
            "estado",
        ]

        labels = {
            "asunto": "Asunto",
            "descripcion": "Descripción",
            "sede": "Sede",
            "categoria": "Categoría",
            "prioridad": "Prioridad",
            "tecnico": "Técnico asignado",
            "estado": "Estado de la incidencia",
        }

        widgets = {
            "descripcion": forms.Textarea(
                attrs={"rows": 5}
            ),
        }

    def __init__(self, *args, usuario=None, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["tecnico"].queryset = (
            get_user_model().objects.filter(
                is_active=True,
                groups__name="Tecnicos"
            ).distinct().order_by("username")
        )

        self.fields["tecnico"].required = False

        if not usuario.is_superuser:
            for campo in [
                "asunto",
                "descripcion",
                "sede",
                "categoria",
                "prioridad",
                "tecnico",
            ]:
                self.fields.pop(campo)

        for campo in self.fields.values():
            campo.widget.attrs["class"] = "campo-filtro"

class InformeIntervencionForm(forms.ModelForm):

    class Meta:
        model = InformeIntervencion

        fields = (
            "diagnostico",
            "actuaciones",
            "solucion",
        )

        labels = {
            "diagnostico": "Diagnóstico",
            "actuaciones": "Actuaciones realizadas",
            "solucion": "Solución aplicada",
        }

        widgets = {
            "diagnostico": forms.Textarea(
                attrs={"class": "campo-filtro", "rows": 4}
            ),
            "actuaciones": forms.Textarea(
                attrs={"class": "campo-filtro", "rows": 4}
            ),
            "solucion": forms.Textarea(
                attrs={"class": "campo-filtro", "rows": 4}
            ),
        }