from django.db import models

from apps.accounts.models import Meistras, Vadybininkas


class Dalis(models.Model):
    pavadinimas = models.CharField("Pavadinimas", max_length=128)
    gamintojas = models.CharField("Gamintojas", max_length=64, blank=True)
    # „Dalies kodas“ (PA „Peržiūrėti dalies likutį“). DDL: int; laikoma tekstu,
    # nes katalogo numeriai turi raidžių (06_projekto_priestaravimai P8).
    katalogo_nr = models.CharField("Katalogo Nr.", max_length=64, unique=True)
    kaina = models.DecimalField("Kaina (€)", max_digits=10, decimal_places=2)
    likutis = models.PositiveIntegerField("Likutis", default=0)
    minimalus_likutis = models.PositiveIntegerField("Minimalus likutis", default=0)
    # Rašo tik „Dalies poreikio prognozavimas“. None – neprognozuota arba
    # prognozei trūksta duomenų.
    prognozuojamas_poreikis = models.PositiveIntegerField(
        "Prognozuojamas poreikis", null=True, blank=True
    )
    vieta = models.CharField("Vieta sandėlyje", max_length=64, blank=True)
    vadybininkas = models.ForeignKey(
        Vadybininkas,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        editable=False,
        related_name="dalys",
    )
    meistras = models.ForeignKey(
        Meistras,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        editable=False,
        related_name="dalys",
    )

    class Meta:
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

    Įrašas su ``patikimumas == 0`` ir ``kiekis == 0`` reiškia „prognozei trūksta
    duomenų“ (PA „Prognozuoti dalies poreikį“, alternatyvus scenarijus).
    """

    dalis = models.ForeignKey(Dalis, on_delete=models.CASCADE, related_name="prognozes")
    data = models.DateField("Data")
    kiekis = models.PositiveIntegerField("Kiekis")
    patikimumas = models.FloatField("Patikimumas")

    class Meta:
        verbose_name = "Dalies prognozė"
        verbose_name_plural = "Dalių prognozės"
        ordering = ["-data", "-pk"]

    def __str__(self):
        return f"{self.dalis.pavadinimas}: {self.kiekis} ({self.data})"

    @property
    def truksta_duomenu(self) -> bool:
        return self.patikimumas == 0
