
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.db.models import Q

from incidencias.models import Incidencia, EstadoTicket


@login_required(login_url="login")
def inicio(request):

    incidencias = Incidencia.objects.all()

    if not request.user.is_superuser:
        incidencias = incidencias.filter(
            Q(solicitante=request.user) |
            Q(tecnico=request.user)
        )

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
        "ultimas_incidencias": incidencias.select_related(
            "prioridad", "tecnico"
        ).order_by("-fecha_apertura")[:5],
    }

    return render(request, "accounts/inicio.html", contexto)
