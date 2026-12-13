"""Sąskaita ir Mokėjimas – DDL lentelės (``DB/script.ddl``, ``managed = False``)."""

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

    id = models.AutoField(primary_key=True, db_column="id_saskaita")
    # Esybių diagrama: Užsakymas 1 — apmokestinamas — 0..1 Sąskaita (UNIQUE)
    uzsakymas = models.OneToOneField(
        Uzsakymas,
        on_delete=models.PROTECT,
        related_name="saskaita",
        db_column="fk_uzsakymasid_uzsakymas",
    )
    # Vadybininkas 1 — išrašo — 0..* Sąskaita (NOT NULL)
    vadybininkas = models.ForeignKey(
        Vadybininkas,
        on_delete=models.PROTECT,
        related_name="saskaitos",
        db_column="fk_vadybininkasid_naudotojas",
    )
    israsymo_data = models.DateField(
        "Išrašymo data", default=dt.date.today, db_column="israsymodata"
    )
    apmokejimo_terminas = models.DateField(
        "Apmokėjimo terminas", db_column="apmokejimoterminas"
    )
    suma = models.DecimalField(
        "Suma be PVM (€)", max_digits=10, decimal_places=2, db_column="suma"
    )
    pvm_suma = models.DecimalField(
        "PVM suma (€)", max_digits=10, decimal_places=2, db_column="pvmsuma"
    )
    busena = models.CharField(
        "Būsena",
        max_length=20,
        choices=Busena.choices,
        default=Busena.NEAPMOKETA,
        db_column="busena",
    )
    apmokejimo_data = models.DateField(
        "Apmokėjimo data", null=True, blank=True, db_column="apmokejimodata"
    )

    class Meta:
        managed = False
        db_table = "saskaita"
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

    @property
    def stripe_mokejimo_id(self) -> str | None:
        """Stripe mokėjimo ID – DDL jį laiko Mokėjimo įraše (``stripeId``)."""
        mokejimas = (
            Mokejimas.objects.filter(saskaita=self)
            .exclude(stripe_id__isnull=True)
            .exclude(stripe_id="")
            .order_by("-data", "-pk")
            .first()
        )
        return mokejimas.stripe_id if mokejimas else None


class Mokejimas(models.Model):
    """Esybių diagrama: Sąskaita 1 — apmokama — 0..* Mokėjimas."""

    id = models.AutoField(primary_key=True, db_column="id_mokejimas")
    saskaita = models.ForeignKey(
        Saskaita,
        on_delete=models.PROTECT,
        related_name="mokejimai",
        db_column="fk_saskaitaid_saskaita",
    )
    data = models.DateField("Data", db_column="data")
    suma = models.DecimalField(
        "Suma (€)", max_digits=10, decimal_places=2, db_column="suma"
    )
    budas = models.CharField("Būdas", max_length=30, db_column="budas")
    stripe_id = models.CharField(
        "Stripe ID", max_length=255, null=True, blank=True, db_column="stripeid"
    )

    class Meta:
        managed = False
        db_table = "mokejimas"
        verbose_name = "Mokėjimas"
        verbose_name_plural = "Mokėjimai"
        ordering = ["-data", "-pk"]

    def __str__(self):
        return f"Mokėjimas {self.suma} € ({self.data})"
