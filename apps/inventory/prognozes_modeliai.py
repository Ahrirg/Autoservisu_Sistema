"""Dalies poreikio prognozavimo algoritmas (gryna matematika, be Django).

Martynas Matutis – funkcija „Dalies poreikio prognozavimas“.

Algoritmo etapai
================

1. **Poreikio klasifikacija** (Syntetos–Boylan, 2005). Pagal savaitinę istoriją
   apskaičiuojami:

   * ADI – vidutinis intervalas tarp savaičių su sunaudojimu
     (``savaičių sk. / savaičių su sunaudojimu sk.``);
   * CV² – nenulinių kiekių variacijos koeficiento kvadratas.

   Pagal ribas ADI = 1,32 ir CV² = 0,49 poreikis priskiriamas klasei:
   *tolygus*, *protarpinis*, *nepastovus* arba *gabalinis*.

2. **Kandidatiniai modeliai** parenkami pagal klasę:

   * tolygus / nepastovus – svertinis slankusis vidurkis (SVV), Holt'o dvigubas
     eksponentinis glodinimas su slopinamu trendu ir tiesinė regresija (MKM);
   * protarpinis / gabalinis – TSB metodas (Teunter–Syntetos–Babai, 2011)
     protarpiniam poreikiui ir SVV.

   Holt'o (α, β, φ) ir TSB (α, β) parametrai parenkami tinklelio paieška,
   minimizuojant vieno žingsnio prognozės kvadratinių paklaidų sumą (SSE).

3. **Atgalinis testavimas** (rolling-origin). Kiekvienam pradžios taškui
   ``t = MIN_MOKYMO_SAVAICIU … n-1`` modelis apmokomas su ``y[:t]`` (parametrai
   parenkami iš naujo) ir prognozuoja ``y[t]``. Kiekvienam modeliui
   apskaičiuojama vidutinė absoliuti paklaida (MAE).

4. **Ansamblis**. Modelių prognozės sujungiamos svoriais ``w_m ∝ 1 / (MAE_m + ε)``
   – tiksliau praeityje prognozavę modeliai turi didesnę įtaką.

5. **Rezultatas**. Prognozuojamas poreikis = ansamblio prognozių suma
   artimiausioms ``horizontas`` savaičių (suapvalinta į viršų).
   Patikimumas = ``1 − WAPE`` (svertinė absoliuti procentinė ansamblio paklaida
   atgaliniame teste), apribotas intervalu [0,01; 1].
"""

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from enum import StrEnum
from itertools import product
from statistics import mean, pstdev

# Syntetos–Boylan klasifikacijos ribos
ADI_RIBA = 1.32
CV2_RIBA = 0.49

MIN_MOKYMO_SAVAICIU = 6  # atgalinio testo pirmas pradžios taškas
EPSILON = 1e-6

ALFOS = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9)
BETOS = (0.05, 0.1, 0.2, 0.3, 0.5)
FI = (0.8, 0.9, 0.98)  # trendo slopinimas (Gardner & McKenzie)

Prognozuotojas = Callable[[int], list[float]]  # horizontas -> savaitinės prognozės
Modelis = Callable[[Sequence[float]], Prognozuotojas]


class PoreikioKlase(StrEnum):
    TOLYGUS = "tolygus"
    PROTARPINIS = "protarpinis"
    NEPASTOVUS = "nepastovus"
    GABALINIS = "gabalinis"


@dataclass
class ModelioIvertis:
    pavadinimas: str
    mae: float
    svoris: float = 0.0
    prognoze: float = 0.0  # suma per horizontą


@dataclass
class PrognozesRezultatas:
    kiekis: int
    patikimumas: float
    klase: PoreikioKlase
    adi: float
    cv2: float
    modeliai: list[ModelioIvertis] = field(default_factory=list)

    def aprasymas(self) -> str:
        modeliai = ", ".join(
            f"{m.pavadinimas} {m.svoris:.0%}" for m in self.modeliai if m.svoris > 0
        )
        return f"{self.klase} poreikis (ADI {self.adi:.2f}, CV² {self.cv2:.2f}); {modeliai}"


# --- 1. Klasifikacija --------------------------------------------------------


def klasifikuoti(y: Sequence[float]) -> tuple[PoreikioKlase, float, float]:
    nenuliniai = [v for v in y if v > 0]
    if not nenuliniai:
        return PoreikioKlase.GABALINIS, math.inf, 0.0
    adi = len(y) / len(nenuliniai)
    vid = mean(nenuliniai)
    cv2 = (pstdev(nenuliniai) / vid) ** 2 if vid else 0.0
    if adi < ADI_RIBA:
        klase = PoreikioKlase.TOLYGUS if cv2 < CV2_RIBA else PoreikioKlase.NEPASTOVUS
    else:
        klase = PoreikioKlase.PROTARPINIS if cv2 < CV2_RIBA else PoreikioKlase.GABALINIS
    return klase, adi, cv2


# --- 2. Modeliai ---------------------------------------------------------------


def svertinis_slankusis_vidurkis(y: Sequence[float]) -> Prognozuotojas:
    """SVV: tiesiniai svoriai 1..n (naujausia savaitė svarbiausia)."""
    svoriai = range(1, len(y) + 1)
    lygis = sum(w * v for w, v in zip(svoriai, y, strict=True)) / sum(svoriai)
    return lambda h: [lygis] * h


def _holt_filtras(y, alfa, beta, fi):
    """Grąžina (galutinis lygis, trendas, vieno žingsnio SSE)."""
    lygis, trendas = y[0], y[1] - y[0]
    sse = 0.0
    for v in y[1:]:
        prognoze = lygis + fi * trendas
        sse += (v - prognoze) ** 2
        naujas_lygis = alfa * v + (1 - alfa) * prognoze
        trendas = beta * (naujas_lygis - lygis) + (1 - beta) * fi * trendas
        lygis = naujas_lygis
    return lygis, trendas, sse


def holt_slopinamas(y: Sequence[float]) -> Prognozuotojas:
    """Holt'o dvigubas eksponentinis glodinimas su slopinamu trendu.

    lygis_t  = α·y_t + (1−α)·(lygis_{t−1} + φ·trendas_{t−1})
    trendas_t = β·(lygis_t − lygis_{t−1}) + (1−β)·φ·trendas_{t−1}
    ŷ_{t+h}  = lygis_t + (φ + φ² + … + φ^h)·trendas_t
    """
    if len(y) < 3:
        return svertinis_slankusis_vidurkis(y)
    _, alfa, beta, fi = min(
        (_holt_filtras(y, a, b, f)[2], a, b, f) for a, b, f in product(ALFOS, BETOS, FI)
    )
    lygis, trendas, _ = _holt_filtras(y, alfa, beta, fi)

    def prognozuoti(h: int) -> list[float]:
        return [
            max(lygis + sum(fi**i for i in range(1, k + 1)) * trendas, 0.0)
            for k in range(1, h + 1)
        ]

    return prognozuoti


def tiesine_regresija(y: Sequence[float]) -> Prognozuotojas:
    """Mažiausių kvadratų metodas: y_t = a + b·t."""
    n = len(y)
    t_vid, y_vid = (n - 1) / 2, mean(y)
    vardiklis = sum((t - t_vid) ** 2 for t in range(n)) or 1.0
    b = sum((t - t_vid) * (v - y_vid) for t, v in enumerate(y)) / vardiklis
    a = y_vid - b * t_vid
    return lambda h: [max(a + b * (n + k), 0.0) for k in range(h)]


def _tsb_filtras(y, alfa, beta):
    """Grąžina (tikimybė, dydis, vieno žingsnio SSE)."""
    nenuliniai = [v for v in y if v > 0]
    tikimybe = len(nenuliniai) / len(y)
    dydis = mean(nenuliniai) if nenuliniai else 0.0
    sse = 0.0
    for v in y:
        sse += (v - tikimybe * dydis) ** 2
        if v > 0:
            tikimybe += beta * (1 - tikimybe)
            dydis += alfa * (v - dydis)
        else:
            tikimybe += beta * (0 - tikimybe)
    return tikimybe, dydis, sse


def tsb(y: Sequence[float]) -> Prognozuotojas:
    """Teunter–Syntetos–Babai metodas protarpiniam poreikiui.

    Atskirai glodinama sunaudojimo tikimybė p (kiekvieną savaitę) ir kiekis z
    (tik savaitėmis su sunaudojimu); ŷ = p·z. Skirtingai nei Croston'o metodas,
    p mažėja per savaites be sunaudojimo, todėl „pasenusi“ dalis nustoja būti
    prognozuojama.
    """
    _, alfa, beta = min(
        (_tsb_filtras(y, a, b)[2], a, b) for a, b in product(ALFOS, BETOS)
    )
    tikimybe, dydis, _ = _tsb_filtras(y, alfa, beta)
    return lambda h: [tikimybe * dydis] * h


MODELIAI: dict[str, Modelis] = {
    "SVV": svertinis_slankusis_vidurkis,
    "Holt": holt_slopinamas,
    "Regresija": tiesine_regresija,
    "TSB": tsb,
}

MODELIAI_PAGAL_KLASE = {
    PoreikioKlase.TOLYGUS: ("SVV", "Holt", "Regresija"),
    PoreikioKlase.NEPASTOVUS: ("SVV", "Holt", "Regresija"),
    PoreikioKlase.PROTARPINIS: ("TSB", "SVV"),
    PoreikioKlase.GABALINIS: ("TSB", "SVV"),
}


# --- 3. Atgalinis testavimas ------------------------------------------------------


def atgalinis_testas(y: Sequence[float], modelis: Modelis) -> list[float]:
    """Vieno žingsnio prognozės kiekvienam pradžios taškui t (rolling origin)."""
    pradzia = min(MIN_MOKYMO_SAVAICIU, len(y) - 1)
    return [modelis(y[:t])(1)[0] for t in range(pradzia, len(y))]


# --- 4–5. Ansamblis ir rezultatas ------------------------------------------------


def prognozuoti(y: Sequence[float], horizontas: int) -> PrognozesRezultatas:
    y = [float(v) for v in y]
    klase, adi, cv2 = klasifikuoti(y)
    pradzia = min(MIN_MOKYMO_SAVAICIU, len(y) - 1)
    faktai = y[pradzia:]

    ivertis: list[ModelioIvertis] = []
    testo_prognozes: list[list[float]] = []
    for pavadinimas in MODELIAI_PAGAL_KLASE[klase]:
        modelis = MODELIAI[pavadinimas]
        prognozes = atgalinis_testas(y, modelis)
        mae = mean(abs(f - p) for f, p in zip(faktai, prognozes, strict=True))
        ivertis.append(
            ModelioIvertis(pavadinimas, mae, prognoze=sum(modelis(y)(horizontas)))
        )
        testo_prognozes.append(prognozes)

    atvirkstines = [1 / (m.mae + EPSILON) for m in ivertis]
    for m, a in zip(ivertis, atvirkstines, strict=True):
        m.svoris = a / sum(atvirkstines)

    suma = sum(m.svoris * m.prognoze for m in ivertis)
    kiekis = math.ceil(round(suma, 6))

    ansamblio_testas = [
        sum(m.svoris * p[i] for m, p in zip(ivertis, testo_prognozes, strict=True))
        for i in range(len(faktai))
    ]
    faktu_suma = sum(faktai)
    if faktu_suma:
        wape = sum(abs(f - p) for f, p in zip(faktai, ansamblio_testas, strict=True))
        patikimumas = 1 - wape / faktu_suma
    else:
        patikimumas = 0.0
    patikimumas = round(min(max(patikimumas, 0.01), 1.0), 2)

    return PrognozesRezultatas(kiekis, patikimumas, klase, adi, cv2, ivertis)
