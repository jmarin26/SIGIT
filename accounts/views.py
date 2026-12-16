
from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.db.models import Q
from django.utils import timezone

from incidencias.models import Incidencia, EstadoTicket


@login_required(login_url="login")
def inicio(request):

    incidencias = Incidencia.objects.all()

    if not request.user.is_superuser:
        incidencias = incidencias.filter(
            Q(solicitante=request.user) |
            Q(tecnico=request.user)
        )

    ahora = timezone.now()
    limite_aviso = ahora + timedelta(hours=24)

    incidencias_activas = incidencias.filter(
        estado__in=[
            EstadoTicket.ABIERTO,
            EstadoTicket.EN_PROGRESO,
        ],
        fecha_vencimiento__isnull=False,
    )

    vencidas = incidencias_activas.filter(
        fecha_vencimiento__lte=ahora
    )

    proximas_vencer = incidencias_activas.filter(
        fecha_vencimiento__gt=ahora,
        fecha_vencimiento__lte=limite_aviso,
    )

    avisos = incidencias_activas.filter(
        fecha_vencimiento__lte=limite_aviso
    ).select_related(
        "prioridad",
        "tecnico",
    ).order_by("fecha_vencimiento")

    contexto = {
        "total": incidencias.count(),

        "abiertas": incidencias.filter(
            estado=EstadoTicket.ABIERTO
        ).count(),

        "en_progreso": incidencias.filter(
            estado=EstadoTicket.EN_PROGRESO
        ).count(),

        "resueltas": incidencias.filter(
            estado=EstadoTicket.RESUELTO
        ).count(),

        "cerradas": incidencias.filter(
            estado=EstadoTicket.CERRADO
        ).count(),

        "total_vencidas": vencidas.count(),

        "total_proximas_vencer": proximas_vencer.count(),

        "avisos": avisos,

        "ahora": ahora,

        "ultimas_incidencias": incidencias.select_related(
            "prioridad", "tecnico"
        ).order_by("-fecha_apertura")[:5],
    }

    return render(request, "accounts/inicio.html", contexto)
