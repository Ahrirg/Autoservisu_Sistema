"""Dalies poreikio prognozavimas (Prognozavimo valdiklis) – Martynas Matutis.

PA „Prognozuoti dalies poreikį“ (Laikmatis, kas savaitę):

    loop kiekvienai daliai
      alt [pakanka istorinių duomenų]
        surinkti dalies sunaudojimo istoriją -> apskaičiuoti poreikio prognozę
        -> išsaugoti prognozę (DaliesPrognoze, Dalis.prognozuojamas_poreikis)
        opt [likutis mažesnis už prognozuojamą poreikį] -> pranešimas vadybininkui
      else
        pažymėti, kad prognozei trūksta duomenų

Sunaudojimo istorija – ``UzsakymoDalis`` kiekiai pagal užsakymo sukūrimo savaitę.
Pati prognozė (poreikio klasifikacija, modelių ansamblis su atgaliniu
testavimu) – ``apps/inventory/prognozes_modeliai.py``.
"""

import datetime as dt
from dataclasses import dataclass, field

from django.db import transaction
from django.db.models import F, Sum
from django.utils import timezone

from apps.inventory import prognozes_modeliai
from apps.inventory.models import DaliesPrognoze, Dalis
from apps.inventory.prognozes_modeliai import PrognozesRezultatas
from apps.orders.models import UzsakymoDalis

ISTORIJOS_SAVAITES = 12  # kiek savaičių atgal žiūrima
MIN_SAVAICIU_SU_SUNAUDOJIMU = 3  # mažiau – „prognozei trūksta duomenų“
HORIZONTAS_SAVAITEMIS = 4  # prognozuojamas poreikis artimiausioms 4 savaitėms
LAIKMACIO_INTERVALAS = dt.timedelta(days=7)  # „kas savaitę“


@dataclass
class DaliesRezultatas:
    dalis: Dalis
    prognoze: DaliesPrognoze
    pranesti: bool = False
    skaiciavimas: PrognozesRezultatas | None = None

    @property
    def truksta_duomenu(self) -> bool:
        return self.prognoze.truksta_duomenu


@dataclass
class Santrauka:
    data: dt.date
    rezultatai: list[DaliesRezultatas] = field(default_factory=list)

    @property
    def prognozuota(self) -> list[DaliesRezultatas]:
        return [r for r in self.rezultatai if not r.truksta_duomenu]

    @property
    def truksta_duomenu(self) -> list[DaliesRezultatas]:
        return [r for r in self.rezultatai if r.truksta_duomenu]

    @property
    def pranesimai(self) -> list[DaliesRezultatas]:
        return [r for r in self.rezultatai if r.pranesti]


def savaitinis_sunaudojimas(dalis: Dalis, iki: dt.date) -> list[int]:
    """Dalies sunaudojimas paskutines ``ISTORIJOS_SAVAITES`` savaičių iki ``iki``.

    Grąžina sąrašą nuo seniausios savaitės iki naujausios (paskutinis elementas –
    7 dienos prieš ``iki``).
    """
    nuo = iki - dt.timedelta(weeks=ISTORIJOS_SAVAITES)
    tz = timezone.get_current_timezone()
    nuo_dt = dt.datetime.combine(nuo, dt.time.min, tzinfo=tz)
    iki_dt = dt.datetime.combine(iki, dt.time.min, tzinfo=tz)
    savaites = [0] * ISTORIJOS_SAVAITES
    irasai = (
        UzsakymoDalis.objects.filter(
            dalis=dalis,
            uzsakymas__sukurimo_data__gte=nuo_dt,
            uzsakymas__sukurimo_data__lt=iki_dt,
        )
        .values("uzsakymas__sukurimo_data")
        .annotate(kiekis=Sum("kiekis"))
    )
    for irasas in irasai:
        diena = timezone.localtime(irasas["uzsakymas__sukurimo_data"], tz).date()
        nuo_pabaigos = (iki - diena).days // 7  # 0 – naujausia savaitė
        savaites[ISTORIJOS_SAVAITES - 1 - nuo_pabaigos] += irasas["kiekis"]
    return savaites


def apskaiciuoti_prognoze(savaites: list[int]) -> PrognozesRezultatas | None:
    """Prognozė artimiausioms ``HORIZONTAS_SAVAITEMIS`` savaičių arba None, jei
    istorinių duomenų nepakanka (alt [nepakanka duomenų]).
    """
    su_sunaudojimu = sum(1 for kiekis in savaites if kiekis > 0)
    if su_sunaudojimu < MIN_SAVAICIU_SU_SUNAUDOJIMU:
        return None
    return prognozes_modeliai.prognozuoti(savaites, HORIZONTAS_SAVAITEMIS)


@transaction.atomic
def prognozuoti_dali(dalis: Dalis, siandien: dt.date) -> DaliesRezultatas:
    rezultatas = apskaiciuoti_prognoze(savaitinis_sunaudojimas(dalis, siandien))
    if rezultatas is None:
        # alt [nepakanka duomenų]: pažymėti, kad prognozei trūksta duomenų
        prognoze = DaliesPrognoze.objects.create(
            dalis=dalis, data=siandien, kiekis=0, patikimumas=0.0
        )
        dalis.prognozuojamas_poreikis = None
        dalis.save(update_fields=["prognozuojamas_poreikis"])
        return DaliesRezultatas(dalis, prognoze)

    prognoze = DaliesPrognoze.objects.create(
        dalis=dalis,
        data=siandien,
        kiekis=rezultatas.kiekis,
        patikimumas=rezultatas.patikimumas,
    )
    dalis.prognozuojamas_poreikis = rezultatas.kiekis
    dalis.save(update_fields=["prognozuojamas_poreikis"])
    # opt [likutis mažesnis už prognozuojamą poreikį]: pranešimas vadybininkui
    return DaliesRezultatas(
        dalis,
        prognoze,
        pranesti=dalis.likutis < rezultatas.kiekis,
        skaiciavimas=rezultatas,
    )


def prognozuoti_visas(siandien: dt.date | None = None) -> Santrauka:
    siandien = siandien or timezone.localdate()
    santrauka = Santrauka(data=siandien)
    for dalis in Dalis.objects.all():
        santrauka.rezultatai.append(prognozuoti_dali(dalis, siandien))
    return santrauka


def paskutinio_prognozavimo_data() -> dt.date | None:
    paskutine = DaliesPrognoze.objects.order_by("-data").first()
    return paskutine.data if paskutine else None


def reikia_prognozuoti(siandien: dt.date | None = None) -> bool:
    """Laikmatis: ar nuo paskutinio prognozavimo praėjo savaitė."""
    siandien = siandien or timezone.localdate()
    paskutine = paskutinio_prognozavimo_data()
    return paskutine is None or siandien - paskutine >= LAIKMACIO_INTERVALAS


def pranesimai_vadybininkui():
    """Dalys, kurių likutis mažesnis už prognozuojamą poreikį."""
    return Dalis.objects.filter(
        prognozuojamas_poreikis__isnull=False, likutis__lt=F("prognozuojamas_poreikis")
    )


@dataclass
class PrognozesEilute:
    """Vienos dalies paskutinė prognozė su skaičiavimo detalėmis."""

    dalis: Dalis
    prognoze: DaliesPrognoze
    savaites: list[int]
    skaiciavimas: PrognozesRezultatas | None


def prognoziu_suvestine() -> list[PrognozesEilute]:
    """Vadybininkas -> Dalių sąrašo langas -> Prognozavimo valdiklis.

    Paskutinės Laikmačio sukurtos prognozės. Skaičiavimo detalės atkuriamos iš
    istorijos tos dienos, kai prognozė buvo sudaryta, todėl sutampa su išsaugotu
    rezultatu.
    """
    eilutes = []
    for dalis in Dalis.objects.all():
        prognoze = DaliesPrognoze.objects.filter(dalis=dalis).first()
        if prognoze is None:
            continue
        savaites = savaitinis_sunaudojimas(dalis, prognoze.data)
        skaiciavimas = (
            None if prognoze.truksta_duomenu else apskaiciuoti_prognoze(savaites)
        )
        eilutes.append(PrognozesEilute(dalis, prognoze, savaites, skaiciavimas))
    return eilutes
