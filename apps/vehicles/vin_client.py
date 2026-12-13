"""VIN išorinės sistemos sąsaja (analizės klasė „VIN išorinės sistemos sąsaja“).

PA „Sukurti automobilį“ (Viltė Gluoksnytė) pateikus formą siunčia VIN į VIN
išorinę sistemą; [VIN teisingas] – sistema grąžina automobilio duomenis,
[neteisingas] – klaida, automobilis neišsaugomas. Funkcija „Automobilio VIN
patikrinimas išorinėje sistemoje“ (Gustas Šadbaras) – šio PA dalis
(``06_projekto_priestaravimai`` P21).

VIN išorinė sistema – NHTSA vPIC API (``VIN_SISTEMOS_URL``), be papildomų
priklausomybių per ``urllib``. Testuose ``patikrinti_vin`` pakeičiamas netikru.
"""

import json
import re
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass

from django.conf import settings

# 17 simbolių; raidės I, O, Q VIN'e nenaudojamos (ISO 3779)
VIN_FORMATAS = re.compile(r"^[A-HJ-NPR-Z0-9]{17}$")

# vPIC FuelTypePrimary -> Automobilis.KuroTipas
_KURAS = {
    "gasoline": "benzinas",
    "diesel": "dyzelis",
    "electric": "elektra",
    "compressed natural gas (cng)": "dujos",
    "liquefied petroleum gas (propane or lpg)": "dujos",
    "liquefied natural gas (lng)": "dujos",
}


class VinKlaida(Exception):
    """VIN neteisingas arba VIN sistema jo neatpažino."""


class VinSistemaNepasiekiama(VinKlaida):
    """VIN išorinė sistema neatsako – VIN patikrinti nepavyko."""


@dataclass(frozen=True)
class AutomobilioDuomenys:
    """„Automobilio duomenys“, kuriuos grąžina VIN išorinė sistema."""

    vin: str
    marke: str = ""
    modelis: str = ""
    pagaminimo_metai: int | None = None
    kuro_tipas: str = ""


def normalizuoti_vin(vin: str) -> str:
    return re.sub(r"[\s-]", "", vin or "").upper()


def _uzklausa(vin: str) -> dict:
    url = settings.VIN_SISTEMOS_URL.rstrip("/") + "/" + urllib.parse.quote(vin)
    url += "?format=json"
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            return json.load(response)
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        raise VinSistemaNepasiekiama(
            "VIN sistema šiuo metu nepasiekiama – bandykite vėliau."
        ) from exc


def _kuro_tipas(rezultatas: dict) -> str:
    if "hev" in (rezultatas.get("ElectrificationLevel") or "").lower():
        return "hibridas"  # HEV / PHEV / MHEV
    return _KURAS.get((rezultatas.get("FuelTypePrimary") or "").strip().lower(), "")


def _metai(reiksme: str | None) -> int | None:
    try:
        return int(reiksme) if reiksme else None
    except ValueError:
        return None


def patikrinti_vin(vin: str) -> AutomobilioDuomenys:
    """VIN -> VIN išorinė sistema -> automobilio duomenys arba ``VinKlaida``."""
    vin = normalizuoti_vin(vin)
    if not VIN_FORMATAS.match(vin):
        raise VinKlaida(
            "Neteisingas VIN: turi būti 17 simbolių (raidės ir skaitmenys, be I, O, Q)."
        )
    try:
        rezultatas = _uzklausa(vin)["Results"][0]
    except (KeyError, IndexError, TypeError) as exc:
        raise VinSistemaNepasiekiama(
            "VIN sistema grąžino netinkamą atsakymą – bandykite vėliau."
        ) from exc

    marke = (rezultatas.get("Make") or "").strip()
    # Gamintojo nenustatyta – VIN sistema šio VIN neatpažino. Kontrolinio
    # skaitmens klaidos (ErrorCode 1) netikrinamos: Europos VIN jo neturi.
    if not marke:
        raise VinKlaida(
            "VIN sistema šio VIN neatpažino – patikrinkite, ar jis teisingas."
        )
    return AutomobilioDuomenys(
        vin=vin,
        marke=marke,
        modelis=(rezultatas.get("Model") or "").strip(),
        pagaminimo_metai=_metai(rezultatas.get("ModelYear")),
        kuro_tipas=_kuro_tipas(rezultatas),
    )
