from django.contrib.auth.decorators import (
    login_required,
    permission_required,
)
from django.shortcuts import render

from .models import Empresa, Sede


@login_required(login_url="login")
@permission_required(
    (
        "organizacion.view_empresa",
        "organizacion.view_sede",
    ),
    raise_exception=True
)
def listado_organizacion(request):

    empresas = Empresa.objects.order_by("razon_social")

    sedes = Sede.objects.select_related(
        "empresa"
    ).order_by("empresa__razon_social", "nombre")

    contexto = {
        "empresas": empresas,
        "sedes": sedes,
    }

    return render(
        request,
        "organizacion/listado.html",
        contexto
    )