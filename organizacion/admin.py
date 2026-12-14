from django.contrib import admin

from .models import Empresa
from .models import Empresa, Sede


@admin.register(Empresa)
class EmpresaAdmin(admin.ModelAdmin):
    list_display = ("razon_social", "nif", "email", "activa")
    list_filter = ("activa",)
    search_fields = ("razon_social", "nif")

    def has_delete_permission(self, request, obj=None):
        return False

@admin.register(Sede)
class SedeAdmin(admin.ModelAdmin):
    list_display = ("nombre", "empresa", "direccion", "activa")
    list_filter = ("activa", "empresa")
    search_fields = ("nombre", "empresa__razon_social")

    def has_delete_permission(self, request, obj=None):
        return False
