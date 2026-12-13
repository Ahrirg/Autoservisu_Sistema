"""Automobilis ir Vizitas – DDL lentelės (``DB/script.ddl``, ``managed = False``)."""

import datetime as dt

from django.db import models

from apps.accounts.models import Klientas, Vadybininkas


class Automobilis(models.Model):
    class KuroTipas(models.TextChoices):
        BENZINAS = "benzinas", "Benzinas"
        DYZELIS = "dyzelis", "Dyzelis"
        HIBRIDAS = "hibridas", "Hibridas"
        ELEKTRA = "elektra", "Elektra"
        DUJOS = "dujos", "Dujos"

    id = models.AutoField(primary_key=True, db_column="id_automobilis")
    # Esybių diagrama: Klientas 1 — įveda — 0..* Automobilis
    savininkas = models.ForeignKey(
        Klientas,
        on_delete=models.CASCADE,
        related_name="automobiliai",
        db_column="fk_klientasid_naudotojas",
    )
    vin = models.CharField("VIN", max_length=17, unique=True, db_column="vin")
    valstybinis_nr = models.CharField(
        "Valstybinis Nr.", max_length=10, db_column="valstybinisnr"
    )
    marke = models.CharField("Markė", max_length=255, db_column="marke")
    modelis = models.CharField("Modelis", max_length=255, db_column="modelis")
    pagaminimo_metai = models.PositiveSmallIntegerField(
        "Pagaminimo metai", null=True, blank=True, db_column="pagaminimometai"
    )
    rida = models.PositiveIntegerField(
        "Rida (km)", null=True, blank=True, db_column="rida"
    )
    kuro_tipas = models.CharField(
        "Kuro tipas",
        max_length=255,
        choices=KuroTipas.choices,
        null=True,
        blank=True,
        db_column="kurotipas",
    )
    vin_patikrintas = models.BooleanField(
        "VIN patikrintas", default=False, db_column="vinpatikrintas"
    )
    # Vadybininkas 1 — registruoja — 0..* Automobilis
    vadybininkas = models.ForeignKey(
        Vadybininkas,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        editable=False,
        related_name="registruoti_automobiliai",
        db_column="fk_vadybininkasid_naudotojas",
    )

    class Meta:
        managed = False
        db_table = "automobilis"
        verbose_name = "Automobilis"
        verbose_name_plural = "Automobiliai"

    def __str__(self):
        return f"{self.marke} {self.modelis} ({self.valstybinis_nr})"


class Vizitas(models.Model):
    class Busena(models.TextChoices):
        SUPLANUOTAS = "suplanuotas", "Suplanuotas"
        PATVIRTINTAS = "patvirtintas", "Patvirtintas"
        ATLIKTAS = "atliktas", "Atliktas"
        ATSAUKTAS = "atsauktas", "Atšauktas"

    id = models.AutoField(primary_key=True, db_column="id_vizitas")
    # Automobilis 1 — turi — 0..* Vizitas. Klientas – automobilio savininkas
    # (DDL vizitas neturi atskiro kliento rakto, žr. ``klientas``).
    automobilis = models.ForeignKey(
        Automobilis,
        on_delete=models.CASCADE,
        related_name="vizitai",
        db_column="fk_automobilisid_automobilis",
    )
    data = models.DateField("Data", db_column="data")
    laikas = models.TimeField("Laikas", db_column="laikas")
    problemos_aprasymas = models.CharField(
        "Problemos aprašymas",
        max_length=1000,
        null=True,
        blank=True,
        db_column="problemosaprasymas",
    )
    busena = models.CharField(
        "Būsena",
        max_length=20,
        choices=Busena.choices,
        default=Busena.SUPLANUOTAS,
        db_column="busena",
    )
    sukurimo_data = models.DateField(
        "Sukūrimo data", default=dt.date.today, db_column="sukurimodata"
    )
    # Vadybininkas 1 — sukuria — 0..* Vizitas
    vadybininkas = models.ForeignKey(
        Vadybininkas,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        editable=False,
        related_name="sukurti_vizitai",
        db_column="fk_vadybininkasid_naudotojas",
    )

    class Meta:
        managed = False
        db_table = "vizitas"
        verbose_name = "Vizitas"
        verbose_name_plural = "Vizitai"
        ordering = ["-data", "-laikas"]

    def __str__(self):
        return f"Vizitas #{self.pk} - {self.data} {self.laikas:%H:%M}"

    @property
    def klientas(self) -> Klientas:
        return self.automobilis.savininkas
