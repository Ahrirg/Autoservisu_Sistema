from django import forms
from django.contrib.auth import password_validation
from django.contrib.auth.forms import (
    AuthenticationForm,
    UserCreationForm,
    UsernameField,
)

from apps.accounts.models import Klientas, Meistras, Naudotojas, Tipas, Vadybininkas
from apps.main.forms import CarbonFormMixin, DateInput

USER_LABELS = {
    "username": "Prisijungimo vardas",
    "first_name": "Vardas",
    "last_name": "Pavardė",
    "email": "El. paštas",
}


class LoginForm(CarbonFormMixin, AuthenticationForm):
    error_messages = {
        "invalid_login": "Neteisingas vardas arba slaptažodis.",
        "inactive": "Ši paskyra neaktyvi.",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = USER_LABELS["username"]
        self.fields["password"].label = "Slaptažodis"


# --- Registracija (PA „Registruotis“, Martynas Matutis) ---------------------


class PaskyrosTipas:
    KLIENTAS = "klientas"
    VADYBININKAS = "vadybininkas"
    CHOICES = [(KLIENTAS, "Klientas"), (VADYBININKAS, "Vadybininkas")]


PASKYRA_EGZISTUOJA = "Paskyra jau egzistuoja."


class RegisterForm(CarbonFormMixin, UserCreationForm):
    """Naudotojo duomenys + paskyros tipas (sekų diagrama „Registruotis“, 3–4 žingsniai)."""

    paskyros_tipas = forms.ChoiceField(
        label="Paskyros tipas",
        choices=PaskyrosTipas.CHOICES,
        initial=PaskyrosTipas.KLIENTAS,
        widget=forms.RadioSelect,
    )
    first_name = forms.CharField(label=USER_LABELS["first_name"], max_length=150)
    last_name = forms.CharField(label=USER_LABELS["last_name"], max_length=150)
    email = forms.EmailField(label=USER_LABELS["email"])

    error_messages = {
        **UserCreationForm.error_messages,
        "password_mismatch": "Slaptažodžiai nesutampa.",
    }

    class Meta:
        model = Naudotojas
        fields = ("username", "first_name", "last_name", "email")
        field_classes = {"username": UsernameField}
        labels = USER_LABELS
        error_messages = {
            "username": {
                "unique": "Naudotojas tokiu vardu jau yra.",
                # UnicodeUsernameValidator (code "invalid")
                "invalid": "Varde gali būti tik raidės, skaičiai "
                "ir simboliai @ . + - _",
            }
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].label = "Slaptažodis"
        self.fields["password2"].label = "Pakartokite slaptažodį"
        # Paskyros tipas pirmas (pasirenkamas prieš pateikiant duomenis)
        self.order_fields(["paskyros_tipas", *self.Meta.fields])

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if Naudotojas.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "Šis el. paštas jau užimtas.", code="email_taken"
            )
        return email

    def paskyra_egzistuoja(self) -> bool:
        """Alternatyvus scenarijus [paskyra jau egzistuoja]."""
        return any(
            error.code in {"unique", "email_taken"}
            for name in ("username", "email")
            for error in self.errors.as_data().get(name, [])
        )


class _RolesForm(forms.ModelForm):
    """Rolės laukai DB yra NULL (bendra lentelė Naudotojas), bet rolei jie
    privalomi (DDL CHECK apribojimai) – formoje pažymimi kaip privalomi."""

    privalomi: tuple[str, ...] = ()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in self.privalomi:
            if name in self.fields:
                self.fields[name].required = True


class KlientoRegistracijosForm(CarbonFormMixin, _RolesForm):
    privalomi = ("adresas",)

    class Meta:
        model = Klientas
        fields = ("adresas",)


class VadybininkoRegistracijosForm(CarbonFormMixin, _RolesForm):
    privalomi = ("idarbinimo_data", "atlyginimas", "darbo_telefonas")

    class Meta:
        model = Vadybininkas
        fields = ("idarbinimo_data", "atlyginimas", "darbo_telefonas")
        widgets = {"idarbinimo_data": DateInput()}


# --- Paskyra (PA „Redaguoti / Šalinti paskyrą“) – Lukas Dargevičius --------


class UserForm(CarbonFormMixin, forms.ModelForm):
    """Naudotojo duomenys (paskyros redagavimo langas)."""

    class Meta:
        model = Naudotojas
        fields = ("first_name", "last_name", "email", "username")
        labels = USER_LABELS
        field_classes = {"username": UsernameField}
        error_messages = {
            "username": {
                "unique": "Naudotojas tokiu vardu jau yra.",
                "invalid": "Varde gali būti tik raidės, skaičiai "
                "ir simboliai @ . + - _",
            }
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ("first_name", "last_name", "email"):
            self.fields[name].required = True

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        kiti = Naudotojas.objects.filter(email__iexact=email).exclude(
            pk=self.instance.pk
        )
        if kiti.exists():
            raise forms.ValidationError("Šis el. paštas jau užimtas.")
        return email


class KlientasForm(CarbonFormMixin, _RolesForm):
    privalomi = ("adresas",)

    class Meta:
        model = Klientas
        fields = ("adresas", "sutinka_gauti_pranesimus")
        field_classes = {"sutinka_gauti_pranesimus": forms.BooleanField}


class VadybininkasForm(CarbonFormMixin, _RolesForm):
    """Vadybininkas savo paskyroje keičia darbo telefoną. Įdarbinimo data ir
    atlyginimas – darbo sutarties duomenys, savo paskyroje jų nekeičia."""

    privalomi = ("darbo_telefonas",)

    class Meta:
        model = Vadybininkas
        fields = ("darbo_telefonas",)


class PaskyrosSalinimoForm(CarbonFormMixin, forms.Form):
    """PA „Šalinti paskyrą“: naudotojas įveda slaptažodį, sistema jį tikrina."""

    password = forms.CharField(
        label="Slaptažodis", strip=False, widget=forms.PasswordInput()
    )

    def __init__(self, *args, user, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_password(self):
        password = self.cleaned_data["password"]
        if not self.user.check_password(password):
            raise forms.ValidationError("Neteisingas slaptažodis.")
        return password


# --- Darbuotojai (PA „Sukurti / Redaguoti / Peržiūrėti darbuotoją“) –
# Kristupas Paulauskas ------------------------------------------------------
#
# Komandos sprendimas: vadybininkas kuria ir redaguoja tik meistrus – naujo
# vadybininko sukurti (ar meistro paversti vadybininku) negalima, todėl
# pareigų pasirinkimo / keitimo nėra (TODO(projektas): P34).


class DarbuotojoNaudotojoForm(CarbonFormMixin, forms.ModelForm):
    """Darbuotojo (Naudotojo) duomenys. Kuriant – ir slaptažodis."""

    password1 = forms.CharField(
        label="Slaptažodis", strip=False, widget=forms.PasswordInput()
    )
    password2 = forms.CharField(
        label="Pakartokite slaptažodį", strip=False, widget=forms.PasswordInput()
    )

    class Meta:
        model = Naudotojas
        fields = ("first_name", "last_name", "email", "username")
        labels = USER_LABELS
        field_classes = {"username": UsernameField}
        error_messages = {
            "username": {
                "unique": "Naudotojas tokiu vardu jau yra.",
                "invalid": "Varde gali būti tik raidės, skaičiai "
                "ir simboliai @ . + - _",
            }
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ("first_name", "last_name", "email"):
            self.fields[name].required = True
        if self.instance.pk:
            # Redaguojant slaptažodis nekeičiamas (tokio žingsnio PA nėra)
            del self.fields["password1"]
            del self.fields["password2"]

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        kiti = Naudotojas.objects.filter(email__iexact=email)
        if self.instance.pk:
            kiti = kiti.exclude(pk=self.instance.pk)
        if kiti.exists():
            raise forms.ValidationError("Šis el. paštas jau užimtas.")
        return email

    def clean(self):
        cleaned = super().clean()
        p1, p2 = cleaned.get("password1"), cleaned.get("password2")
        if p1 and p2 and p1 != p2:
            self.add_error("password2", "Slaptažodžiai nesutampa.")
        elif p1:
            naudotojas = Naudotojas(
                username=cleaned.get("username") or "",
                first_name=cleaned.get("first_name") or "",
                last_name=cleaned.get("last_name") or "",
                email=cleaned.get("email") or "",
            )
            try:
                password_validation.validate_password(p1, naudotojas)
            except forms.ValidationError as error:
                self.add_error("password1", error)
        return cleaned

    def save(self, commit=True):
        naudotojas = super().save(commit=False)
        if "password1" in self.cleaned_data:
            naudotojas.set_password(self.cleaned_data["password1"])
        if commit:
            naudotojas.save()
        return naudotojas


class MeistrasForm(CarbonFormMixin, _RolesForm):
    """Meistro duomenys. ``uzimtas`` nustato sistema pagal aktyvius užsakymus
    (``apps/orders/priskyrimas.py``), todėl formoje jo nėra."""

    # idarbinimo_data DDL neturi CHECK, bet laikoma privaloma (06_… P15)
    privalomi = (
        "kvalifikacija",
        "darbo_stazas",
        "valandinis_ikainis",
        "idarbinimo_data",
        "max_uzsakymu_skaicius",
    )

    class Meta:
        model = Meistras
        fields = (
            "kvalifikacija",
            "darbo_stazas",
            "valandinis_ikainis",
            "idarbinimo_data",
            "max_uzsakymu_skaicius",
        )
        widgets = {"idarbinimo_data": DateInput()}

    def clean_max_uzsakymu_skaicius(self):
        kiekis = self.cleaned_data["max_uzsakymu_skaicius"]
        if kiekis is not None and kiekis < 1:
            raise forms.ValidationError("Turi būti bent 1.")
        return kiekis

    def clean_valandinis_ikainis(self):
        ikainis = self.cleaned_data["valandinis_ikainis"]
        if ikainis is not None and ikainis < 0:
            raise forms.ValidationError("Įkainis negali būti neigiamas.")
        return ikainis


class DarbuotojuPaieskaForm(CarbonFormMixin, forms.Form):
    """PA „Peržiūrėti darbuotoją“: `opt` [nori ieškoti] – paieškos kriterijai."""

    q = forms.CharField(
        label="Paieška",
        required=False,
        widget=forms.TextInput(
            attrs={"placeholder": "Vardas, pavardė, prisijungimo vardas, el. paštas"}
        ),
    )
    pareigos = forms.ChoiceField(
        label="Pareigos",
        required=False,
        choices=[
            ("", "Visos"),
            (Tipas.MEISTRAS, "Meistras"),
            (Tipas.VADYBININKAS, "Vadybininkas"),
        ],
    )
    kvalifikacija = forms.CharField(label="Kvalifikacija", required=False)
