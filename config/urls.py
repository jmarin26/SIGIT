
from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from accounts.views import inicio
from incidencias.views import (
    listado_incidencias,
    detalle_incidencia,
    crear_incidencia,
    editar_incidencia,
    listado_intervenciones,
    anular_incidencia,
    editar_intervencion,
)
from incidencias.views import crear_intervencion
from organizacion.views import listado_organizacion


urlpatterns = [
    path("admin/", admin.site.urls),

    path("", inicio, name="inicio"),

    path(
        "iniciar-sesion/",
        LoginView.as_view(
            template_name="accounts/acceso.html",
            next_page="inicio",
            redirect_authenticated_user=True,
        ),
        name="login",
    ),

    path(
        "cerrar-sesion/",
        LogoutView.as_view(next_page="login"),
        name="logout",
    ),

    path(
        "incidencias/",
        listado_incidencias,
        name="incidencias_listado",
    ),

    path(
        "incidencias/<uuid:id_ticket>/",
        detalle_incidencia,
        name="incidencia_detalle",
    ),

    path(
        "incidencias/nueva/",
        crear_incidencia,
        name="incidencia_crear",
    ),

    path(
        "incidencias/<uuid:id_ticket>/editar/",
        editar_incidencia,
        name="incidencia_editar",
    ),

    path(
        "incidencias/<uuid:id_ticket>/intervencion/",
        crear_intervencion,
        name="intervencion_crear",
    ),

    path(
        "intervenciones/",
        listado_intervenciones,
        name="intervenciones_listado",
    ),

    path(
        "organizacion/",
        listado_organizacion,
        name="organizacion_listado",
    ),

    path(
        "incidencias/<uuid:id_ticket>/anular/",
        anular_incidencia,
        name="incidencia_anular",
    ),

    path(
        "intervenciones/<int:pk>/editar/",
        editar_intervencion,
        name="intervencion_editar",
    ),
]
