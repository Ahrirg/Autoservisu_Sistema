"""Sukurti domeno lenteles iš ``DB/script.ddl``.

Paprastai nereikia – tą pačią schemą automatiškai sukuria ``migrate``
(``pre_migrate``). Naudinga, kai DB reikia paruošti be Django migracijų.
"""

from django.core.management.base import BaseCommand
from django.db import DEFAULT_DB_ALIAS

from apps.main import db_schema


class Command(BaseCommand):
    help = "Sukurti DB schemą iš DB/script.ddl (jei jos dar nėra)."

    def add_arguments(self, parser):
        parser.add_argument("--database", default=DEFAULT_DB_ALIAS)

    def handle(self, *args, **options):
        if not db_schema.sukurti_schema(options["database"], verbosity=0):
            self.stdout.write("DB schema jau sukurta – nieko nedaryta.")
            return
        self.stdout.write(
            self.style.SUCCESS(f"DB schema sukurta iš {db_schema.DDL_KELIAS}.")
        )
