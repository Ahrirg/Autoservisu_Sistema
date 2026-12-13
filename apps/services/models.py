"""Paslauga – DDL lentelė (``DB/script.ddl``, ``managed = False``)."""

from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models

from apps.accounts.models import Vadybininkas


class Paslauga(models.Model):
    id = models.AutoField(primary_key=True, db_column="id_paslauga")
    pavadinimas = models.CharField(
        "Pavadinimas", max_length=255, db_column="pavadinimas"
    )
    aprasymas = models.CharField(
        "Aprašymas", max_length=1000, null=True, blank=True, db_column="aprasymas"
    )
    kaina = models.DecimalField(
        "Kaina (€)",
        max_digits=10,
        decimal_places=2,
        db_column="kaina",
        validators=[MinValueValidator(Decimal("0"))],
    )
    trukme_valandomis = models.DecimalField(
        "Trukmė (val.)",
        max_digits=5,
        decimal_places=2,
        default=Decimal("1"),
        validators=[MinValueValidator(Decimal("0"))],
        db_column="trukmevalandomis",
    )
    reikalinga_kvalifikacija = models.CharField(
        "Reikalinga kvalifikacija",
        max_length=255,
        null=True,
        blank=True,
        db_column="reikalingakvalifikacija",
    )
    # Vadybininkas 1 — kuria — 0..* Paslauga (NOT NULL)
    vadybininkas = models.ForeignKey(
        Vadybininkas,
        on_delete=models.PROTECT,
        editable=False,
        related_name="paslaugos",
        db_column="fk_vadybininkasid_naudotojas",
    )

    class Meta:
        managed = False
        db_table = "paslauga"
        verbose_name = "Paslauga"
        verbose_name_plural = "Paslaugos"
        ordering = ["pavadinimas"]

    def __str__(self):
        return self.pavadinimas
