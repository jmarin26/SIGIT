
from django.contrib import admin
from django.db import transaction

from .models import (
    Categoria,
    Prioridad,
    Incidencia,
    HistorialEstado,
    InformeIntervencion,
    AvisoVencimiento,
)


@admin.register(Incidencia)
class IncidenciaAdmin(admin.ModelAdmin):
    list_display = (
        "asunto",
        "estado",
        "prioridad",
        "solicitante",
        "tecnico",
        "fecha_apertura",
    )

    list_filter = ("estado", "prioridad", "categoria")
    search_fields = ("asunto", "descripcion")
    readonly_fields = ("id_ticket", "fecha_apertura")

    @transaction.atomic
    def save_model(self, request, obj, form, change):
        estado_anterior = ""

        if change:
            incidencia_anterior = (
                Incidencia.objects.select_for_update()
                .get(pk=obj.pk)
            )
            estado_anterior = incidencia_anterior.estado

        super().save_model(request, obj, form, change)

        if not change or estado_anterior != obj.estado:
            HistorialEstado.objects.create(
                incidencia=obj,
                estado_anterior=estado_anterior,
                estado_nuevo=obj.estado,
                autor=request.user,
            )


@admin.register(HistorialEstado)
class HistorialEstadoAdmin(admin.ModelAdmin):
    list_display = (
        "incidencia",
        "estado_anterior",
        "estado_nuevo",
        "autor",
        "fecha_hora",
    )

    list_filter = ("estado_anterior", "estado_nuevo")
    search_fields = ("incidencia__asunto", "autor__username")
    readonly_fields = ("fecha_hora",)
    ordering = ("-fecha_hora",)


admin.site.register(Categoria)
admin.site.register(Prioridad)
admin.site.register(InformeIntervencion)
admin.site.register(AvisoVencimiento)
