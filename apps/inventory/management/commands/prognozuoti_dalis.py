"""Laikmatis -> Laikmačio sąsaja -> Prognozavimo valdiklis (Martynas Matutis).

    python manage.py prognozuoti_dalis              # vienas paleidimas dabar
    python manage.py prognozuoti_dalis --laikmatis  # nuolat: kas valandą

``--laikmatis`` režimas skirtas atskiram konteineriui (docker compose servisas
``laikmatis``): prognozuoja iškart paleidus ir toliau kas ``--intervalas``
sekundžių (numatyta – valanda, ``prognozavimas.LAIKMACIO_INTERVALAS``).
"""

import time

from django.core.management.base import BaseCommand
from django.db import DatabaseError

from apps.inventory import prognozavimas


class Command(BaseCommand):
    help = "Dalių poreikio prognozavimas (PA „Prognozuoti dalies poreikį“)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--laikmatis",
            action="store_true",
            help="Veikti nuolat ir prognozuoti kas valandą.",
        )
        parser.add_argument(
            "--intervalas",
            type=int,
            default=int(prognozavimas.LAIKMACIO_INTERVALAS.total_seconds()),
            help="Laikmačio intervalas sekundėmis (numatyta 3600 – kas valandą).",
        )

    def handle(self, *args, **options):
        if not options["laikmatis"]:
            self.paleisti()
            return
        self.stdout.write(
            "Laikmatis paleistas: dalių poreikis prognozuojamas kas "
            f"{options['intervalas']} s."
        )
        while True:
            try:
                self.paleisti()
            except DatabaseError as exc:  # DB dar nepasiekiama
                self.stderr.write(f"Laikmatis: DB klaida, bandoma vėliau ({exc}).")
            time.sleep(options["intervalas"])

    def paleisti(self):
        santrauka = prognozavimas.prognozuoti_visas()
        self.stdout.write(
            self.style.SUCCESS(
                f"{santrauka.data}: prognozuota {len(santrauka.prognozuota)} dalių, "
                f"trūksta duomenų {len(santrauka.truksta_duomenu)}."
            )
        )
        for r in santrauka.rezultatai:
            if r.skaiciavimas:
                self.stdout.write(
                    f"  {r.dalis}: {r.skaiciavimas.kiekis} vnt., patikimumas "
                    f"{r.skaiciavimas.patikimumas:.0%} – {r.skaiciavimas.aprasymas()}"
                )
            else:
                self.stdout.write(f"  {r.dalis}: trūksta duomenų prognozei")
        for r in santrauka.pranesimai:
            self.stdout.write(
                self.style.WARNING(
                    f"Pranešimas vadybininkui: {r.dalis} – likutis {r.dalis.likutis}, "
                    f"prognozuojamas poreikis {r.prognoze.kiekis}."
                )
            )
