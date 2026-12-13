from django.apps import AppConfig
from django.db.models.signals import pre_migrate


def _sukurti_schema_pries_migracijas(sender, using="default", verbosity=1, **kwargs):
    """Domeno lentelės kuriamos iš ``DB/script.ddl``, ne migracijomis."""
    from apps.main import db_schema

    db_schema.sukurti_schema(using, verbosity=verbosity)


class MainConfig(AppConfig):
    name = "apps.main"

    def ready(self):
        pre_migrate.connect(
            _sukurti_schema_pries_migracijas, dispatch_uid="main_sukurti_db_schema"
        )
