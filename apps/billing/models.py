import datetime as dt
from decimal import ROUND_HALF_UP, Decimal

from django.conf import settings
from django.db import models

from apps.accounts.models import Vadybininkas
from apps.orders.models import Uzsakymas

CENTAS = Decimal("0.01")


def israsyti_sumas(bendra_kaina: Decimal) -> tuple[Decimal, Decimal]:
    """Užsakymo bendra kaina (su PVM) -> (suma be PVM, PVM suma)."""
    tarifas = Decimal(str(settings.PVM_TARIFAS))
    suma = (bendra_kaina / (1 + tarifas)).quantize(CENTAS, rounding=ROUND_HALF_UP)
    return suma, bendra_kaina - suma


class Saskaita(models.Model):
    class Busena(models.TextChoices):
        NEAPMOKETA = "neapmoketa", "Neapmokėta"
        APMOKETA = "apmoketa", "Apmokėta"

    # Esybių diagrama: Užsakymas 1 — apmokestinamas — 0..1 Sąskaita (UNIQUE)
    uzsakymas = models.OneToOneField(
        Uzsakymas, on_delete=models.PROTECT, related_name="saskaita"
    )
    # Vadybininkas 1 — valdo — 0..* Sąskaita (NOT NULL)
    vadybininkas = models.ForeignKey(
        Vadybininkas, on_delete=models.PROTECT, related_name="saskaitos"
    )
    israsymo_data = models.DateField("Išrašymo data", default=dt.date.today)
    apmokejimo_terminas = models.DateField("Apmokėjimo terminas")
    suma = models.DecimalField("Suma be PVM (€)", max_digits=10, decimal_places=2)
    pvm_suma = models.DecimalField("PVM suma (€)", max_digits=10, decimal_places=2)
    busena = models.CharField(
        "Būsena", max_length=16, choices=Busena.choices, default=Busena.NEAPMOKETA
    )
    # DDL: integer; Stripe ID yra tekstas (pi_...), žr. 06_projekto_priestaravimai P8
    stripe_mokejimo_id = models.CharField(
        "Stripe mokėjimo ID", max_length=255, blank=True
    )
    apmokejimo_data = models.DateField("Apmokėjimo data", null=True, blank=True)

    class Meta:
        verbose_name = "Sąskaita"
        verbose_name_plural = "Sąskaitos"
        ordering = ["-israsymo_data", "-pk"]

    def __str__(self):
        return f"Sąskaita #{self.pk}"

    @property
    def suma_su_pvm(self):
        return self.suma + self.pvm_suma

    @property
    def apmoketa(self) -> bool:
        return self.busena == self.Busena.APMOKETA

    @property
    def klientas(self):
        return self.uzsakymas.vizitas.klientas


class Mokejimas(models.Model):
    """Esybių diagrama: Sąskaita 1 — apmokama — 0..* Mokėjimas."""

    saskaita = models.ForeignKey(
        Saskaita, on_delete=models.PROTECT, related_name="mokejimai"
    )
    data = models.DateField("Data")
    suma = models.DecimalField("Suma (€)", max_digits=10, decimal_places=2)
    budas = models.CharField("Būdas", max_length=64)
    stripe_id = models.CharField("Stripe ID", max_length=255, blank=True)

    class Meta:
        verbose_name = "Mokėjimas"
        verbose_name_plural = "Mokėjimai"
        ordering = ["-data", "-pk"]

    def __str__(self):
        return f"Mokėjimas {self.suma} € ({self.data})"
