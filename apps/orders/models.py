"""Užsakymas ir jo dalys / paslaugos – DDL lentelės (``DB/script.ddl``, ``managed = False``)."""

import datetime as dt
from decimal import Decimal

from django.db import models

from apps.accounts.models import Meistras, Vadybininkas
from apps.inventory.models import Dalis
from apps.services.models import Paslauga
from apps.vehicles.models import Vizitas


class Uzsakymas(models.Model):
    class Busena(models.TextChoices):
        NAUJAS = "naujas", "Naujas"
        VYKDOMAS = "vykdomas", "Vykdomas"
        LAUKIA_DALIU = "laukiaDaliu", "Laukia dalių"
        ATLIKTAS = "atliktas", "Atliktas"

    id = models.AutoField(primary_key=True, db_column="id_uzsakymas")
    # Esybių diagrama: Vizitas 1 — įtrauktas — 0..1 Užsakymas (NOT NULL, UNIQUE).
    # Automobilis pasiekiamas per vizitą (žr. ``automobilis``).
    vizitas = models.OneToOneField(
        Vizitas,
        on_delete=models.PROTECT,
        related_name="uzsakymas",
        db_column="fk_vizitasid_vizitas",
    )
    # Vadybininkas 1 — prideda — 0..* Užsakymas (NOT NULL)
    vadybininkas = models.ForeignKey(
        Vadybininkas,
        on_delete=models.PROTECT,
        related_name="prideti_uzsakymai",
        db_column="fk_vadybininkasid_naudotojas",
    )
    # Meistras 0..1 — redaguoja — 0..* Užsakymas
    meistras = models.ForeignKey(
        Meistras,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="uzsakymai",
        db_column="fk_meistrasid_naudotojas",
    )
    paslaugos = models.ManyToManyField(
        Paslauga,
        verbose_name="Paslaugos",
        through="UzsakymoPaslauga",
        blank=True,
        related_name="uzsakymai",
    )
    dalys = models.ManyToManyField(
        Dalis,
        verbose_name="Dalys",
        through="UzsakymoDalis",
        blank=True,
        related_name="uzsakymai",
    )
    sukurimo_data = models.DateField(
        "Sukūrimo data", default=dt.date.today, db_column="sukurimodata"
    )
    planuojama_pabaigos_data = models.DateField(
        "Planuojama pabaigos data",
        null=True,
        blank=True,
        db_column="planuojamapabaigosdata",
    )
    busena = models.CharField(
        "Būsena",
        max_length=20,
        choices=Busena.choices,
        default=Busena.NAUJAS,
        db_column="busena",
    )
    bendra_kaina = models.DecimalField(
        "Bendra kaina (€)",
        max_digits=10,
        decimal_places=2,
        default=Decimal("0"),
        db_column="bendrakaina",
    )
    pastaba = models.CharField(
        "Pastaba", max_length=1000, null=True, blank=True, db_column="pastaba"
    )

    class Meta:
        managed = False
        db_table = "uzsakymas"
        verbose_name = "Užsakymas"
        verbose_name_plural = "Užsakymai"
        ordering = ["-sukurimo_data", "-pk"]

    def __str__(self):
        return f"Užsakymas #{self.pk}"

    @property
    def automobilis(self):
        return self.vizitas.automobilis

    @property
    def klientas(self):
        return self.vizitas.klientas


class UzsakymoPaslauga(models.Model):
    """Esybių diagrama: Užsakymas 0..* — įtraukia — 0..* Paslauga."""

    pk = models.CompositePrimaryKey("paslauga", "uzsakymas")
    paslauga = models.ForeignKey(
        Paslauga,
        on_delete=models.PROTECT,
        related_name="uzsakymu_paslaugos",
        db_column="fk_paslaugaid_paslauga",
    )
    uzsakymas = models.ForeignKey(
        Uzsakymas,
        on_delete=models.CASCADE,
        related_name="paslaugu_irasai",
        db_column="fk_uzsakymasid_uzsakymas",
    )

    class Meta:
        managed = False
        db_table = "uzsakymopaslauga"
        verbose_name = "Užsakymo paslauga"
        verbose_name_plural = "Užsakymų paslaugos"

    def __str__(self):
        return f"{self.uzsakymas}: {self.paslauga}"


class UzsakymoDalis(models.Model):
    """Užsakymui panaudotos dalys ir jų kiekis.

    PA „Sukurti užsakymą“ leidžia pasirinkti dalis, o „Prognozuoti dalies
    poreikį“ remiasi dalių sunaudojimo istorija (06_projekto_priestaravimai P5).
    """

    pk = models.CompositePrimaryKey("dalis", "uzsakymas")
    dalis = models.ForeignKey(
        Dalis,
        on_delete=models.PROTECT,
        related_name="uzsakymu_irasai",
        db_column="fk_dalisid_dalis",
    )
    uzsakymas = models.ForeignKey(
        Uzsakymas,
        on_delete=models.CASCADE,
        related_name="dalys_irasai",
        db_column="fk_uzsakymasid_uzsakymas",
    )
    kiekis = models.PositiveIntegerField("Kiekis", default=1, db_column="kiekis")

    class Meta:
        managed = False
        db_table = "uzsakymodalis"
        verbose_name = "Užsakymo dalis"
        verbose_name_plural = "Užsakymų dalys"

    def __str__(self):
        return f"{self.dalis} × {self.kiekis}"
