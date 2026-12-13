"""Stripe sąsaja (analizės klasė „Stripe sąsaja“).

Be papildomų priklausomybių – Stripe REST API per ``urllib``. Jei
``STRIPE_SECRET_KEY`` nenustatytas (dev), išoriniai kvietimai praleidžiami.
"""

import json
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass

from django.conf import settings

STRIPE_API = "https://api.stripe.com/v1"


class StripeKlaida(Exception):
    pass


def _uzklausa(
    path: str,
    data: dict[str, str] | None = None,
    *,
    method: str = "POST",
    idempotency_key: str | None = None,
) -> dict:
    headers = {"Authorization": f"Bearer {settings.STRIPE_SECRET_KEY}"}
    if idempotency_key:
        headers["Idempotency-Key"] = idempotency_key
    request = urllib.request.Request(
        f"{STRIPE_API}/{path}",
        data=urllib.parse.urlencode(data).encode() if data is not None else None,
        headers=headers,
        method=method,
    )
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        try:
            message = json.load(exc)["error"]["message"]
        except Exception:
            message = str(exc)
        raise StripeKlaida(message) from exc
    except urllib.error.URLError as exc:
        raise StripeKlaida(str(exc.reason)) from exc


def atnaujinti_saskaita(saskaita) -> bool:
    """PA „Redaguoti sąskaitą“ (Martynas Matutis): nauji sąskaitos duomenys -> Stripe.

    Jei sąskaitai jau sukurtas Stripe mokėjimas (``stripe_mokejimo_id``), jo suma
    atnaujinama. Grąžina True, jei Stripe buvo atnaujintas.
    """
    if not settings.STRIPE_SECRET_KEY or not saskaita.stripe_mokejimo_id:
        return False
    _uzklausa(
        f"payment_intents/{saskaita.stripe_mokejimo_id}",
        {
            "amount": str(int(saskaita.suma_su_pvm * 100)),
            "metadata[saskaita]": str(saskaita.pk),
        },
    )
    return True


# --- PA „Apmokėti sąskaitą“ – Lukas Dargevičius -----------------------------


def ijungtas() -> bool:
    """Ar Stripe sukonfigūruotas (abu raktai – serverio ir Stripe.js)."""
    return bool(settings.STRIPE_SECRET_KEY and settings.STRIPE_PUBLIC_KEY)


@dataclass(frozen=True)
class MokejimoRezultatas:
    """Stripe atsakymas į lėšų nurašymo užklausą.

    ``stripe_id`` – Stripe mokėjimo (PaymentIntent) ID; ``None`` – bandomasis
    režimas be Stripe. ``client_secret`` – kai bankas prašo papildomo
    patvirtinimo (3D Secure), kurį klientas atlieka naršyklėje.
    """

    stripe_id: str | None
    client_secret: str | None = None

    @property
    def reikia_patvirtinimo(self) -> bool:
        return self.client_secret is not None


def _suma_centais(saskaita) -> int:
    return int(saskaita.suma_su_pvm * 100)


def _rezultatas(mokejimas: dict, saskaita) -> MokejimoRezultatas:
    if mokejimas.get("metadata", {}).get("saskaita") != str(saskaita.pk) or (
        mokejimas.get("amount") != _suma_centais(saskaita)
    ):
        raise StripeKlaida("Mokėjimas neatitinka sąskaitos.")
    busena = mokejimas.get("status")
    if busena == "succeeded":
        return MokejimoRezultatas(stripe_id=mokejimas["id"])
    if busena == "requires_action":
        return MokejimoRezultatas(
            stripe_id=mokejimas["id"], client_secret=mokejimas["client_secret"]
        )
    klaida = mokejimas.get("last_payment_error") or {}
    raise StripeKlaida(klaida.get("message") or "Mokėjimas nepatvirtintas.")


def nurasyti_lesas(saskaita, payment_method_id: str | None) -> MokejimoRezultatas:
    """Lėšų nurašymo užklausa į Stripe (sekų diagrama „Apmokėti sąskaitą“).

    ``payment_method_id`` – Stripe.js sukurtas mokėjimo būdas iš kliento
    įvestų kortelės duomenų (kortelės duomenys serverio nepasiekia).
    Jei Stripe nesukonfigūruotas – bandomasis režimas (išorinis kvietimas
    praleidžiamas). Atmestas mokėjimas -> ``StripeKlaida``.
    """
    if not ijungtas():
        return MokejimoRezultatas(stripe_id=None)
    if not payment_method_id:
        raise StripeKlaida("Neįvesti mokėjimo duomenys.")
    mokejimas = _uzklausa(
        "payment_intents",
        {
            "amount": str(_suma_centais(saskaita)),
            "currency": "eur",
            "payment_method": payment_method_id,
            "confirm": "true",
            "automatic_payment_methods[enabled]": "true",
            "automatic_payment_methods[allow_redirects]": "never",
            "description": str(saskaita),
            "metadata[saskaita]": str(saskaita.pk),
        },
        idempotency_key=f"saskaita-{saskaita.pk}-{payment_method_id}",
    )
    return _rezultatas(mokejimas, saskaita)


def patikrinti_mokejima(saskaita, payment_intent_id: str) -> MokejimoRezultatas:
    """Po papildomo patvirtinimo (3D Secure) – Stripe patvirtina mokėjimą."""
    if not ijungtas():
        raise StripeKlaida("Stripe nesukonfigūruotas.")
    mokejimas = _uzklausa(
        f"payment_intents/{urllib.parse.quote(payment_intent_id, safe='')}",
        method="GET",
    )
    return _rezultatas(mokejimas, saskaita)
