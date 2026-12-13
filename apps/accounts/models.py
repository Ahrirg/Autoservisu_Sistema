"""Naudotojai – DDL lentelė ``Naudotojas`` (``DB/script.ddl``).

Esybių diagramoje Naudotojas yra abstrakti bazė, kurią paveldi Klientas,
Vadybininkas ir Meistras. DDL visus juos laiko vienoje lentelėje: rolę nurodo
``typeSelector``, o rolės privalomus laukus – ``CHECK`` apribojimai.

* ``Naudotojas`` – Django naudotojo modelis (``AUTH_USER_MODEL``): prisijungimas,
  slaptažodžio hash'as stulpelyje ``slaptazodis``.
* ``Klientas`` / ``Vadybininkas`` / ``Meistras`` – proxy modeliai ant tos pačios
  lentelės, kurių valdytojai grąžina tik tos rolės naudotojus.

Lentelės kuriamos iš DDL (``managed = False``), ne Django migracijomis.
Laukų pavadinimai ``username`` / ``first_name`` / ``last_name`` / ``email``
palikti Django įprasti (juos naudoja ``django.contrib.auth`` formos), DB
stulpeliai – iš DDL (``db_column``).
"""

import datetime as dt

from django.conf import settings
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.db import models


class Tipas(models.TextChoices):
    """``Naudotojas.typeSelector`` reikšmės (žr. DDL CHECK apribojimus)."""

    KLIENTAS = "Klientas", "Klientas"
    VADYBININKAS = "Vadybininkas", "Vadybininkas"
    MEISTRAS = "Meistras", "Meistras"


class NaudotojasManager(BaseUserManager):
    use_in_migrations = True
    tipas: str | None = None

    def get_queryset(self):
        qs = super().get_queryset()
        return qs.filter(tipas=self.tipas) if self.tipas else qs

    def create_user(self, username, email="", password=None, **extra_fields):
        if self.tipas:
            extra_fields.setdefault("tipas", self.tipas)
        if not extra_fields.get("tipas"):
            raise ValueError("Naudotojui būtina rolė (tipas).")
        user = self.model(
            username=self.model.normalize_username(username),
            email=self.normalize_email(email),
            **extra_fields,
        )
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create(self, **kwargs):
        if self.tipas:
            kwargs.setdefault("tipas", self.tipas)
        return super().create(**kwargs)


class Naudotojas(AbstractBaseUser):
    id = models.AutoField(primary_key=True, db_column="id_naudotojas")
    username = models.CharField(
        "Prisijungimo vardas",
        max_length=255,
        unique=True,  # DDL UNIQUE nėra – tikrinama formose
        validators=[UnicodeUsernameValidator()],
        db_column="prisijungimovardas",
        error_messages={"unique": "Naudotojas tokiu vardu jau yra."},
    )
    password = models.CharField("Slaptažodis", max_length=255, db_column="slaptazodis")
    first_name = models.CharField("Vardas", max_length=255, db_column="vardas")
    last_name = models.CharField("Pavardė", max_length=255, db_column="pavarde")
    email = models.EmailField("El. paštas", max_length=255, db_column="elpastas")
    sukurimo_data = models.DateField(
        "Sukūrimo data", default=dt.date.today, db_column="sukurimodata"
    )
    tipas = models.CharField(
        "Rolė", max_length=255, choices=Tipas.choices, db_column="typeselector"
    )

    # --- Klientas ---
    adresas = models.CharField(
        "Adresas", max_length=255, null=True, blank=True, db_column="adresas"
    )
    sutinka_gauti_pranesimus = models.BooleanField(
        "Sutinka gauti pranešimus",
        null=True,
        default=False,
        db_column="sutinkagautipranesimus",
    )

    # --- Vadybininkas ---
    idarbinimo_data = models.DateField(
        "Įdarbinimo data", null=True, blank=True, db_column="idarbinimodata"
    )
    atlyginimas = models.DecimalField(
        "Atlyginimas",
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        db_column="atlyginimas",
    )
    darbo_telefonas = models.CharField(
        "Darbo telefonas",
        max_length=255,
        null=True,
        blank=True,
        db_column="darbotelefonas",
    )

    # --- Meistras ---
    kvalifikacija = models.CharField(
        "Kvalifikacija",
        max_length=255,
        null=True,
        blank=True,
        db_column="kvalifikacija",
    )
    max_uzsakymu_skaicius = models.PositiveIntegerField(
        "Maks. užsakymų skaičius",
        null=True,
        default=3,
        db_column="maxuzsakymuskaicius",
    )
    darbo_stazas = models.PositiveIntegerField(
        "Darbo stažas (m.)", null=True, default=0, db_column="darbostazas"
    )
    valandinis_ikainis = models.DecimalField(
        "Valandinis įkainis",
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        db_column="valandinisikainis",
    )
    uzimtas = models.BooleanField(
        "Užimtas", null=True, default=False, db_column="uzimtas"
    )

    # Esybių diagrama: Vadybininkas — administruoja — Naudotojas
    administruojantis_vadybininkas = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        editable=False,
        related_name="administruojami",
        db_column="fk_vadybininkasid_naudotojas",
    )

    # DDL neturi last_login stulpelio
    last_login = None

    # Proxy modeliai (Klientas / Vadybininkas / Meistras) nustato savo rolę
    TIPAS: str = ""

    objects = NaudotojasManager()

    USERNAME_FIELD = "username"
    EMAIL_FIELD = "email"
    REQUIRED_FIELDS = ["email"]

    class Meta:
        managed = False
        db_table = "naudotojas"
        verbose_name = "Naudotojas"
        verbose_name_plural = "Naudotojai"

    def __str__(self):
        return self.get_full_name() or self.username

    def save(self, *args, **kwargs):
        if self.TIPAS:
            self.tipas = self.TIPAS
        super().save(*args, **kwargs)

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    def get_short_name(self):
        return self.first_name

    @property
    def date_joined(self):
        return self.sukurimo_data

    # --- Rolės: user.klientas / user.vadybininkas / user.meistras -----------
    # Kaip anksčiau su profiliais: hasattr(user, "klientas") – ar naudotojas
    # yra klientas; user.klientas – tas pats įrašas kaip Klientas proxy.

    def _kaip(self, tipas: str, modelis):
        if self.tipas != tipas:
            raise AttributeError(f"Naudotojas nėra {tipas}.")
        if isinstance(self, modelis):
            return self
        kopija = modelis(
            **{f.attname: getattr(self, f.attname) for f in self._meta.concrete_fields}
        )
        kopija._state.adding = False
        kopija._state.db = self._state.db
        return kopija

    @property
    def klientas(self) -> "Klientas":
        return self._kaip(Tipas.KLIENTAS, Klientas)

    @property
    def vadybininkas(self) -> "Vadybininkas":
        return self._kaip(Tipas.VADYBININKAS, Vadybininkas)

    @property
    def meistras(self) -> "Meistras":
        return self._kaip(Tipas.MEISTRAS, Meistras)

    @property
    def user(self):
        """Suderinamumui su ankstesniais profiliais (``klientas.user``)."""
        return self

    # --- Django /admin/ (tik kūrėjams, žr. settings.ADMIN_NAUDOTOJAI) -------

    @property
    def is_staff(self) -> bool:
        return self.username in settings.ADMIN_NAUDOTOJAI

    @property
    def is_superuser(self) -> bool:
        return self.is_staff

    def has_perm(self, perm, obj=None) -> bool:
        return self.is_active and self.is_superuser

    def has_perms(self, perm_list, obj=None) -> bool:
        return all(self.has_perm(perm, obj) for perm in perm_list)

    def has_module_perms(self, app_label) -> bool:
        return self.is_active and self.is_superuser


class _RolesManager(NaudotojasManager):
    use_in_migrations = False

    def __init__(self, tipas: str):
        super().__init__()
        self.tipas = tipas


class Klientas(Naudotojas):
    TIPAS = Tipas.KLIENTAS
    objects = _RolesManager(Tipas.KLIENTAS)

    class Meta(Naudotojas.Meta):  # ty: ignore[invalid-attribute-override]
        proxy = True
        verbose_name = "Klientas"
        verbose_name_plural = "Klientai"


class Vadybininkas(Naudotojas):
    TIPAS = Tipas.VADYBININKAS
    objects = _RolesManager(Tipas.VADYBININKAS)

    class Meta(Naudotojas.Meta):  # ty: ignore[invalid-attribute-override]
        proxy = True
        verbose_name = "Vadybininkas"
        verbose_name_plural = "Vadybininkai"


class Meistras(Naudotojas):
    TIPAS = Tipas.MEISTRAS
    objects = _RolesManager(Tipas.MEISTRAS)

    class Meta(Naudotojas.Meta):  # ty: ignore[invalid-attribute-override]
        proxy = True
        verbose_name = "Meistras"
        verbose_name_plural = "Meistrai"
