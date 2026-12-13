"""Automatinis mechaniko priskyrimas užsakymui (PA „Priskirti meistrą užsakymui“).

Kristupas Paulauskas. DSD: Užsakymas → „Užsakymo duomenys“, Meistras →
„Meistrų užimtumo duomenys“ → Vadybininkui „Siūlomas meistras“ ir
„Laisvų meistrų sąrašas“; Vadybininkas → „Pasirinktas meistras“ → Užsakymas
„Priskirto meistro duomenys“.

**Laisvas meistras** – turi mažiau aktyvių (ne „Atliktas“) užsakymų nei jo
``max_uzsakymu_skaicius``.

**Mažiausiai užimtas** – mažiausias užimtumo balas (komandos sprendimas):

* 50 % – dabartinis užimtumas: aktyvūs užsakymai / ``max_uzsakymu_skaicius``;
* 25 % – darbo krūvis per paskutines ``LAIKOTARPIS_DIENOMIS`` dienas: jo
  užsakymų paslaugų trukmė valandomis;
* 25 % – uždarbis per tą patį laikotarpį: tos valandos × valandinis įkainis.

Krūvis ir uždarbis normuojami pagal didžiausią tarp laisvų meistrų (0–1), todėl
mažiau dirbęs ir mažiau uždirbęs meistras gauna daugiau darbo. Lygiems balams –
mažiau aktyvių užsakymų, tada mažesnis ``pk``.
"""

import datetime as dt
from dataclasses import dataclass
from decimal import Decimal

from django.db import transaction
from django.db.models import Q

from apps.accounts.models import Meistras
from apps.orders.models import Uzsakymas

LAIKOTARPIS_DIENOMIS = 30
SVORIS_UZIMTUMAS = Decimal("0.50")
SVORIS_KRUVIS = Decimal("0.25")
SVORIS_UZDARBIS = Decimal("0.25")

AKTYVUS = ~Q(busena=Uzsakymas.Busena.ATLIKTAS)


@dataclass
class MeistroUzimtumas:
    meistras: Meistras
    aktyvus: int
    valandos: Decimal
    uzdarbis: Decimal
    balas: Decimal = Decimal("0")

    @property
    def aktyvus_tekstas(self) -> str:
        return f"{self.aktyvus} iš {self.meistras.max_uzsakymu_skaicius}"


def _aktyvus_uzsakymai(meistras, be_uzsakymo: Uzsakymas | None = None) -> int:
    qs = Uzsakymas.objects.filter(AKTYVUS, meistras=meistras)
    if be_uzsakymo is not None and be_uzsakymo.pk:
        qs = qs.exclude(pk=be_uzsakymo.pk)
    return qs.count()


def _valandos_per_laikotarpi(meistras, nuo: dt.date) -> Decimal:
    valandos = Decimal("0")
    uzsakymai = Uzsakymas.objects.filter(
        meistras=meistras, sukurimo_data__gte=nuo
    ).prefetch_related("paslaugos")
    for uzsakymas in uzsakymai:
        for paslauga in uzsakymas.paslaugos.all():
            valandos += Decimal(paslauga.trukme_valandomis or 0)
    return valandos


def meistru_uzimtumas(
    uzsakymas: Uzsakymas | None = None, *, siandien: dt.date | None = None
) -> list[MeistroUzimtumas]:
    """Laisvi meistrai su užimtumo balais, mažiausiai užimtas – pirmas.

    ``uzsakymas`` – priskiriamas užsakymas: jei jis jau turi meistrą, šis
    užsakymas į jo užimtumą neįskaičiuojamas (perskyrimas).
    """
    siandien = siandien or dt.date.today()
    nuo = siandien - dt.timedelta(days=LAIKOTARPIS_DIENOMIS)

    laisvi: list[MeistroUzimtumas] = []
    for meistras in Meistras.objects.order_by("pk"):
        aktyvus = _aktyvus_uzsakymai(meistras, be_uzsakymo=uzsakymas)
        if aktyvus >= (meistras.max_uzsakymu_skaicius or 0):
            continue
        valandos = _valandos_per_laikotarpi(meistras, nuo)
        ikainis = meistras.valandinis_ikainis or Decimal("0")
        laisvi.append(MeistroUzimtumas(meistras, aktyvus, valandos, valandos * ikainis))

    if not laisvi:
        return []
    max_valandos = max(m.valandos for m in laisvi) or Decimal("1")
    max_uzdarbis = max(m.uzdarbis for m in laisvi) or Decimal("1")
    for m in laisvi:
        m.balas = (
            SVORIS_UZIMTUMAS
            * Decimal(m.aktyvus)
            / Decimal(m.meistras.max_uzsakymu_skaicius or 1)
            + SVORIS_KRUVIS * m.valandos / max_valandos
            + SVORIS_UZDARBIS * m.uzdarbis / max_uzdarbis
        ).quantize(Decimal("0.001"))
    laisvi.sort(key=lambda m: (m.balas, m.aktyvus, m.meistras.pk))
    return laisvi


def atnaujinti_uzimtuma(meistras) -> None:
    """``Meistras.uzimtas`` – ar pasiektas maksimalus aktyvių užsakymų skaičius."""
    uzimtas = _aktyvus_uzsakymai(meistras) >= (meistras.max_uzsakymu_skaicius or 0)
    if meistras.uzimtas != uzimtas:
        Meistras.objects.filter(pk=meistras.pk).update(uzimtas=uzimtas)
        meistras.uzimtas = uzimtas


def priskirti(uzsakymas: Uzsakymas, meistras: Meistras) -> None:
    """Išsaugo priskirto meistro duomenis užsakyme ir atnaujina užimtumą."""
    ankstesnis = uzsakymas.meistras
    with transaction.atomic():
        uzsakymas.meistras = meistras
        uzsakymas.save(update_fields=["meistras"])
        atnaujinti_uzimtuma(meistras)
        if ankstesnis is not None and ankstesnis.pk != meistras.pk:
            atnaujinti_uzimtuma(ankstesnis)
