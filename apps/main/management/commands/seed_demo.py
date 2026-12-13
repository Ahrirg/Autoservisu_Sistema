"""Populate the database with demo users and data for the UI prototype.

Usage: uv run python manage.py seed_demo
Idempotent: re-running updates/keeps existing records.
"""

import datetime as dt
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.accounts.models import Klientas, Meistras, Vadybininkas
from apps.billing.models import Mokejimas, Saskaita, israsyti_sumas
from apps.inventory.models import Dalis
from apps.orders.models import Uzsakymas, UzsakymoDalis
from apps.services.models import Paslauga
from apps.vehicles.models import Automobilis, Vizitas

PASSWORD = "pass"


def make_user(model, username, first, last, **fields):
    """Naudotojas su role (``model`` – Klientas / Vadybininkas / Meistras proxy)."""
    user = model.objects.filter(username=username).first() or model(username=username)
    user.first_name = first
    user.last_name = last
    user.email = f"{username}@autoservisas.lt"
    for name, value in fields.items():
        if user.pk is None or getattr(user, name) in (None, ""):
            setattr(user, name, value)
    user.set_password(PASSWORD)  # bypasses password validators on purpose (demo)
    user.save()
    return user


class Command(BaseCommand):
    help = "Create demo users (password 'pass') and sample data."

    @transaction.atomic
    def handle(self, *args, **options):
        today = dt.date.today()

        # --- Users / roles (viena DDL lentelė Naudotojas, rolė – typeSelector)
        k1 = make_user(
            Klientas, "user1", "Jonas", "Jonaitis", adresas="Gedimino pr. 1, Vilnius"
        )
        k2 = make_user(
            Klientas, "user2", "Ona", "Onaitė", adresas="Laisvės al. 10, Kaunas"
        )
        vad = make_user(
            Vadybininkas,
            "vadybininkas",
            "Rasa",
            "Rasaitė",
            idarbinimo_data=dt.date(2021, 3, 1),
            atlyginimas=Decimal("2100"),
            darbo_telefonas="+37060000001",
        )
        m1 = make_user(
            Meistras,
            "meistras",
            "Petras",
            "Petraitis",
            kvalifikacija="Variklių remontas",
            darbo_stazas=8,
            valandinis_ikainis=Decimal("35"),
            idarbinimo_data=dt.date(2019, 5, 1),
            uzimtas=True,
        )
        make_user(
            Meistras,
            "meistras2",
            "Tomas",
            "Tomaitis",
            kvalifikacija="Elektronika ir diagnostika",
            darbo_stazas=4,
            valandinis_ikainis=Decimal("30"),
            idarbinimo_data=dt.date(2022, 9, 1),
        )
        make_user(
            Meistras,
            "meistras3",
            "Lukas",
            "Lukaitis",
            kvalifikacija="Važiuoklė ir stabdžiai",
            darbo_stazas=2,
            valandinis_ikainis=Decimal("25"),
            idarbinimo_data=dt.date(2024, 1, 15),
        )

        # --- Catalogue -------------------------------------------------------
        services = {}
        for name, price, hours, qual in [
            ("Tepalų keitimas", "45.00", "0.5", None),
            ("Stabdžių kaladėlių keitimas", "80.00", "1.5", "Važiuoklė ir stabdžiai"),
            ("Kompiuterinė diagnostika", "35.00", "1.0", "Elektronika ir diagnostika"),
            ("Paskirstymo diržo keitimas", "320.00", "4.0", "Variklių remontas"),
        ]:
            services[name], _ = Paslauga.objects.get_or_create(
                pavadinimas=name,
                defaults={
                    "kaina": Decimal(price),
                    "trukme_valandomis": Decimal(hours),
                    "reikalinga_kvalifikacija": qual,
                    "aprasymas": f"{name} - standartinė paslauga.",
                    "vadybininkas": vad,
                },
            )

        parts = {}
        for name, maker, cat, price, stock, minimum, place in [
            ("Tepalo filtras", "Mann", "W712/95", "8.50", 24, 10, "A-1"),
            (
                "Variklio alyva 5W-30 (5 l)",
                "Castrol",
                "EDGE-5W30-5L",
                "42.00",
                6,
                8,
                "A-2",
            ),
            ("Stabdžių kaladėlės (priekis)", "Brembo", "P85020", "55.00", 4, 4, "B-3"),
            (
                "Paskirstymo diržo komplektas",
                "Gates",
                "K015578XS",
                "140.00",
                2,
                1,
                "C-1",
            ),
        ]:
            parts[cat], _ = Dalis.objects.get_or_create(
                katalogo_nr=cat,
                defaults={
                    "pavadinimas": name,
                    "gamintojas": maker,
                    "kaina": Decimal(price),
                    "likutis": stock,
                    "minimalus_likutis": minimum,
                    "vieta": place,
                    "vadybininkas": vad,
                },
            )

        # --- Cars / visits / orders / invoices -------------------------------
        car1, _ = Automobilis.objects.get_or_create(
            vin="WVWZZZ1KZAW000001",
            defaults={
                "savininkas": k1,
                "valstybinis_nr": "ABC123",
                "marke": "Volkswagen",
                "modelis": "Golf",
                "pagaminimo_metai": 2012,
                "rida": 210000,
                "kuro_tipas": Automobilis.KuroTipas.DYZELIS,
                "vin_patikrintas": True,
            },
        )
        car2, _ = Automobilis.objects.get_or_create(
            vin="JTDKB20U093000002",
            defaults={
                "savininkas": k1,
                "valstybinis_nr": "KLM456",
                "marke": "Toyota",
                "modelis": "Prius",
                "pagaminimo_metai": 2018,
                "rida": 95000,
                "kuro_tipas": Automobilis.KuroTipas.HIBRIDAS,
            },
        )
        car3, _ = Automobilis.objects.get_or_create(
            vin="WBA3A5C50DF000003",
            defaults={
                "savininkas": k2,
                "valstybinis_nr": "XYZ789",
                "marke": "BMW",
                "modelis": "320d",
                "pagaminimo_metai": 2015,
                "rida": 160000,
                "kuro_tipas": Automobilis.KuroTipas.DYZELIS,
            },
        )

        if not Vizitas.objects.exists():
            self.create_work(today, k1, k2, car1, car2, car3, vad, m1, services, parts)
        self.create_payment_test_invoices(today, k1, car1, car2, vad, services)

        self.stdout.write(
            self.style.SUCCESS(
                "Demo data ready. Users (password 'pass'): user1, user2 (klientai), "
                "vadybininkas, meistras, meistras2, meistras3."
            )
        )

    def create_work(self, today, k1, k2, car1, car2, car3, vad, m1, services, parts):
        """Visits, orders (each linked to its own visit), used parts, invoices."""

        def visit(klientas, car, days, busena, problema, hour=9):
            assert car.savininkas_id == klientas.pk  # klientas – auto savininkas
            return Vizitas.objects.create(
                automobilis=car,
                data=today + dt.timedelta(days=days),
                laikas=dt.time(hour, 0),
                problemos_aprasymas=problema,
                busena=busena,
            )

        def order(vizitas, *, busena, kaina, paslaugos=(), dalys=(), **kwargs):
            o = Uzsakymas.objects.create(
                vizitas=vizitas,
                sukurimo_data=vizitas.data,
                vadybininkas=vad,
                busena=busena,
                bendra_kaina=Decimal(kaina),
                **kwargs,
            )
            o.paslaugos.add(*(services[p] for p in paslaugos))
            for cat, kiekis in dalys:
                UzsakymoDalis.objects.create(
                    uzsakymas=o, dalis=parts[cat], kiekis=kiekis
                )
            return o

        V, U = Vizitas.Busena, Uzsakymas.Busena

        # --- Current work ----------------------------------------------------
        v1 = visit(k1, car1, -3, V.PATVIRTINTAS, "Girdisi cypimas stabdant.")
        visit(k1, car2, 5, V.SUPLANUOTAS, "Planinis tepalų keitimas.", hour=13)
        v3 = visit(k2, car3, -10, V.ATLIKTAS, "Dega variklio lemputė.", hour=11)
        v4 = visit(k1, car1, -30, V.ATLIKTAS, "Tepalų keitimas.")

        order(
            v1,
            busena=U.VYKDOMAS,
            kaina="190.00",
            paslaugos=["Stabdžių kaladėlių keitimas"],
            dalys=[("P85020", 2)],
            meistras=m1,
            planuojama_pabaigos_data=today + dt.timedelta(days=1),
        )
        o2 = order(
            v3,
            busena=U.ATLIKTAS,
            kaina="495.00",
            paslaugos=["Kompiuterinė diagnostika", "Paskirstymo diržo keitimas"],
            dalys=[("K015578XS", 1)],
            meistras=m1,
            planuojama_pabaigos_data=today - dt.timedelta(days=8),
            pastaba="Pakeistas paskirstymo diržas, atlikta diagnostika.",
        )
        o3 = order(
            v4,
            busena=U.ATLIKTAS,
            kaina="95.00",
            paslaugos=["Tepalų keitimas"],
            dalys=[("W712/95", 1), ("EDGE-5W30-5L", 1)],
            planuojama_pabaigos_data=today - dt.timedelta(days=30),
        )

        Saskaita.objects.create(
            uzsakymas=o3,
            vadybininkas=vad,
            israsymo_data=today - dt.timedelta(days=30),
            apmokejimo_terminas=today + dt.timedelta(days=14),
            suma=Decimal("78.51"),
            pvm_suma=Decimal("16.49"),
        )
        paid = Saskaita.objects.create(
            uzsakymas=o2,
            vadybininkas=vad,
            israsymo_data=today - dt.timedelta(days=8),
            apmokejimo_terminas=today + dt.timedelta(days=6),
            suma=Decimal("409.09"),
            pvm_suma=Decimal("85.91"),
            busena=Saskaita.Busena.APMOKETA,
            apmokejimo_data=today - dt.timedelta(days=2),
        )
        Mokejimas.objects.create(
            saskaita=paid,
            data=today - dt.timedelta(days=2),
            suma=paid.suma_su_pvm,
            budas="Mokėjimo kortelė (Stripe)",
        )

        # --- Parts usage history for the weekly demand forecast --------------
        # ~12 weeks of oil changes: oil filter + 1-2 cans of oil each week, so
        # the forecast has enough data for those parts (oil stock 6 < demand ->
        # notification); brake pads used only twice -> "trūksta duomenų".
        cars = [(k1, car1), (k1, car2), (k2, car3)]
        for week in range(1, 12):
            klientas, car = cars[week % 3]
            alyva = 2 if week % 3 else 1
            dalys = [("W712/95", 1 + week % 2), ("EDGE-5W30-5L", alyva)]
            if week == 4:
                dalys.append(("P85020", 1))
            v = visit(klientas, car, -7 * week + 3, V.ATLIKTAS, "Tepalų keitimas.")
            o = order(
                v,
                busena=U.ATLIKTAS,
                kaina=str(45 + 8.5 * (1 + week % 2) + 42 * alyva),
                paslaugos=["Tepalų keitimas"],
                dalys=dalys,
                planuojama_pabaigos_data=v.data,
            )
            if week > 6:  # older orders already invoiced and paid
                suma, pvm = israsyti_sumas(o.bendra_kaina)
                saskaita = Saskaita.objects.create(
                    uzsakymas=o,
                    vadybininkas=vad,
                    israsymo_data=v.data,
                    apmokejimo_terminas=v.data + dt.timedelta(days=14),
                    suma=suma,
                    pvm_suma=pvm,
                    busena=Saskaita.Busena.APMOKETA,
                    apmokejimo_data=v.data + dt.timedelta(days=3),
                )
                Mokejimas.objects.create(
                    saskaita=saskaita,
                    data=v.data + dt.timedelta(days=3),
                    suma=saskaita.suma_su_pvm,
                    budas="Mokėjimo kortelė (Stripe)",
                )

    # --- PA „Apmokėti sąskaitą“ (Lukas): sąskaitos apmokėjimui išbandyti ---------

    APMOKEJIMO_TESTAS = "Sąskaitos apmokėjimo testas"

    def create_payment_test_invoices(self, today, k1, car1, car2, vad, services):
        """5 neapmokėtos user1 sąskaitos (skirtingos sumos). Kuriamos vieną kartą –
        ir esamoje DB (pagal vizito aprašymą), todėl volume trinti nereikia.
        Užsakymai be dalių – dalių poreikio prognozei įtakos neturi."""
        if Vizitas.objects.filter(
            problemos_aprasymas__startswith=self.APMOKEJIMO_TESTAS
        ).exists():
            return
        sarasas = [
            (car1, "Kompiuterinė diagnostika", "35.00"),
            (car2, "Tepalų keitimas", "45.00"),
            (car1, "Stabdžių kaladėlių keitimas", "80.00"),
            (car2, "Paskirstymo diržo keitimas", "320.00"),
            (car1, "Paskirstymo diržo keitimas", "355.00"),  # + diagnostika
        ]
        for nr, (car, paslauga, kaina) in enumerate(sarasas, start=1):
            data = today - dt.timedelta(days=40 + nr)
            vizitas = Vizitas.objects.create(
                automobilis=car,
                data=data,
                laikas=dt.time(7, 0),
                problemos_aprasymas=f"{self.APMOKEJIMO_TESTAS} #{nr}",
                busena=Vizitas.Busena.ATLIKTAS,
            )
            uzsakymas = Uzsakymas.objects.create(
                vizitas=vizitas,
                sukurimo_data=data,
                vadybininkas=vad,
                busena=Uzsakymas.Busena.ATLIKTAS,
                bendra_kaina=Decimal(kaina),
                planuojama_pabaigos_data=data,
            )
            uzsakymas.paslaugos.add(services[paslauga])
            if nr == 5:
                uzsakymas.paslaugos.add(services["Kompiuterinė diagnostika"])
            suma, pvm = israsyti_sumas(uzsakymas.bendra_kaina)
            Saskaita.objects.create(
                uzsakymas=uzsakymas,
                vadybininkas=vad,
                israsymo_data=today - dt.timedelta(days=nr),
                apmokejimo_terminas=today + dt.timedelta(days=14 - nr),
                suma=suma,
                pvm_suma=pvm,
            )
