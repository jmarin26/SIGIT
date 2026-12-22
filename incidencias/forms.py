from django import forms
from django.utils import timezone

from .models import Incidencia, Categoria, EstadoTicket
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

    TRANSICIONES = {
        EstadoTicket.ABIERTO: [
            EstadoTicket.EN_PROGRESO,
        ],
        EstadoTicket.EN_PROGRESO: [
            EstadoTicket.RESUELTO,
        ],
        EstadoTicket.RESUELTO: [
            EstadoTicket.CERRADO,
        ],
        EstadoTicket.CERRADO: [],
        EstadoTicket.ANULADO: [],
    }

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

        self.estado_anterior = self.instance.estado

        self.fields["tecnico"].queryset = (
            get_user_model().objects.filter(
                is_active=True,
                groups__name="Tecnicos"
            ).distinct().order_by("username")
        )

        self.fields["tecnico"].required = False

        if usuario is None or not usuario.is_superuser:
            for campo in [
                "asunto",
                "descripcion",
                "sede",
                "categoria",
                "prioridad",
                "tecnico",
            ]:
                self.fields.pop(campo)

        estados_permitidos = [
            self.estado_anterior,
            *self.TRANSICIONES.get(
                self.estado_anterior, []
            ),
        ]

        self.fields["estado"].choices = [
            (valor, etiqueta)
            for valor, etiqueta in EstadoTicket.choices
            if valor in estados_permitidos
        ]

        for campo in self.fields.values():
            campo.widget.attrs["class"] = "campo-filtro"

    def clean_estado(self):

        estado_nuevo = self.cleaned_data["estado"]

        if estado_nuevo == self.estado_anterior:
            return estado_nuevo

        transiciones_permitidas = self.TRANSICIONES.get(
            self.estado_anterior, []
        )

        if estado_nuevo not in transiciones_permitidas:
            raise forms.ValidationError(
                "La transición de estado no está permitida."
            )

        if estado_nuevo == EstadoTicket.RESUELTO:

            existe_solucion = (
                self.instance.intervenciones.filter(
                    solucion__regex=r"\S"
                ).exists()
            )

            if not existe_solucion:
                raise forms.ValidationError(
                    "Para resolver la incidencia debes registrar "
                    "previamente un informe de intervención "
                    "con la solución aplicada."
                )

        return estado_nuevo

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