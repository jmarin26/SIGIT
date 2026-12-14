from django.db import models

class Empresa(models.Model):
    razon_social = models.CharField("razón social", max_length=150)
    nif = models.CharField("NIF", max_length=20, blank=True)
    direccion = models.CharField("dirección", max_length=255, blank=True)
    telefono = models.CharField("teléfono", max_length=30, blank=True)
    email = models.EmailField("correo electrónico", blank=True)
    activa = models.BooleanField("activa", default=True)

    class Meta:
        verbose_name = "empresa"
        verbose_name_plural = "empresas"
        ordering = ["razon_social"]

    def __str__(self):
        return self.razon_social

class Sede(models.Model):
    empresa = models.ForeignKey(
        Empresa,
        on_delete=models.PROTECT,
        related_name="sedes",
        verbose_name="empresa",
    )
    nombre = models.CharField("nombre", max_length=150)
    direccion = models.CharField("dirección", max_length=255)
    telefono = models.CharField("teléfono", max_length=30, blank=True)
    email = models.EmailField("correo electrónico", blank=True)
    activa = models.BooleanField("activa", default=True)

    class Meta:
        verbose_name = "sede"
        verbose_name_plural = "sedes"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre
