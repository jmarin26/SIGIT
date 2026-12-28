

import uuid

from django.conf import settings
from django.db import models


class EstadoTicket(models.TextChoices):
    ABIERTO = "abierto", "Abierto"
    EN_PROGRESO = "en_progreso", "En progreso"
    RESUELTO = "resuelto", "Resuelto"
    CERRADO = "cerrado", "Cerrado"
    ANULADO = "anulado", "Anulado"


class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre


class Prioridad(models.Model):
    nombre = models.CharField(max_length=50, unique=True)
    orden = models.PositiveIntegerField(unique=True)

    def __str__(self):
        return self.nombre


class Incidencia(models.Model):
    id_ticket = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    asunto = models.CharField(max_length=200)
    descripcion = models.TextField()

    estado = models.CharField(
        max_length=20,
        choices=EstadoTicket.choices,
        default=EstadoTicket.ABIERTO
    )

    fecha_apertura = models.DateTimeField(auto_now_add=True)
    fecha_vencimiento = models.DateTimeField(null=True, blank=True)
    fecha_cierre = models.DateTimeField(null=True, blank=True)

    solicitante = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="incidencias_solicitadas"
    )

    tecnico = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="incidencias_asignadas",
        null=True,
        blank=True
    )

    sede = models.ForeignKey(
        "organizacion.Sede",
        on_delete=models.PROTECT
    )

    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT
    )

    prioridad = models.ForeignKey(
        Prioridad,
        on_delete=models.PROTECT
    )

    def __str__(self):
        return self.asunto


class HistorialEstado(models.Model):
    incidencia = models.ForeignKey(
        Incidencia,
        on_delete=models.CASCADE,
        related_name="historial"
    )

    fecha_hora = models.DateTimeField(auto_now_add=True)

    estado_anterior = models.CharField(
        max_length=20,
        choices=EstadoTicket.choices,
        blank=True
    )

    estado_nuevo = models.CharField(
        max_length=20,
        choices=EstadoTicket.choices
    )

    autor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )


class InformeIntervencion(models.Model):
    incidencia = models.ForeignKey(
        Incidencia,
        on_delete=models.CASCADE,
        related_name="intervenciones"
    )

    tecnico = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )

    fecha_hora = models.DateTimeField(auto_now_add=True)
    diagnostico = models.TextField()
    actuaciones = models.TextField()
    solucion = models.TextField(blank=True)

    fecha_modificacion = models.DateTimeField(
        null=True,
        blank=True
    )

    modificado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="intervenciones_modificadas",
        null=True,
        blank=True
    )



class AvisoVencimiento(models.Model):
    incidencia = models.ForeignKey(
        Incidencia,
        on_delete=models.CASCADE,
        related_name="avisos"
    )

    fecha_generacion = models.DateTimeField(auto_now_add=True)
    atendido = models.BooleanField(default=False)

    class Meta:
        ordering = ["-fecha_generacion"]

        verbose_name = "Aviso de vencimiento"
        verbose_name_plural = "Avisos de vencimiento"

        constraints = [
            models.UniqueConstraint(
                fields=["incidencia"],
                condition=models.Q(atendido=False),
                name="aviso_pendiente_por_incidencia"
            )
        ]

    def __str__(self):
        return f"Aviso: {self.incidencia.asunto}"
