"""El. pašto sąsaja (analizės klasė „El. pašto sąsaja“).

Funkcija „El. laiškų siuntimas kliento informavimui“ (Viltė Gluoksnytė): pagal
užsakymo duomenis sudaromas „Pranešimo laiškas“ ir siunčiamas El. pašto
serveriui (SMTP – ``MAILERS`` nustatymuose; dev – laiškas išvedamas konsolėje).

Atskiro PA nėra – laišką siunčia PA „Redaguoti užsakymą“ (Gustas Šadbaras)
**po sėkmingo išsaugojimo** (``06_projekto_priestaravimai`` P21, P25, P39):

    form.save()
    notifications.informuoti_klienta(uzsakymas)

Laiškas siunčiamas automobilio savininkui, jei jis turi el. paštą ir sutinka
gauti pranešimus (``Klientas.sutinka_gauti_pranesimus``).
"""

import logging

from django.conf import settings
from django.core.mail import send_mail

logger = logging.getLogger(__name__)


def pranesimo_laiskas(uzsakymas) -> tuple[str, str]:
    """Užsakymo duomenys -> (tema, tekstas)."""
    klientas = uzsakymas.klientas
    automobilis = uzsakymas.automobilis
    eilutes = [
        f"Sveiki, {klientas.first_name},",
        "",
        f"jūsų automobilio {automobilis} užsakymas #{uzsakymas.pk} atnaujintas.",
        "",
        f"Būsena: {uzsakymas.get_busena_display()}",
    ]
    if uzsakymas.planuojama_pabaigos_data:
        eilutes.append(
            f"Planuojama pabaigos data: {uzsakymas.planuojama_pabaigos_data:%Y-%m-%d}"
        )
    eilutes.append(f"Bendra kaina: {uzsakymas.bendra_kaina} € (su PVM)")
    if uzsakymas.pastaba:
        eilutes.append(f"Pastaba: {uzsakymas.pastaba}")
    eilutes += ["", "Pagarbiai,", "Autoservisas"]
    return f"Užsakymas #{uzsakymas.pk} atnaujintas", "\n".join(eilutes)


def informuoti_klienta(uzsakymas) -> bool:
    """Išsiųsti pranešimo laišką klientui. Grąžina True, jei laiškas išsiųstas.

    Laiško siuntimo klaida užsakymo redagavimo nesustabdo – ji įrašoma į žurnalą.
    """
    klientas = uzsakymas.klientas
    if not klientas.email or not klientas.sutinka_gauti_pranesimus:
        return False
    tema, tekstas = pranesimo_laiskas(uzsakymas)
    try:
        send_mail(tema, tekstas, settings.DEFAULT_FROM_EMAIL, [klientas.email])
    except Exception:
        logger.exception("Nepavyko išsiųsti laiško apie %s", uzsakymas)
        return False
    return True
