from django.db import models

from apps.accounts.models import Klientas, Vadybininkas


class Automobilis(models.Model):
    class KuroTipas(models.TextChoices):
        BENZINAS = "benzinas", "Benzinas"
        DYZELIS = "dyzelis", "Dyzelis"
        HIBRIDAS = "hibridas", "Hibridas"
        ELEKTRA = "elektra", "Elektra"
        DUJOS = "dujos", "Dujos"

    # Esybių diagrama: Klientas 1 — valdo — 0..* Automobilis
    savininkas = models.ForeignKey(
        Klientas, on_delete=models.CASCADE, related_name="automobiliai"
    )
    vin = models.CharField("VIN", max_length=17, unique=True)
    valstybinis_nr = models.CharField("Valstybinis Nr.", max_length=16)
    marke = models.CharField("Markė", max_length=64)
    modelis = models.CharField("Modelis", max_length=64)
    pagaminimo_metai = models.PositiveIntegerField(
        "Pagaminimo metai", null=True, blank=True
    )
    rida = models.PositiveIntegerField("Rida (km)", null=True, blank=True)
    kuro_tipas = models.CharField(
        "Kuro tipas", max_length=16, choices=KuroTipas.choices, blank=True
    )
    vin_patikrintas = models.BooleanField("VIN patikrintas", default=False)
    # Vadybininkas 1 — valdo — 0..* Automobilis (žr. 06_projekto_priestaravimai P12)
    vadybininkas = models.ForeignKey(
        Vadybininkas,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        editable=False,
        related_name="automobiliai",
    )

    class Meta:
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

    klientas = models.ForeignKey(
        Klientas, on_delete=models.CASCADE, related_name="vizitai"
    )
    automobilis = models.ForeignKey(
        Automobilis, on_delete=models.CASCADE, related_name="vizitai"
    )
    data = models.DateField("Data")
    laikas = models.TimeField("Laikas")
    problemos_aprasymas = models.TextField("Problemos aprašymas", blank=True)
    busena = models.CharField(
        "Būsena", max_length=16, choices=Busena.choices, default=Busena.SUPLANUOTAS
    )
    sukurimo_data = models.DateTimeField("Sukūrimo data", auto_now_add=True)
    vadybininkas = models.ForeignKey(
        Vadybininkas,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        editable=False,
        related_name="vizitai",
    )

    class Meta:
        verbose_name = "Vizitas"
        verbose_name_plural = "Vizitai"
        ordering = ["-data", "-laikas"]

    def __str__(self):
        return f"Vizitas #{self.pk} - {self.data} {self.laikas:%H:%M}"
