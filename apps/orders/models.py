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
        LAUKIA_DALIU = "laukia_daliu", "Laukia dalių"
        ATLIKTAS = "atliktas", "Atliktas"

    # Esybių diagrama: Vizitas 1 — susietas su — 0..1 Užsakymas (NOT NULL, UNIQUE).
    # Automobilis pasiekiamas per vizitą (žr. ``automobilis``).
    vizitas = models.OneToOneField(
        Vizitas, on_delete=models.PROTECT, related_name="uzsakymas"
    )
    vadybininkas = models.ForeignKey(
        Vadybininkas, on_delete=models.PROTECT, related_name="uzsakymai"
    )
    meistras = models.ForeignKey(
        Meistras,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="uzsakymai",
    )
    paslaugos = models.ManyToManyField(
        Paslauga, verbose_name="Paslaugos", blank=True, related_name="uzsakymai"
    )
    dalys = models.ManyToManyField(
        Dalis,
        verbose_name="Dalys",
        through="UzsakymoDalis",
        blank=True,
        related_name="uzsakymai",
    )
    sukurimo_data = models.DateTimeField("Sukūrimo data", auto_now_add=True)
    planuojama_pabaigos_data = models.DateField(
        "Planuojama pabaigos data", null=True, blank=True
    )
    busena = models.CharField(
        "Būsena", max_length=16, choices=Busena.choices, default=Busena.NAUJAS
    )
    bendra_kaina = models.DecimalField(
        "Bendra kaina (€)", max_digits=10, decimal_places=2, default=Decimal("0")
    )
    pastaba = models.TextField("Pastaba", blank=True)

    class Meta:
        verbose_name = "Užsakymas"
        verbose_name_plural = "Užsakymai"
        ordering = ["-sukurimo_data"]

    def __str__(self):
        return f"Užsakymas #{self.pk}"

    @property
    def automobilis(self):
        return self.vizitas.automobilis

    @property
    def klientas(self):
        return self.vizitas.klientas


class UzsakymoDalis(models.Model):
    """Užsakymui panaudotos dalys ir jų kiekis.

    PA „Sukurti užsakymą“ leidžia pasirinkti dalis, o „Prognozuoti dalies
    poreikį“ remiasi dalių sunaudojimo istorija, bet esybių diagramoje šio ryšio
    nebuvo – pridėta pagal 06_projekto_priestaravimai P5.
    """

    uzsakymas = models.ForeignKey(
        Uzsakymas, on_delete=models.CASCADE, related_name="dalys_irasai"
    )
    dalis = models.ForeignKey(
        Dalis, on_delete=models.PROTECT, related_name="uzsakymu_irasai"
    )
    kiekis = models.PositiveIntegerField("Kiekis", default=1)

    class Meta:
        verbose_name = "Užsakymo dalis"
        verbose_name_plural = "Užsakymų dalys"
        constraints = [
            models.UniqueConstraint(
                fields=["uzsakymas", "dalis"], name="unikali_uzsakymo_dalis"
            ),
            models.CheckConstraint(
                condition=models.Q(kiekis__gte=1), name="uzsakymo_dalis_kiekis_gte_1"
            ),
        ]

    def __str__(self):
        return f"{self.dalis} × {self.kiekis}"
