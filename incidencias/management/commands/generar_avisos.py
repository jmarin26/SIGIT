
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from incidencias.models import (
    Incidencia,
    EstadoTicket,
    AvisoVencimiento,
)


class Command(BaseCommand):

    help = "Genera avisos de vencimiento de incidencias pendientes."

    @transaction.atomic
    def handle(self, *args, **options):

        ahora = timezone.now()
        limite = ahora + timedelta(hours=24)

        incidencias = Incidencia.objects.select_for_update().filter(
            estado__in=[
                EstadoTicket.ABIERTO,
                EstadoTicket.EN_PROGRESO,
            ],
            fecha_vencimiento__isnull=False,
            fecha_vencimiento__lte=limite,
        )

        generados = 0
        existentes = 0

        for incidencia in incidencias:

            aviso, creado = AvisoVencimiento.objects.get_or_create(
                incidencia=incidencia,
                atendido=False,
            )

            if creado:
                generados += 1
            else:
                existentes += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Avisos generados: {generados}"
            )
        )

        self.stdout.write(
            f"Avisos pendientes existentes: {existentes}"
        )
