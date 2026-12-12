"""Stripe sąsaja (analizės klasė „Stripe sąsaja“).

Be papildomų priklausomybių – Stripe REST API per ``urllib``. Jei
``STRIPE_SECRET_KEY`` nenustatytas (dev), išoriniai kvietimai praleidžiami.
"""

import json
import urllib.error
import urllib.parse
import urllib.request

from django.conf import settings

STRIPE_API = "https://api.stripe.com/v1"


class StripeKlaida(Exception):
    pass


def _uzklausa(path: str, data: dict[str, str]) -> dict:
    request = urllib.request.Request(
        f"{STRIPE_API}/{path}",
        data=urllib.parse.urlencode(data).encode(),
        headers={"Authorization": f"Bearer {settings.STRIPE_SECRET_KEY}"},
        method="POST",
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


def nurasyti_lesas(saskaita, mokejimo_duomenys):
    """PA „Apmokėti sąskaitą“ – Lukas Dargevičius."""
    pass
