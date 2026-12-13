"""Dalis ir Dalies prognozė – DDL lentelės (``DB/script.ddl``, ``managed = False``)."""

from decimal import Decimal

from django.db import models

from apps.accounts.models import Vadybininkas


class Dalis(models.Model):
    id = models.AutoField(primary_key=True, db_column="id_dalis")
    pavadinimas = models.CharField(
        "Pavadinimas", max_length=255, db_column="pavadinimas"
    )
    gamintojas = models.CharField(
        "Gamintojas", max_length=255, null=True, blank=True, db_column="gamintojas"
    )
    # „Dalies kodas“ (PA „Peržiūrėti dalies likutį“). DDL UNIQUE nėra – unikalumas
    # tikrinamas formose.
    katalogo_nr = models.CharField(
        "Katalogo Nr.", max_length=50, unique=True, db_column="katalogonr"
    )
    kaina = models.DecimalField(
        "Kaina (€)", max_digits=10, decimal_places=2, db_column="kaina"
    )
    likutis = models.PositiveIntegerField("Likutis", default=0, db_column="likutis")
    minimalus_likutis = models.PositiveIntegerField(
        "Minimalus likutis", default=0, db_column="minimaluslikutis"
    )
    # Rašo tik „Dalies poreikio prognozavimas“. None – neprognozuota arba
    # prognozei trūksta duomenų.
    prognozuojamas_poreikis = models.PositiveIntegerField(
        "Prognozuojamas poreikis",
        null=True,
        blank=True,
        db_column="prognozuojamasporeikis",
    )
    vieta = models.CharField(
        "Vieta sandėlyje", max_length=255, null=True, blank=True, db_column="vieta"
    )
    # Vadybininkas 1 — inventorizuoja — 0..* Dalis (NOT NULL)
    vadybininkas = models.ForeignKey(
        Vadybininkas,
        on_delete=models.PROTECT,
        editable=False,
        related_name="dalys",
        db_column="fk_vadybininkasid_naudotojas",
    )

    class Meta:
        managed = False
        db_table = "dalis"
        verbose_name = "Dalis"
        verbose_name_plural = "Dalys"
        ordering = ["pavadinimas"]

    def __str__(self):
        return f"{self.pavadinimas} ({self.katalogo_nr})"

    @property
    def mazas_likutis(self) -> bool:
        return self.likutis <= self.minimalus_likutis

    @property
    def truksta_pagal_prognoze(self) -> bool:
        """Likutis mažesnis už prognozuojamą poreikį (pranešimas vadybininkui)."""
        return (
            self.prognozuojamas_poreikis is not None
            and self.likutis < self.prognozuojamas_poreikis
        )


class DaliesPrognoze(models.Model):
    """Esybių diagrama: Dalis 1 — turi — 0..* Dalies prognozė.

    ``pakanka_duomenu == False`` reiškia „prognozei trūksta duomenų“ (PA
    „Prognozuoti dalies poreikį“, alternatyvus scenarijus).
    """

    id = models.AutoField(primary_key=True, db_column="id_daliesprognoze")
    dalis = models.ForeignKey(
        Dalis,
        on_delete=models.CASCADE,
        related_name="prognozes",
        db_column="fk_dalisid_dalis",
    )
    data = models.DateField("Data", db_column="data")
    kiekis = models.PositiveIntegerField("Kiekis", default=0, db_column="kiekis")
    patikimumas = models.DecimalField(
        "Patikimumas",
        max_digits=4,
        decimal_places=3,
        default=Decimal("0"),
        db_column="patikimumas",
    )
    pakanka_duomenu = models.BooleanField(
        "Pakanka duomenų", default=True, db_column="pakankaduomenu"
    )

    class Meta:
        managed = False
        db_table = "daliesprognoze"
        verbose_name = "Dalies prognozė"
        verbose_name_plural = "Dalių prognozės"
        ordering = ["-data", "-pk"]

    def __str__(self):
        return f"{self.dalis.pavadinimas}: {self.kiekis} ({self.data})"

    @property
    def truksta_duomenu(self) -> bool:
        return not self.pakanka_duomenu
