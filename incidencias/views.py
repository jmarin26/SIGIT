
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST

from .models import (
    Incidencia,
    EstadoTicket,
    Categoria,
    Prioridad,
)

from django.shortcuts import redirect
from django.db import transaction
from django.contrib.auth.decorators import permission_required

from .forms import IncidenciaForm
from .models import HistorialEstado, EstadoTicket

from django.core.exceptions import PermissionDenied
from django.utils import timezone

from .forms import GestionIncidenciaForm
from .forms import InformeIntervencionForm
from .models import InformeIntervencion
from .models import AvisoVencimiento





@login_required(login_url="login")
def listado_incidencias(request):

    incidencias = Incidencia.objects.select_related(
        "prioridad",
        "categoria",
        "tecnico",
        "solicitante",
        "sede",
    ).order_by("-fecha_apertura")

    if not request.user.is_superuser:
        incidencias = incidencias.filter(
            Q(solicitante=request.user) |
            Q(tecnico=request.user)
        )

    categorias = list(Categoria.objects.order_by("nombre"))
    prioridades = list(Prioridad.objects.order_by("orden"))

    busqueda = request.GET.get("q", "").strip()
    estado = request.GET.get("estado", "")
    prioridad = request.GET.get("prioridad", "")
    categoria = request.GET.get("categoria", "")

    if busqueda:
        incidencias = incidencias.filter(
            Q(asunto__icontains=busqueda) |
            Q(descripcion__icontains=busqueda)
        )

    if estado in EstadoTicket.values:
        incidencias = incidencias.filter(estado=estado)

    if prioridad in [str(p.pk) for p in prioridades]:
        incidencias = incidencias.filter(
            prioridad_id=prioridad
        )

    if categoria in [str(c.pk) for c in categorias]:
        incidencias = incidencias.filter(
            categoria_id=categoria
        )

    contexto = {
        "incidencias": incidencias,
        "estados": EstadoTicket.choices,
        "prioridades": prioridades,
        "categorias": categorias,
        "busqueda": busqueda,
        "estado_seleccionado": estado,
        "prioridad_seleccionada": prioridad,
        "categoria_seleccionada": categoria,
    }

    return render(
        request,
        "incidencias/listado.html",
        contexto
    )

@login_required(login_url="login")
def detalle_incidencia(request, id_ticket):

    incidencias = Incidencia.objects.all()

    if not request.user.is_superuser:
        incidencias = incidencias.filter(
            Q(solicitante=request.user) |
            Q(tecnico=request.user)
        )

    incidencia = get_object_or_404(
        incidencias,
        id_ticket=id_ticket
    )

    contexto = {
        "incidencia": incidencia,
        "historial": incidencia.historial.order_by("-fecha_hora"),
        "intervenciones": incidencia.intervenciones.order_by("-fecha_hora"),
    }

    return render(
        request,
        "incidencias/detalle.html",
        contexto
    )


@login_required(login_url="login")
@permission_required(
    "incidencias.add_incidencia",
    raise_exception=True
)
@transaction.atomic
def crear_incidencia(request):

    if request.method == "POST":

        formulario = IncidenciaForm(request.POST)

        if formulario.is_valid():

            incidencia = formulario.save(commit=False)
            incidencia.solicitante = request.user
            incidencia.estado = EstadoTicket.ABIERTO
            incidencia.save()

            HistorialEstado.objects.create(
                incidencia=incidencia,
                estado_anterior="",
                estado_nuevo=incidencia.estado,
                autor=request.user,
            )

            return redirect(
                "incidencia_detalle",
                id_ticket=incidencia.id_ticket
            )

    else:
        formulario = IncidenciaForm()

    return render(
        request,
        "incidencias/crear.html",
        {"formulario": formulario}
    )

@login_required(login_url="login")
@permission_required(
    "incidencias.change_incidencia",
    raise_exception=True
)
@transaction.atomic
def editar_incidencia(request, id_ticket):

    incidencias = Incidencia.objects.all()

    if request.method == "POST":
        incidencias = incidencias.select_for_update()

    incidencia = get_object_or_404(
        incidencias,
        id_ticket=id_ticket
    )

    if incidencia.estado == EstadoTicket.ANULADO:
        raise PermissionDenied(
            "No se puede modificar una incidencia anulada."
        )

    if not request.user.is_superuser:
        if incidencia.tecnico_id != request.user.pk:
            raise PermissionDenied

    estado_anterior = incidencia.estado

    if request.method == "POST":

        formulario = GestionIncidenciaForm(
            request.POST,
            instance=incidencia,
            usuario=request.user
        )

        if formulario.is_valid():

            incidencia = formulario.save(commit=False)

            if estado_anterior != incidencia.estado:

                if incidencia.estado == EstadoTicket.CERRADO:
                    incidencia.fecha_cierre = timezone.now()

                else:
                    incidencia.fecha_cierre = None

            incidencia.save()

            if incidencia.estado in [
                EstadoTicket.RESUELTO,
                EstadoTicket.CERRADO,
            ]:
                AvisoVencimiento.objects.filter(
                    incidencia=incidencia,
                    atendido=False,
                ).update(atendido=True)

            if estado_anterior != incidencia.estado:

                HistorialEstado.objects.create(
                    incidencia=incidencia,
                    estado_anterior=estado_anterior,
                    estado_nuevo=incidencia.estado,
                    autor=request.user,
                )

            return redirect(
                "incidencia_detalle",
                id_ticket=incidencia.id_ticket
            )

    else:

        formulario = GestionIncidenciaForm(
            instance=incidencia,
            usuario=request.user
        )

    return render(
        request,
        "incidencias/editar.html",
        {
            "formulario": formulario,
            "incidencia": incidencia,
        }
    )

@login_required(login_url="login")
@permission_required(
    "incidencias.add_informeintervencion",
    raise_exception=True
)
@transaction.atomic
def crear_intervencion(request, id_ticket):

    incidencias = Incidencia.objects.all()

    if request.method == "POST":
        incidencias = incidencias.select_for_update()

    incidencia = get_object_or_404(
        incidencias,
        id_ticket=id_ticket,
        tecnico=request.user
    )

    if incidencia.estado in [
        EstadoTicket.CERRADO,
        EstadoTicket.ANULADO,
    ]:
        raise PermissionDenied(
            "No se pueden registrar intervenciones "
            "en incidencias cerradas o anuladas."
        )

    if request.method == "POST":

        formulario = InformeIntervencionForm(request.POST)

        if formulario.is_valid():

            informe = formulario.save(commit=False)
            informe.incidencia = incidencia
            informe.tecnico = request.user
            informe.save()

            return redirect(
                "incidencia_detalle",
                id_ticket=incidencia.id_ticket
            )

    else:
        formulario = InformeIntervencionForm()

    contexto = {
        "formulario": formulario,
        "incidencia": incidencia,
    }

    return render(
        request,
        "incidencias/intervencion.html",
        contexto
    )

@login_required(login_url="login")
@permission_required(
    "incidencias.view_informeintervencion",
    raise_exception=True
)
def listado_intervenciones(request):

    intervenciones = InformeIntervencion.objects.select_related(
        "incidencia",
        "tecnico",
    ).order_by("-fecha_hora")

    if not request.user.is_superuser:
        intervenciones = intervenciones.filter(
            Q(incidencia__solicitante=request.user) |
            Q(incidencia__tecnico=request.user)
        )

    busqueda = request.GET.get("q", "").strip()

    if busqueda:
        intervenciones = intervenciones.filter(
            Q(incidencia__asunto__icontains=busqueda) |
            Q(diagnostico__icontains=busqueda) |
            Q(actuaciones__icontains=busqueda) |
            Q(solucion__icontains=busqueda)
        )

    contexto = {
        "intervenciones": intervenciones,
        "busqueda": busqueda,
    }

    return render(
        request,
        "incidencias/intervenciones.html",
        contexto
    )

@login_required(login_url="login")
@permission_required(
    "incidencias.change_informeintervencion",
    raise_exception=True
)
@transaction.atomic
def editar_intervencion(request, pk):

    informes = InformeIntervencion.objects.select_related(
        "incidencia", "tecnico"
    )

    if request.method == "POST":
        informes = informes.select_for_update()

    informe = get_object_or_404(informes, pk=pk)

    if not request.user.is_superuser:
        if (
            informe.tecnico_id != request.user.pk
            or informe.incidencia.tecnico_id != request.user.pk
        ):
            raise PermissionDenied(
                "No tienes permiso para modificar este parte."
            )

    if informe.incidencia.estado not in [
        EstadoTicket.ABIERTO,
        EstadoTicket.EN_PROGRESO,
    ]:
        raise PermissionDenied(
            "No se pueden modificar partes de incidencias "
            "resueltas, cerradas o anuladas."
        )

    if request.method == "POST":
        formulario = InformeIntervencionForm(
            request.POST,
            instance=informe
        )

        if formulario.is_valid():
            if formulario.has_changed():
                parte = formulario.save(commit=False)
                parte.fecha_modificacion = timezone.now()
                parte.modificado_por = request.user
                parte.save()

            return redirect(
                "incidencia_detalle",
                id_ticket=informe.incidencia_id
            )
    else:
        formulario = InformeIntervencionForm(instance=informe)

    return render(
        request,
        "incidencias/editar_intervencion.html",
        {
            "formulario": formulario,
            "informe": informe,
            "incidencia": informe.incidencia,
        }
    )

@login_required(login_url="login")
@permission_required(
    "incidencias.change_incidencia",
    raise_exception=True
)
@require_POST
@transaction.atomic
def anular_incidencia(request, id_ticket):

    incidencia = get_object_or_404(
        Incidencia.objects.select_for_update(),
        id_ticket=id_ticket
    )

    # Comprobar permisos
    if not request.user.is_superuser:
        if incidencia.tecnico_id != request.user.pk:
            raise PermissionDenied(
                "No tienes permiso para anular esta incidencia."
            )

    # Solo se pueden anular incidencias activas
    if incidencia.estado not in [
        EstadoTicket.ABIERTO,
        EstadoTicket.EN_PROGRESO,
    ]:
        raise PermissionDenied(
            "Esta incidencia no se puede anular."
        )

    estado_anterior = incidencia.estado

    # Anulación lógica
    incidencia.estado = EstadoTicket.ANULADO
    incidencia.fecha_cierre = None
    incidencia.save(
        update_fields=["estado", "fecha_cierre"]
    )

    # Registrar la operación
    HistorialEstado.objects.create(
        incidencia=incidencia,
        estado_anterior=estado_anterior,
        estado_nuevo=EstadoTicket.ANULADO,
        autor=request.user,
    )

    # Desactivar los avisos pendientes
    AvisoVencimiento.objects.filter(
        incidencia=incidencia,
        atendido=False,
    ).update(atendido=True)

    return redirect(
        "incidencia_detalle",
        id_ticket=incidencia.id_ticket
    )